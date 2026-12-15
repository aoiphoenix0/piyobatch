# Roadmap

PiyoBatch's goal: the free, local-first, beginner-friendly way to produce
short-form videos in Japanese and English — good enough that creators choose
it over paid cloud tools, and open enough that the community extends it.

## v0.1 — MVP (done)

- [x] Ollama script generation + 7-genre template fallback (ja/en)
- [x] VOICEVOX / edge-tts / piper TTS with fallback
- [x] Animated subtitles (ASS burn-in + SRT)
- [x] FFmpeg motion rendering, transitions, BGM, NVENC, 9:16/16:9/1:1
- [x] Batch generation with cache/resume
- [x] Templates (JSON/YAML), thumbnail + metadata generation
- [x] CLI + tkinter GUI, Windows setup, tests, CI

## v0.2 — Quality & assets

- [ ] Remotion scene templates (richer typography/animation) as an
      alternative renderer behind the same pipeline interface
- [ ] Local image generation hooks (e.g. Stable Diffusion / ComfyUI on
      RTX 3070-class GPUs) for scene visuals from `visual_prompt`
- [ ] Free stock footage connectors (Pexels/Pixabay APIs, optional keys)
      with automatic credit lines in the description
- [x] Word/character-level subtitle highlighting (karaoke `\k` tags,
      even-split timing; forced-alignment hook ready for WhisperX etc.)
- [x] Sound effects on transitions (synthesized whoosh/pop by default,
      user files in `assets/se/` override)
- [x] BGM auto-ducking under narration (sidechain compression)
- [x] Loudness normalization (YouTube -14 LUFS target)

## v0.3 — Creator workflow

- [ ] Template gallery (community templates with preview thumbnails)
- [ ] GUI preview player + per-scene script/asset editing
- [ ] Series mode: numbered episodes from one theme list
- [ ] More languages (ko, zh, es) for scripts and TTS

## v1.0 — Ecosystem

- [ ] Plugin API for TTS / script / renderer backends
- [ ] One-click Windows installer (bundled FFmpeg)
- [ ] Documentation site with tutorials in Japanese and English
- [ ] Community template & genre packs

## Growth & feedback plan

- Publish on GitHub with bilingual README, demo videos and clear
  "no API key" positioning; announce on Qiita/Zenn (ja) and
  r/opensource, Hacker News Show HN, Product Hunt (en).
- Collect feedback via GitHub Issues/Discussions and a template-request
  issue form; ship small releases frequently and keep the changelog honest.
- No bought stars, no fake users, no fake commits — growth comes from
  being genuinely useful. See docs/codex-for-oss.md for how this maps to
  the Codex for Open Source program.
