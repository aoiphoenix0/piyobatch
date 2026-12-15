# Reddit 投稿ドラフト（英語）

## 自己宣伝ルールへの配慮（重要）

- Reddit全体の目安として、自分の投稿のうち自己宣伝は1割程度まで。投稿前に各サブレディットのルール（サイドバー）を必ず読む。
- r/opensource は自作OSSの紹介が比較的許容されるが、「宣伝だけのアカウント」と見なされると削除・BAN対象。事前に他のスレッドへ普通に参加しておく。
- r/youtubers は自己宣伝に厳しい。ツール紹介スレッド／フィードバック依頼の形式にし、リンクは本文末尾に控えめに。ルールで禁止されていれば投稿しない。
- 同じ文面を複数サブに同時投稿しない。サブごとに切り口を変え、日を分ける。
- コメントには全部返信する。批判的な指摘にも感謝して答える。

## r/opensource 向け

**Title:**
```
I made a local-first AI Shorts generator that needs no API keys (Ollama + VOICEVOX + FFmpeg) [MIT]
```

**Body:**
```
Hi r/opensource,

I've been building PiyoBatch, a small open-source tool that turns a single
theme (e.g. "Mt. Fuji") into a ready-to-upload vertical video: script,
narration, animated karaoke subtitles, motion backgrounds, transitions,
synthesized sound effects, BGM ducking, thumbnail, title and hashtags.

The design goal was the opposite of most AI shorts generators: no paid
APIs, no API keys, no usage limits. Everything runs locally with free
tools:

- Script: local LLM via Ollama, with a hand-written template fallback
  for 7 genres (kids education, ranking, trivia, game guides, product
  intros, Japan culture, news) in Japanese and English
- Narration: VOICEVOX for Japanese, edge-tts / piper for English,
  automatic fallback when unavailable
- Rendering: FFmpeg with Ken Burns motion, xfade transitions, ASS karaoke
  subtitles, -14 LUFS loudness normalization, NVENC/VideoToolbox hardware
  encoding with CPU fallback
- Batch generation with per-job cache/resume, shareable JSON/YAML
  templates, and a beginner GUI (tkinter, no extra dependencies)

It's an early alpha (v0.2.0) and I have no users yet — I'm posting to get
honest feedback, especially on the setup experience and the fallback
behavior when Ollama/VOICEVOX aren't installed.

Repo (MIT): https://github.com/aoiphoenix0/piyobatch

Happy to answer questions about the architecture or the trade-offs of
going fully local.
```

## r/youtubers 向け（フィードバック依頼形式）

※投稿前にサブレディットの自己宣伝ルールを必ず確認。禁止なら投稿しない。

**Title:**
```
I built a free local tool that drafts Shorts from a theme — looking for creator feedback on what would actually be useful
```

**Body:**
```
Hi everyone. I'm a developer (not a big creator) and I kept noticing that
most "AI Shorts generator" tools need paid API credits. So I built a free
one that runs entirely on your own PC: you type a theme, and it drafts the
script, narration, subtitles, thumbnail and title/hashtags for a vertical
video.

To be upfront about limitations: it's an early alpha, quality depends on
the free local engines you install (Ollama for scripts, VOICEVOX for
Japanese narration), and it doesn't upload anything for you — you review
and post manually.

What I'd love feedback on from people who actually make Shorts:
1. Would batch-generating drafts (e.g. 10 trivia videos at once) help your
   workflow, or is one-at-a-time with more control better?
2. What do you usually fix by hand after using an AI generator?
3. Are shareable visual templates something you'd use or contribute?

If you want to try it, it's open source (MIT) here:
https://github.com/aoiphoenix0/piyobatch
```

## r/LocalLLaMA / r/selfhosted 向け（任意、切り口変更版）

**Title:**
```
PiyoBatch: generate Shorts fully locally with Ollama + VOICEVOX + FFmpeg (no API keys)
```

**Body:** r/opensource版をベースに、Ollamaモデルの推奨設定・VRAM要件・フォールバック設計の話題を前に出す。
