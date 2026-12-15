# PiyoBatch

[![CI](https://github.com/aoiphoenix0/piyobatch/actions/workflows/ci.yml/badge.svg)](https://github.com/aoiphoenix0/piyobatch/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

**Theme in, Shorts out — a local-first AI video generator that runs entirely on your PC.**

▶️ [Watch a sample video](samples/sample_trivia_fujisan_9x16.mp4) ·
🖼️ [Sample thumbnail](samples/sample_thumbnail.png) ·
🚀 [Quick start](#quick-start)

PiyoBatch turns a single theme (e.g. "Mt. Fuji") into a ready-to-upload
vertical video: script, narration, animated subtitles, motion backgrounds,
transitions, BGM mixing, thumbnail, title, description and hashtags.

No paid APIs. No API keys. No usage limits. Everything runs locally with
free tools — and every stage has a built-in fallback, so it works even
before you install the optional AI engines.

[日本語README](README_ja.md)

## Why PiyoBatch?

Most "AI shorts generators" quietly depend on paid cloud APIs (OpenAI,
ElevenLabs, stock-footage subscriptions) and stop working when your credits
run out. PiyoBatch is designed the other way around:

| | PiyoBatch | Typical cloud-based generators |
|---|---|---|
| Cost | Free, forever | API credits / subscriptions |
| API keys | None required | Required |
| Privacy | 100% local | Themes & scripts sent to cloud |
| Japanese narration | VOICEVOX (free, local) | Often paid or unsupported |
| English narration | edge-tts / piper (free) | Paid TTS |
| Batch generation | Built in, with cache/resume | Rare |
| Templates | Shareable JSON/YAML files | Hard-coded |
| Beginner GUI | Yes (no extra deps) | CLI only, often |

See [docs/competitor-analysis.md](docs/competitor-analysis.md) for a detailed
comparison with MoneyPrinterTurbo, ShortGPT and others.

## Features

- **Script generation** — local LLM via [Ollama](https://ollama.com), with a
  hand-written template fallback for 7 genres (kids education, ranking,
  trivia, game guide, product intro, Japan culture, news) in Japanese and
  English.
- **Narration** — [VOICEVOX](https://voicevox.hiroshiba.jp) for Japanese,
  edge-tts / piper for English, automatic fallback when unavailable.
- **Animated subtitles** — ASS pop-in captions burned into the video, plus
  an SRT file, timed from the actual narration audio. Karaoke highlighting
  (`\k` tags) sweeps character-by-character (Japanese) or word-by-word
  (English); disable with `--no-karaoke`.
- **Audio finishing** — synthesized whoosh/pop sound effects on scene
  transitions (no external assets needed; drop your own files into
  `assets/se/` to override), BGM auto-ducking under narration via
  sidechain compression, and loudness normalization to -14 LUFS.
  Toggle with `--no-sfx` / `--no-ducking` / `--no-loudnorm`, tune with
  `--sfx-volume` / `--sfx-dir`.
- **Motion, not slideshows** — Ken Burns zoom/pan on every scene, xfade
  transitions, generated gradient backgrounds or your own image/video assets.
- **Aspect ratios** — 9:16 (Shorts/Reels/TikTok), 16:9, 1:1.
- **Batch generation** — many themes at once, with per-job cache and resume:
  finished steps are skipped on re-run.
- **GPU rendering** — hardware encoder auto-detection: NVENC (NVIDIA/RTX)
  on Windows/Linux, VideoToolbox on macOS, libx264 CPU fallback.
- **Thumbnail + metadata** — Pillow thumbnail, title, description, hashtags.
- **Templates** — share looks as JSON/YAML files in `templates/`.
- **Preview & edit** — dump the script, edit it, then render from your edit.
- **Beginner GUI** — `piyobatch gui`, built on tkinter (standard library).

## Quick start

Requirements: Python 3.10+ and [FFmpeg](https://ffmpeg.org/download.html) on
your PATH. That's it — Ollama and VOICEVOX are optional quality upgrades.

### Windows

```bat
setup.bat
.venv\Scripts\activate
piyobatch generate --theme "富士山" --genre trivia
```

Or with PowerShell: `.\install.ps1`

### macOS / Linux

```bash
./setup.sh
source .venv/bin/activate
piyobatch generate --theme "Mt. Fuji" --genre japan_culture --lang en
```

`setup.sh` creates `.venv` and installs PiyoBatch into it. If FFmpeg is
missing it tells you how to install it — on macOS that's
`brew install ffmpeg` ([Homebrew](https://brew.sh)). Rendering on a Mac
uses the VideoToolbox hardware encoder automatically when available.

Check what is available on your machine:

```bash
piyobatch doctor
```

## Usage

```bash
# One video
piyobatch generate --theme "宇宙の雑学" --genre trivia --aspect 9:16

# English video with a template and BGM
piyobatch generate --theme "Kyoto in autumn" --genre japan_culture --lang en \
  --template calm_culture --bgm assets/bgm.mp3

# Preview / edit the script first
piyobatch script --theme "猫" --genre kids_education --save script.json
# ... edit script.json ...
piyobatch generate --theme "猫" --script-file script.json

# Batch: one theme per line
piyobatch batch themes.txt --genre ranking

# GUI for beginners
piyobatch gui
```

Output lands in `output/<theme>/`: `video.mp4`, `thumbnail.png`,
`subtitles.srt`, `metadata.json`.

### Optional quality upgrades (all free & local)

1. **Ollama** — install from <https://ollama.com>, then `ollama pull llama3.1`.
   PiyoBatch detects it automatically and writes original scripts.
2. **VOICEVOX** — install from <https://voicevox.hiroshiba.jp> and start the
   engine; Japanese narration becomes real speech. Please follow the
   [VOICEVOX terms](https://voicevox.hiroshiba.jp/term/) and each voice
   character's terms when publishing.
3. **edge-tts** — `pip install edge-tts` for free English neural voices.

## Configuration

Copy `config.example.json` to `config.json` and pass `--config config.json`,
or use environment variables (`PIYOBATCH_OLLAMA_MODEL`, …). See
`src/piyobatch/config.py` for all options.

## Templates

Templates are JSON/YAML files controlling colors, motion, transitions,
subtitle style and BGM level. Built-ins: `default`, `kids_pop`,
`ranking_gold`, `calm_culture`, `game_neon`. Add your own to `templates/`
and share them — see the samples in that folder.

## Development

```bash
pip install -e ".[dev]"
python -m pytest
```

Architecture is modular (`script_gen`, `tts`, `subtitles`, `sfx`, `video`,
`thumbnail`, `metadata`, `pipeline`, `cli`, `gui`) so each stage can be
improved or replaced independently. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md). Highlights: Remotion-based scene templates,
local image generation hooks, stock-footage connectors, forced-alignment
karaoke timing, and a template gallery.

## License

Source code: [MIT](LICENSE).

**Not covered by the MIT license:** the original chick / background / hat
artwork shown in samples and documentation (`assets/`). Those images are
provided for illustration only and may not be redistributed or used
commercially. Third-party assets, voices and fonts remain under their own
terms — see [LICENSE](LICENSE) for details.

## Disclaimer

PiyoBatch does not upload videos automatically and does not help evade any
platform's policies. You are responsible for the content you generate and
publish, including rights to any assets, music and voices you use.
