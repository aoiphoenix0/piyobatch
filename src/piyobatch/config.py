"""Configuration: dataclass + optional JSON/YAML file + environment overrides."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass
class Config:
    # Ollama (local LLM for script generation)
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.1"
    ollama_timeout: float = 120.0
    use_ollama: bool = True
    # VOICEVOX (Japanese TTS)
    voicevox_url: str = "http://127.0.0.1:50021"
    voicevox_speaker: int = 3
    voicevox_timeout: float = 60.0
    use_voicevox: bool = True
    # English TTS (optional extras)
    edge_tts_voice: str = "en-US-AriaNeural"
    piper_model: str = ""  # path to a piper .onnx voice model
    # Fallback narration tone when no TTS engine is available
    fallback_tone: bool = True
    # Audio finishing (v0.2): transition SFX, BGM ducking, loudnorm,
    # karaoke subtitle highlighting. All default on, all switchable.
    sfx_enabled: bool = True
    sfx_volume: float = 0.5
    sfx_dir: str = "assets/se"  # drop your own .wav/.mp3 here to override
    bgm_ducking: bool = True
    loudnorm: bool = True
    karaoke_subtitles: bool = True
    # Output
    output_dir: str = "output"
    cache_dir: str = ".piyobatch-cache"

    @classmethod
    def load(cls, path: str | Path | None = None) -> "Config":
        cfg = cls()
        if path:
            text = Path(path).read_text(encoding="utf-8")
            if str(path).endswith((".yaml", ".yml")):
                try:
                    import yaml  # optional dependency
                except ImportError as exc:
                    raise RuntimeError(
                        "YAML config requires PyYAML: pip install pyyaml "
                        "(or use a .json config instead)"
                    ) from exc
                data = yaml.safe_load(text) or {}
            else:
                data = json.loads(text)
            known = {f.name for f in fields(cls)}
            for key, value in data.items():
                if key in known:
                    setattr(cfg, key, value)
        # Environment overrides: PIYOBATCH_OLLAMA_MODEL etc.
        for f in fields(cls):
            env = os.environ.get(f"PIYOBATCH_{f.name.upper()}")
            if env is not None:
                current = getattr(cfg, f.name)
                if isinstance(current, bool):
                    setattr(cfg, f.name, env.lower() in ("1", "true", "yes"))
                elif isinstance(current, int):
                    setattr(cfg, f.name, int(env))
                elif isinstance(current, float):
                    setattr(cfg, f.name, float(env))
                else:
                    setattr(cfg, f.name, env)
        return cfg
