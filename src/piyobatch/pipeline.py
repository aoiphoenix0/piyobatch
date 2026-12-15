"""End-to-end pipeline with cache / resume and batch generation.

Each job gets a cache directory keyed by its inputs. Completed steps
(script, TTS, subtitles, thumbnail, metadata, render) are recorded in
``state.json``; re-running the same job skips finished steps, and a failed
render can be resumed without redoing TTS. Use ``force=True`` to redo all.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .metadata import generate_metadata
from .models import Genre, Script, VideoSpec
from .script_gen import generate_script
from .subtitles import build_srt
from .templates import Template, get_template
from .thumbnail import make_thumbnail
from .tts import synthesize_scenes
from .video import render_video


@dataclass
class JobRequest:
    theme: str
    genre: Genre = Genre.TRIVIA
    language: str = "ja"
    aspect: str = "9:16"
    template: str = "default"
    bgm_path: str | None = None
    assets: list[str] = field(default_factory=list)  # per-scene image/video paths
    script: Script | None = None  # pre-written script (preview/edit flow)

    def cache_key(self) -> str:
        raw = json.dumps({
            "theme": self.theme, "genre": self.genre.value,
            "language": self.language, "aspect": self.aspect,
            "template": self.template, "bgm": self.bgm_path,
            "assets": self.assets,
            "script": self.script.to_dict() if self.script else None,
        }, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


@dataclass
class JobResult:
    theme: str
    video_path: Path
    thumbnail_path: Path
    subtitle_path: Path
    metadata: dict
    script: Script
    tts_engine: str
    elapsed_seconds: float
    from_cache: bool = False


def _slug(text: str) -> str:
    slug = re.sub(r"[^\w\-]+", "_", text.strip(), flags=re.UNICODE).strip("_")
    return slug[:40] or "video"


class Pipeline:
    def __init__(self, config: Config | None = None, template_dir: str | Path | None = "templates"):
        self.config = config or Config()
        self.template_dir = template_dir

    # -- individual steps (also usable standalone for preview/edit) --------
    def make_script(self, request: JobRequest) -> Script:
        if request.script is not None:
            return request.script
        return generate_script(request.theme, request.genre, request.language, self.config)

    def run(self, request: JobRequest, force: bool = False,
            spec_override: VideoSpec | None = None, log=print) -> JobResult:
        started = time.time()
        template: Template = get_template(request.template, self.template_dir)
        cache_dir = Path(self.config.cache_dir) / request.cache_key()
        cache_dir.mkdir(parents=True, exist_ok=True)
        state_path = cache_dir / "state.json"
        state = {}
        if state_path.exists() and not force:
            state = json.loads(state_path.read_text(encoding="utf-8"))

        def save_state() -> None:
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                                  encoding="utf-8")

        # 1. Script ------------------------------------------------------
        script_path = cache_dir / "script.json"
        if "script" in state and script_path.exists():
            script = Script.from_dict(json.loads(script_path.read_text(encoding="utf-8")))
            log(f"[cache] script: {script.title}")
        else:
            script = self.make_script(request)
            for i, asset in enumerate(request.assets):
                if i < len(script.scenes):
                    script.scenes[i].asset = asset
            script_path.write_text(json.dumps(script.to_dict(), ensure_ascii=False, indent=2),
                                   encoding="utf-8")
            state["script"] = True
            save_state()
            log(f"[script] {script.title} ({script.source}, {len(script.scenes)} scenes)")

        # 2. TTS ----------------------------------------------------------
        audio_dir = cache_dir / "audio"
        if "tts" in state and all(
            s.audio_path and Path(s.audio_path).exists() for s in script.scenes
        ):
            tts_engine = state.get("tts_engine", "cache")
            log(f"[cache] tts ({tts_engine})")
        else:
            tts_engine = synthesize_scenes(script, audio_dir, self.config)
            script_path.write_text(json.dumps(script.to_dict(), ensure_ascii=False, indent=2),
                                   encoding="utf-8")
            state["tts"] = True
            state["tts_engine"] = tts_engine
            save_state()
            log(f"[tts] engine={tts_engine}, total {script.total_duration:.1f}s")

        spec = spec_override or VideoSpec(
            aspect=request.aspect,
            motion=template.motion,
            transition=template.transition,
            transition_duration=template.transition_duration,
            bgm_path=request.bgm_path,
            bgm_volume=template.bgm_volume,
            karaoke_subtitles=self.config.karaoke_subtitles,
            bgm_ducking=self.config.bgm_ducking,
            sfx_enabled=self.config.sfx_enabled,
            sfx_volume=self.config.sfx_volume,
            sfx_dir=self.config.sfx_dir,
            loudnorm=self.config.loudnorm,
        )

        out_dir = Path(self.config.output_dir) / _slug(request.theme)
        out_dir.mkdir(parents=True, exist_ok=True)
        video_path = out_dir / "video.mp4"
        thumbnail_path = out_dir / "thumbnail.png"
        subtitle_path = out_dir / "subtitles.srt"
        metadata_path = out_dir / "metadata.json"

        # 3. Subtitles / thumbnail / metadata ----------------------------
        td = spec.transition_duration if len(script.scenes) > 1 else 0.0
        subtitle_path.write_text(build_srt(script, transition_duration=td), encoding="utf-8")
        thumb_w, thumb_h = (720, 1280) if request.aspect == "9:16" else (1280, 720)
        make_thumbnail(script.title, thumbnail_path, template, thumb_w, thumb_h)
        metadata = generate_metadata(script)
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
        log(f"[meta] {metadata['title']}")

        # 4. Render --------------------------------------------------------
        # Fingerprint the render settings so toggling SFX / ducking /
        # loudnorm / karaoke re-renders instead of serving a stale cache.
        render_fingerprint = hashlib.sha256(json.dumps(
            spec.__dict__, ensure_ascii=False, sort_keys=True, default=str,
        ).encode("utf-8")).hexdigest()[:16]
        from_cache = False
        if ("render" in state and state.get("render_fingerprint") == render_fingerprint
                and video_path.exists() and video_path.stat().st_size > 0):
            from_cache = True
            log(f"[cache] video: {video_path}")
        else:
            render_video(script, spec, template, cache_dir / "render", video_path)
            state["render"] = True
            state["render_fingerprint"] = render_fingerprint
            save_state()
            log(f"[render] {video_path}")

        return JobResult(
            theme=request.theme,
            video_path=video_path,
            thumbnail_path=thumbnail_path,
            subtitle_path=subtitle_path,
            metadata=metadata,
            script=script,
            tts_engine=tts_engine,
            elapsed_seconds=time.time() - started,
            from_cache=from_cache,
        )

    def run_batch(self, requests: list[JobRequest], force: bool = False,
                  log=print) -> list[JobResult]:
        """Generate many videos; one failure does not stop the batch."""
        results: list[JobResult] = []
        for i, request in enumerate(requests, start=1):
            log(f"=== [{i}/{len(requests)}] {request.theme} ===")
            try:
                results.append(self.run(request, force=force, log=log))
            except Exception as exc:  # keep the batch going, report at the end
                log(f"[error] {request.theme}: {exc}")
        log(f"Batch done: {len(results)}/{len(requests)} succeeded")
        return results
