"""FFmpeg rendering: motion backgrounds, xfade transitions, burned
animated subtitles, BGM mixing, and hardware encoder auto-detection.

Per-scene clips get a Ken Burns style zoom/pan so even generated
backgrounds move. Scenes are joined with ``xfade`` (video) and
``acrossfade`` (audio), then a final pass burns ASS subtitles (with
karaoke highlighting), mixes BGM (sidechain-ducked under narration),
adds synthesized transition sound effects, and loudness-normalizes the
result. Encoder preference: h264_nvenc (NVIDIA GPUs) ->
h264_videotoolbox (macOS) -> libx264.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .media import save_background
from .models import Script, VideoSpec
from .sfx import SFXError, transition_sfx_plan
from .subtitles import build_ass, scene_timings
from .templates import Template


class FFmpegError(RuntimeError):
    pass


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-15:])
        raise FFmpegError(f"FFmpeg failed ({proc.returncode}):\n{tail}\nCommand: {' '.join(cmd)}")


_encoder_cache: str | None = None


# Hardware encoders in preference order; libx264 is the CPU fallback.
HARDWARE_ENCODERS = ("h264_nvenc", "h264_videotoolbox")


def _probe_encoder(encoder: str) -> bool:
    """Check the encoder can actually encode here (listed != usable)."""
    probe = subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1",
         "-c:v", encoder, "-f", "null", "-"],
        capture_output=True, text=True,
    )
    return probe.returncode == 0


def detect_encoder(preferred: str = "auto") -> str:
    """Return the best working encoder: h264_nvenc (NVIDIA) ->
    h264_videotoolbox (macOS) -> libx264 (CPU)."""
    global _encoder_cache
    if preferred != "auto":
        return preferred
    if _encoder_cache:
        return _encoder_cache
    encoder = "libx264"
    if ffmpeg_available():
        listing = subprocess.run(
            ["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True
        ).stdout
        for candidate in HARDWARE_ENCODERS:
            # The encoder can be listed without a usable GPU/driver: probe it.
            if candidate in listing and _probe_encoder(candidate):
                encoder = candidate
                break
    _encoder_cache = encoder
    return encoder


def _encoder_args(encoder: str) -> list[str]:
    if encoder == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "23", "-b:v", "0"]
    if encoder == "h264_videotoolbox":
        # -q:v is a 1-100 quality scale (higher is better) on VideoToolbox.
        return ["-c:v", "h264_videotoolbox", "-q:v", "65"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]


def _is_ascii(text: str) -> bool:
    return all(ord(c) < 128 for c in text)


def _motion_filter(motion: str, width: int, height: int, frames: int, fps: int) -> str:
    """Ken Burns zoom/pan via zoompan on an upscaled still."""
    # Upscale first so zoompan does not jitter.
    base = f"scale={width * 3 // 2}:{height * 3 // 2}:force_original_aspect_ratio=increase,crop={width * 3 // 2}:{height * 3 // 2}"
    center = "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    if motion == "zoom_out":
        zoom = f"z='max(1.25-0.25*on/{frames},1.0)'"
        return f"{base},zoompan={zoom}:{center}:d={frames}:s={width}x{height}:fps={fps}"
    if motion == "pan_left":
        return (f"{base},zoompan=z='1.15':x='(iw-iw/zoom)*(1-on/{frames})':"
                f"y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}")
    if motion == "pan_right":
        return (f"{base},zoompan=z='1.15':x='(iw-iw/zoom)*on/{frames}':"
                f"y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}")
    if motion == "none":
        return f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps}"
    # zoom_in (default)
    zoom = f"z='min(1.0+0.25*on/{frames},1.25)'"
    return f"{base},zoompan={zoom}:{center}:d={frames}:s={width}x{height}:fps={fps}"


def _render_scene_clip(
    scene, index: int, spec: VideoSpec, template: Template,
    work_dir: Path, encoder: str, language: str = "ja", theme: str = "",
) -> Path:
    width, height = spec.size
    duration = max(scene.duration, 0.5)
    frames = max(1, int(round(duration * spec.fps)))
    out = work_dir / f"clip_{index:02d}.mp4"

    asset = Path(scene.asset) if scene.asset else None
    if asset and asset.exists() and asset.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv"):
        video_in = ["-stream_loop", "-1", "-i", str(asset)]
        vf = (f"scale={width}:{height}:force_original_aspect_ratio=increase,"
              f"crop={width}:{height},fps={spec.fps},trim=duration={duration:.3f},setpts=PTS-STARTPTS")
    else:
        if asset and asset.exists():
            bg_path = asset
        else:
            # Visual prompts are English image descriptions; showing them on
            # a Japanese video looks wrong, so only use them for English.
            if language == "en" and scene.visual_prompt:
                keyword = scene.visual_prompt.split(",")[0].strip()
            elif index == 0:
                keyword = theme
            else:
                keyword = ""
            bg_path = save_background(
                work_dir / f"bg_{index:02d}.png", width, height, template,
                seed_text=f"{scene.text}-{index}", keyword=keyword,
            )
        video_in = ["-loop", "1", "-i", str(bg_path)]
        vf = _motion_filter(spec.motion, width, height, frames, spec.fps)

    cmd = [
        "ffmpeg", "-y", *video_in, "-i", str(scene.audio_path),
        "-filter_complex",
        f"[0:v]{vf}[v];[1:a]aresample=48000,apad,atrim=0:{duration:.3f}[a]",
        "-map", "[v]", "-map", "[a]",
        "-t", f"{duration:.3f}", "-r", str(spec.fps),
        *_encoder_args(encoder), "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        str(out),
    ]
    _run(cmd)
    return out


def _join_clips(clips: list[Path], script: Script, spec: VideoSpec,
                work_dir: Path, encoder: str) -> Path:
    out = work_dir / "joined.mp4"
    if len(clips) == 1:
        shutil.copyfile(clips[0], out)
        return out
    td = min(spec.transition_duration, min(s.duration for s in script.scenes) / 2)
    inputs: list[str] = []
    for clip in clips:
        inputs += ["-i", str(clip)]
    filters = []
    # Video xfade chain; offsets account for accumulated overlap.
    offset = script.scenes[0].duration - td
    prev_v = "0:v"
    for i in range(1, len(clips)):
        label = f"v{i}"
        filters.append(
            f"[{prev_v}][{i}:v]xfade=transition={spec.transition}:"
            f"duration={td:.3f}:offset={offset:.3f}[{label}]"
        )
        prev_v = label
        offset += script.scenes[i].duration - td
    # Audio acrossfade chain.
    prev_a = "0:a"
    for i in range(1, len(clips)):
        label = f"a{i}"
        filters.append(f"[{prev_a}][{i}:a]acrossfade=d={td:.3f}[{label}]")
        prev_a = label
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", f"[{prev_v}]", "-map", f"[{prev_a}]",
        *_encoder_args(encoder), "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        str(out),
    ]
    _run(cmd)
    return out


def _final_pass(joined: Path, script: Script, spec: VideoSpec, template: Template,
                work_dir: Path, out_path: Path, encoder: str) -> Path:
    width, height = spec.size
    td = min(spec.transition_duration, min(s.duration for s in script.scenes) / 2) \
        if len(script.scenes) > 1 else 0.0
    total = script.total_duration - td * max(0, len(script.scenes) - 1)
    inputs = ["-i", str(joined)]
    filters = []
    video_label = "0:v"
    if spec.burn_subtitles:
        ass_path = work_dir / "subtitles.ass"
        ass_path.write_text(
            build_ass(script, width, height, transition_duration=td,
                      font_name=template.subtitle_font,
                      max_chars=template.subtitle_max_chars,
                      karaoke=spec.karaoke_subtitles),
            encoding="utf-8",
        )
        # Escape path for the ass filter (Windows drive colons etc.).
        escaped = str(ass_path.resolve()).replace("\\", "/").replace(":", "\\:")
        filters.append(f"[0:v]ass='{escaped}'[vout]")
        video_label = "vout"

    # --- audio graph: narration + ducked BGM + transition SFX ----------
    has_bgm = bool(spec.bgm_path and Path(spec.bgm_path).exists())
    sfx_plan: list[tuple[Path, float]] = []
    if spec.sfx_enabled and len(script.scenes) > 1:
        boundaries = [start for start, _ in scene_timings(script, td)[1:]]
        try:
            sfx_plan = transition_sfx_plan(boundaries, work_dir / "sfx", spec.sfx_dir)
        except SFXError:
            sfx_plan = []  # SFX are decoration; never fail the render for them
    audio_label = "0:a"
    if has_bgm or sfx_plan or spec.loudnorm:
        mix_inputs = ["narr"]
        if has_bgm and spec.bgm_ducking:
            # Split narration: one copy to the mix, one as the sidechain
            # that pushes the BGM down while someone is speaking.
            filters.append("[0:a]aresample=48000,asplit=2[narr][side]")
        else:
            filters.append("[0:a]aresample=48000[narr]")
        next_input = 1
        if has_bgm:
            inputs += ["-stream_loop", "-1", "-i", str(spec.bgm_path)]
            fade_out_start = max(0.0, total - 1.5)
            filters.append(
                f"[{next_input}:a]aresample=48000,volume={spec.bgm_volume},"
                f"afade=t=in:d=1,afade=t=out:st={fade_out_start:.2f}:d=1.5[bgmraw]"
            )
            next_input += 1
            if spec.bgm_ducking:
                filters.append(
                    "[bgmraw][side]sidechaincompress="
                    "threshold=0.02:ratio=8:attack=20:release=300[bgm]"
                )
            else:
                filters.append("[bgmraw]anull[bgm]")
            mix_inputs.append("bgm")
        for i, (sfx_path, at) in enumerate(sfx_plan):
            inputs += ["-i", str(sfx_path)]
            delay_ms = int(round(at * 1000))
            filters.append(
                f"[{next_input}:a]aresample=48000,volume={spec.sfx_volume},"
                f"adelay={delay_ms}|{delay_ms}[se{i}]"
            )
            next_input += 1
            mix_inputs.append(f"se{i}")
        if len(mix_inputs) > 1:
            joined_labels = "".join(f"[{label}]" for label in mix_inputs)
            filters.append(
                f"{joined_labels}amix=inputs={len(mix_inputs)}:duration=first:"
                "dropout_transition=0:normalize=0[mixed]"
            )
            audio_label = "mixed"
        else:
            audio_label = "narr"
        if spec.loudnorm:
            # Single-pass loudnorm to YouTube's -14 LUFS target. It works
            # at 192 kHz internally and can pad the tail, so resample back
            # and trim to the narration length.
            filters.append(
                f"[{audio_label}]loudnorm=I=-14:TP=-1.5:LRA=11,"
                f"aresample=48000,atrim=0:{total:.3f}[aout]"
            )
            audio_label = "aout"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not filters:
        shutil.copyfile(joined, out_path)
        return out_path
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", f"[{video_label}]" if video_label != "0:v" else "0:v",
        "-map", f"[{audio_label}]" if audio_label != "0:a" else "0:a",
        *_encoder_args(encoder), "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_path),
    ]
    try:
        _run(cmd)
    except FFmpegError:
        # Degrade gracefully instead of failing the whole render:
        # first drop subtitle burn-in (missing libass/fonts), then the
        # optional audio finishing (ducking/SFX/loudnorm).
        if spec.burn_subtitles:
            spec_retry = VideoSpec(**{**spec.__dict__, "burn_subtitles": False})
            return _final_pass(joined, script, spec_retry, template,
                               work_dir, out_path, encoder)
        if spec.sfx_enabled or spec.bgm_ducking or spec.loudnorm:
            spec_retry = VideoSpec(**{**spec.__dict__, "sfx_enabled": False,
                                      "bgm_ducking": False, "loudnorm": False})
            return _final_pass(joined, script, spec_retry, template,
                               work_dir, out_path, encoder)
        raise
    return out_path


def render_video(
    script: Script,
    spec: VideoSpec,
    template: Template,
    work_dir: Path,
    out_path: Path,
) -> Path:
    """Render the full video. Scenes must already have audio + duration."""
    if not ffmpeg_available():
        raise FFmpegError(
            "FFmpeg not found. Install it from https://ffmpeg.org/download.html "
            "and make sure `ffmpeg` is on your PATH."
        )
    work_dir.mkdir(parents=True, exist_ok=True)
    encoder = detect_encoder(spec.encoder)
    clips = [
        _render_scene_clip(scene, i, spec, template, work_dir, encoder,
                           language=script.language, theme=script.theme)
        for i, scene in enumerate(script.scenes)
    ]
    joined = _join_clips(clips, script, spec, work_dir, encoder)
    return _final_pass(joined, script, spec, template, work_dir, out_path, encoder)
