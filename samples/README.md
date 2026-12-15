# Samples

- `sample_trivia_fujisan_9x16.mp4` — generated with the template script
  fallback and fallback tone track (no Ollama / VOICEVOX in the build
  environment), rendered at 540x960 to keep the repository small.
  Includes the v0.2 audio finishing: synthesized transition SFX, BGM
  ducking, -14 LUFS loudness normalization, and karaoke subtitle
  highlighting.
  Production default is 1080x1920. With Ollama + VOICEVOX running, the same
  command produces an original script with real Japanese narration:

  ```bash
  piyobatch generate --theme "富士山" --genre trivia --aspect 9:16
  ```

- `sample_thumbnail.png` — auto-generated thumbnail for the same video.
