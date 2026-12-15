# Changelog

All notable changes to PiyoBatch are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-15

### Added
- macOS support: `h264_videotoolbox` hardware encoder auto-detection
  (preference: NVENC -> VideoToolbox -> libx264, each verified by a real
  encode probe) and `setup.sh` for macOS/Linux.
- Transition sound effects: whoosh/pop synthesized locally with FFmpeg
  (no external assets), played on scene changes. Drop your own files in
  `assets/se/` to override; `--no-sfx`, `--sfx-volume`, `--sfx-dir`.
- BGM auto-ducking under narration via FFmpeg `sidechaincompress`
  (`--no-ducking` to disable).
- Loudness normalization of the final mix to -14 LUFS via `loudnorm`
  (`--no-loudnorm` to disable).
- Karaoke subtitle highlighting (`\k` tags): character-level for
  Japanese, word-level for English, timed from narration length with an
  injectable aligner hook for future forced alignment (`--no-karaoke`).
- GUI checkboxes for SFX / ducking / loudnorm / karaoke; matching
  `Config` fields (`sfx_enabled`, `sfx_volume`, `sfx_dir`,
  `bgm_ducking`, `loudnorm`, `karaoke_subtitles`).

### Changed
- Render cache now fingerprints render settings, so toggling audio
  options re-renders instead of serving a stale cached video.
- Final audio mix uses `amix normalize=0` so narration level is no
  longer halved when BGM/SFX are mixed in.

## [0.1.0] - 2026-12-15

### Added
- Initial MVP: theme-to-video pipeline running fully locally.
- Script generation via Ollama with 7-genre Japanese/English template fallback.
- TTS chain: VOICEVOX (ja), edge-tts / piper (en), fallback tone track.
- Animated ASS subtitles burned in + SRT export, timed from narration audio.
- FFmpeg rendering: Ken Burns motion, xfade transitions, BGM mixing,
  9:16 / 16:9 / 1:1, NVENC auto-detection with libx264 fallback.
- Pillow thumbnails; title / description / hashtag generation.
- Batch generation with per-job cache and resume.
- Shareable JSON/YAML templates (5 built-in + samples in `templates/`).
- CLI (`generate`, `batch`, `script`, `templates`, `doctor`, `gui`) and a
  tkinter beginner GUI with no extra dependencies.
- Windows setup scripts (`setup.bat`, `install.ps1`), pytest suite,
  GitHub Actions CI, issue/PR templates.
