# Hacker News「Show HN」ドラフト

## 注意点

- Show HNは「自分が作ったものを見せて議論する」場。マーケティング文句は嫌われる。技術的な正直さが最優先。
- タイトルに絵文字・誇大表現を入れない。「Show HN:」で始める。
- 投稿後数時間はコメントに張り付いて全部答える。批判にも技術的に答える。
- 自分や知人による投票依頼は厳禁（検知されるとペナルティ）。
- 反応が薄くても再投稿を繰り返さない。

## Title

```
Show HN: PiyoBatch – Local-first AI Shorts generator (Ollama + VOICEVOX + FFmpeg, no API keys)
```

## Body（テキスト投稿の場合）

```
Hi HN,

I built PiyoBatch, an open-source tool that turns a theme into a vertical
short-form video (script, narration, karaoke subtitles, motion,
transitions, SFX, BGM, thumbnail, metadata) entirely on your own machine.

Motivation: most AI shorts generators I tried depend on paid cloud APIs
(OpenAI, ElevenLabs, stock subscriptions) and stop when credits run out.
I wanted to see how far free local tools get you:

- Script: Ollama (any local model), with a hand-written template fallback
  for 7 genres in Japanese/English so it works with zero setup
- Narration: VOICEVOX (Japanese), edge-tts/piper (English), tone fallback
- Rendering: FFmpeg filter graphs — Ken Burns motion, xfade transitions,
  ASS karaoke subtitles timed from the narration audio, synthesized
  transition SFX (lavfi pink noise, no assets), sidechain BGM ducking,
  loudnorm to -14 LUFS, NVENC/VideoToolbox detection with CPU fallback
- Batch generation with per-job caching so re-runs skip finished stages
- Beginner GUI in tkinter (stdlib only), templates as shareable JSON/YAML

Honest limitations: it's an alpha, script quality is whatever your local
model gives you, the fallback narration is just a tone track, and
rendering 1080x1920 on CPU takes ~2 min/video. It also deliberately does
not auto-upload anything.

MIT licensed: https://github.com/aoiphoenix0/piyobatch

I'd appreciate feedback on the architecture (each stage is a separate
module with dataclass contracts) and on whether the fallback-first design
makes sense.
```

## 想定されるツッコミへの心構え

- 「AIスロップ量産ツールでは？」→ 自動投稿はしない、台本は編集可能、人間のレビュー前提であることを説明。用途は知育・雑学・文化紹介等。
- 「MoneyPrinterTurboと何が違う？」→ [faq.md](../faq.md) の競合比較を参照。ローカル完結が既定、VOICEVOX日本語、GUI、一括・再開。
- 「edge-ttsは結局オンラインでは？」→ その通りで、任意の選択肢。完全ローカルにしたい場合はpiper/VOICEVOXのみで構成可能、と正直に答える。
