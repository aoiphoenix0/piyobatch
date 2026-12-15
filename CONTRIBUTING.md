# Contributing to PiyoBatch

Thanks for your interest! PiyoBatch aims to be the free, local-first way to
make short videos — contributions of code, templates, translations and docs
are all welcome.

## Ground rules

- **No paid-API dependencies in core.** Optional integrations must degrade
  gracefully when the service/key is absent.
- **Local-first & private.** Nothing leaves the user's machine by default.
- **Beginner-friendly.** If a change needs explanation, update the README.
- **Respect third-party terms** (VOICEVOX voices, fonts, music, footage).
  Do not commit assets you don't have rights to, API keys, or personal data.

## Development setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   /   Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest
```

FFmpeg must be on your PATH for the rendering tests (they skip without it).

## Project layout

```
src/piyobatch/
  models.py      Script / Scene / VideoSpec dataclasses (shared contract)
  config.py      configuration (file + env)
  script_gen.py  Ollama + template fallback script generation
  tts.py         VOICEVOX / edge-tts / piper / fallback tone
  subtitles.py   SRT + animated ASS
  media.py       generated backgrounds, font discovery
  video.py       FFmpeg rendering (motion, xfade, BGM, NVENC)
  thumbnail.py   Pillow thumbnails
  metadata.py    title / description / hashtags
  templates.py   shareable JSON/YAML templates
  pipeline.py    orchestration, cache/resume, batch
  cli.py / gui.py
templates/       sample templates (add yours here!)
tests/
```

Modules communicate through the dataclasses in `models.py`, so a new TTS
engine or script generator can be added without touching the pipeline.

## Making changes

1. Open an issue first for larger features (template ideas can go straight
   to a PR).
2. Add or update tests for behavior changes.
3. Keep `python -m pytest` green.
4. Update `CHANGELOG.md` under "Unreleased".

## Sharing a template

Copy a file in `templates/`, tweak colors/motion/subtitles, and open a PR.
Template-only PRs are a great first contribution.

## Code style

- Python 3.10+, type hints on public functions, docstrings explaining *why*.
- Standard library first; new dependencies need justification in the PR.
