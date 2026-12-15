"""Text-to-speech engines with graceful fallback.

Chain by language:
  ja -> VOICEVOX (local HTTP API) -> fallback tone
  en -> edge-tts (optional) -> piper (optional) -> fallback tone

The fallback synthesizes a soft tone track whose duration matches the
estimated reading time, so subtitle timing and video length stay correct
even with no TTS engine installed. Install VOICEVOX / edge-tts for real
narration.
"""
from __future__ import annotations

import math
import shutil
import struct
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

from .config import Config

SAMPLE_RATE = 24000


def estimate_duration(text: str, language: str = "ja") -> float:
    """Rough narration length in seconds for a line of text."""
    if language == "ja":
        chars = len([c for c in text if not c.isspace()])
        return max(1.6, chars / 6.0)  # ~360 chars/min reading speed
    words = len(text.split())
    return max(1.6, words / 2.6)  # ~155 wpm


def wav_duration(path: str | Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


class TTSError(RuntimeError):
    pass


class VoicevoxTTS:
    name = "voicevox"

    def __init__(self, config: Config):
        self.config = config

    def is_available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.config.voicevox_url}/version")
            with urllib.request.urlopen(req, timeout=3) as resp:
                return resp.status == 200
        except (urllib.error.URLError, OSError):
            return False

    def synthesize(self, text: str, out_path: Path) -> Path:
        speaker = self.config.voicevox_speaker
        query_url = (
            f"{self.config.voicevox_url}/audio_query?"
            + urllib.parse.urlencode({"text": text, "speaker": speaker})
        )
        req = urllib.request.Request(query_url, data=b"", method="POST")
        with urllib.request.urlopen(req, timeout=self.config.voicevox_timeout) as resp:
            audio_query = resp.read()
        synth_url = (
            f"{self.config.voicevox_url}/synthesis?"
            + urllib.parse.urlencode({"speaker": speaker})
        )
        req = urllib.request.Request(
            synth_url, data=audio_query,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.config.voicevox_timeout) as resp:
            out_path.write_bytes(resp.read())
        return out_path


class EdgeTTS:
    """Optional: pip install edge-tts (free Microsoft neural voices)."""

    name = "edge-tts"

    def __init__(self, config: Config):
        self.config = config

    def is_available(self) -> bool:
        try:
            import edge_tts  # noqa: F401
            return True
        except ImportError:
            return False

    def synthesize(self, text: str, out_path: Path) -> Path:
        import asyncio

        import edge_tts

        mp3_path = out_path.with_suffix(".mp3")

        async def _run() -> None:
            communicate = edge_tts.Communicate(text, self.config.edge_tts_voice)
            await communicate.save(str(mp3_path))

        asyncio.run(_run())
        # Normalize to wav so downstream duration probing is uniform.
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp3_path), "-ar", str(SAMPLE_RATE), str(out_path)],
            check=True, capture_output=True,
        )
        mp3_path.unlink(missing_ok=True)
        return out_path


class PiperTTS:
    """Optional: local piper binary + voice model (fully offline English)."""

    name = "piper"

    def __init__(self, config: Config):
        self.config = config

    def is_available(self) -> bool:
        return bool(shutil.which("piper") and self.config.piper_model
                    and Path(self.config.piper_model).exists())

    def synthesize(self, text: str, out_path: Path) -> Path:
        subprocess.run(
            ["piper", "--model", self.config.piper_model, "--output_file", str(out_path)],
            input=text.encode("utf-8"), check=True, capture_output=True,
        )
        return out_path


class FallbackToneTTS:
    """Soft tone track matched to estimated reading time (no narration)."""

    name = "fallback-tone"

    def __init__(self, config: Config, language: str = "ja"):
        self.config = config
        self.language = language

    def is_available(self) -> bool:
        return True

    def synthesize(self, text: str, out_path: Path) -> Path:
        duration = estimate_duration(text, self.language)
        frames = int(duration * SAMPLE_RATE)
        # Gentle two-note chime per scene so timing is audible in previews.
        notes = [523.25, 659.25]  # C5, E5
        samples = bytearray()
        for i in range(frames):
            t = i / SAMPLE_RATE
            freq = notes[0] if t < 0.35 else notes[1]
            envelope = min(1.0, t / 0.05) * max(0.0, 1.0 - max(0.0, t - 0.7) / 0.4)
            amp = 0.08 * envelope if self.config.fallback_tone else 0.0
            value = int(amp * 32767 * math.sin(2 * math.pi * freq * t))
            samples += struct.pack("<h", value)
        with wave.open(str(out_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(bytes(samples))
        return out_path


def get_tts_engine(language: str, config: Config):
    """Return the best available TTS engine for the language."""
    if language == "ja" and config.use_voicevox:
        engine = VoicevoxTTS(config)
        if engine.is_available():
            return engine
    if language == "en":
        for cls in (EdgeTTS, PiperTTS):
            engine = cls(config)
            if engine.is_available():
                return engine
    return FallbackToneTTS(config, language)


def synthesize_scenes(script, work_dir: Path, config: Config) -> str:
    """Synthesize every scene; fills scene.audio_path and scene.duration.

    Returns the name of the engine actually used.
    """
    work_dir.mkdir(parents=True, exist_ok=True)
    engine = get_tts_engine(script.language, config)
    for index, scene in enumerate(script.scenes):
        out = work_dir / f"scene_{index:02d}.wav"
        try:
            engine.synthesize(scene.text, out)
        except Exception:
            engine = FallbackToneTTS(config, script.language)
            engine.synthesize(scene.text, out)
        scene.audio_path = str(out)
        try:
            scene.duration = wav_duration(out)
        except (wave.Error, EOFError):
            scene.duration = estimate_duration(scene.text, script.language)
    return engine.name
