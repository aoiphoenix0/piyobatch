"""Command line interface.

Examples:
  piyobatch generate --theme "富士山" --genre trivia --aspect 9:16
  piyobatch generate --theme "Mt. Fuji" --genre japan_culture --lang en
  piyobatch batch themes.txt --genre ranking
  piyobatch script --theme "宇宙" --genre trivia        # preview only
  piyobatch templates
  piyobatch doctor
  piyobatch gui
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import Config
from .models import Genre, VideoSpec
from .pipeline import JobRequest, Pipeline
from .templates import list_templates


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--genre", default="trivia",
                        choices=[g.value for g in Genre], help="video genre")
    parser.add_argument("--lang", default="ja", choices=["ja", "en"], help="language")
    parser.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    parser.add_argument("--template", default="default", help="template name or path")
    parser.add_argument("--bgm", default=None, help="path to BGM audio file")
    parser.add_argument("--assets", nargs="*", default=[],
                        help="per-scene image/video asset paths")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--config", default=None, help="JSON/YAML config file")
    parser.add_argument("--no-ollama", action="store_true", help="use template scripts only")
    parser.add_argument("--no-voicevox", action="store_true", help="skip VOICEVOX TTS")
    parser.add_argument("--no-sfx", action="store_true",
                        help="disable transition sound effects")
    parser.add_argument("--sfx-volume", type=float, default=None,
                        help="transition SFX volume (default 0.5)")
    parser.add_argument("--sfx-dir", default=None,
                        help="directory with your own SFX files (default assets/se)")
    parser.add_argument("--no-ducking", action="store_true",
                        help="do not lower BGM under narration")
    parser.add_argument("--no-loudnorm", action="store_true",
                        help="disable loudness normalization (-14 LUFS)")
    parser.add_argument("--no-karaoke", action="store_true",
                        help="disable karaoke subtitle highlighting")
    parser.add_argument("--force", action="store_true", help="ignore cache and regenerate")


def _config_from(args) -> Config:
    config = Config.load(args.config)
    if args.output_dir:
        config.output_dir = args.output_dir
    if getattr(args, "no_ollama", False):
        config.use_ollama = False
    if getattr(args, "no_voicevox", False):
        config.use_voicevox = False
    if getattr(args, "no_sfx", False):
        config.sfx_enabled = False
    if getattr(args, "sfx_volume", None) is not None:
        config.sfx_volume = args.sfx_volume
    if getattr(args, "sfx_dir", None):
        config.sfx_dir = args.sfx_dir
    if getattr(args, "no_ducking", False):
        config.bgm_ducking = False
    if getattr(args, "no_loudnorm", False):
        config.loudnorm = False
    if getattr(args, "no_karaoke", False):
        config.karaoke_subtitles = False
    return config


def _request_from(args, theme: str) -> JobRequest:
    return JobRequest(
        theme=theme,
        genre=Genre.from_str(args.genre),
        language=args.lang,
        aspect=args.aspect,
        template=args.template,
        bgm_path=args.bgm,
        assets=list(args.assets),
    )


def cmd_generate(args) -> int:
    pipeline = Pipeline(_config_from(args))
    result = pipeline.run(_request_from(args, args.theme), force=args.force)
    print(f"\nDone in {result.elapsed_seconds:.1f}s")
    print(f"  Video:     {result.video_path}")
    print(f"  Thumbnail: {result.thumbnail_path}")
    print(f"  Subtitles: {result.subtitle_path}")
    print(f"  Title:     {result.metadata['title']}")
    print(f"  Hashtags:  {result.metadata['hashtags']}")
    return 0


def cmd_batch(args) -> int:
    themes = [line.strip() for line in Path(args.file).read_text(encoding="utf-8").splitlines()
              if line.strip() and not line.strip().startswith("#")]
    if not themes:
        print("No themes found in file.", file=sys.stderr)
        return 1
    pipeline = Pipeline(_config_from(args))
    results = pipeline.run_batch([_request_from(args, t) for t in themes], force=args.force)
    for result in results:
        print(f"  {result.theme}: {result.video_path}")
    return 0 if len(results) == len(themes) else 1


def cmd_script(args) -> int:
    """Preview (and optionally save) the script before rendering."""
    pipeline = Pipeline(_config_from(args))
    script = pipeline.make_script(_request_from(args, args.theme))
    print(f"Title: {script.title}  (source: {script.source})")
    for i, scene in enumerate(script.scenes, start=1):
        print(f"  {i}. {scene.text}")
        if scene.visual_prompt:
            print(f"     visual: {scene.visual_prompt}")
    if args.save:
        Path(args.save).write_text(
            json.dumps(script.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved to {args.save} (edit it, then pass --script-file to generate)")
    return 0


def cmd_templates(args) -> int:
    for name, tpl in sorted(list_templates("templates").items()):
        print(f"{name:16s} {tpl.description}")
    return 0


def cmd_doctor(args) -> int:
    from .script_gen import OllamaScriptGenerator
    from .tts import EdgeTTS, PiperTTS, VoicevoxTTS
    from .video import detect_encoder, ffmpeg_available

    config = Config.load(args.config)
    encoder = detect_encoder()
    checks = [
        ("FFmpeg", ffmpeg_available(), "required for rendering: https://ffmpeg.org"),
        ("Hardware encoder", encoder != "libx264",
         f"encoder in use: {encoder} "
         "(h264_nvenc / h264_videotoolbox / libx264 fallback)"),
        ("Ollama", OllamaScriptGenerator(config).is_available(),
         f"{config.ollama_url} model={config.ollama_model} (optional, template fallback)"),
        ("VOICEVOX", VoicevoxTTS(config).is_available(),
         f"{config.voicevox_url} (optional, tone fallback)"),
        ("edge-tts", EdgeTTS(config).is_available(), "optional English TTS: pip install edge-tts"),
        ("piper", PiperTTS(config).is_available(), "optional offline English TTS"),
    ]
    for name, ok, note in checks:
        print(f"[{'OK ' if ok else '-- '}] {name:20s} {note}")
    return 0


def cmd_gui(args) -> int:
    from .gui import main as gui_main

    gui_main(_config_from(args) if hasattr(args, "config") else Config())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="piyobatch",
                                     description="Local-first AI video generator")
    parser.add_argument("--version", action="version", version=f"piyobatch {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="generate one video from a theme")
    gen.add_argument("--theme", required=True)
    gen.add_argument("--script-file", default=None,
                     help="JSON script saved by `piyobatch script --save` (edited preview)")
    _add_common(gen)
    gen.set_defaults(func=cmd_generate)

    batch = sub.add_parser("batch", help="generate videos for many themes (one per line)")
    batch.add_argument("file")
    _add_common(batch)
    batch.set_defaults(func=cmd_batch)

    script = sub.add_parser("script", help="preview the script without rendering")
    script.add_argument("--theme", required=True)
    script.add_argument("--save", default=None, help="save script JSON for editing")
    _add_common(script)
    script.set_defaults(func=cmd_script)

    templates = sub.add_parser("templates", help="list available templates")
    templates.set_defaults(func=cmd_templates)

    doctor = sub.add_parser("doctor", help="check FFmpeg / Ollama / VOICEVOX availability")
    doctor.add_argument("--config", default=None)
    doctor.set_defaults(func=cmd_doctor)

    gui = sub.add_parser("gui", help="open the beginner-friendly GUI")
    gui.add_argument("--config", default=None)
    gui.add_argument("--output-dir", default=None)
    gui.set_defaults(func=cmd_gui)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if getattr(args, "script_file", None):
        from .models import Script

        script = Script.from_dict(
            json.loads(Path(args.script_file).read_text(encoding="utf-8")))
        pipeline = Pipeline(_config_from(args))
        request = _request_from(args, script.theme)
        request.script = script
        result = pipeline.run(request, force=args.force)
        print(f"Done: {result.video_path}")
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
