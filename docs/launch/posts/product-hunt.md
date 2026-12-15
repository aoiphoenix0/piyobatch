# Product Hunt 掲載ドラフト

掲載前に: Product Huntは「その日にどれだけ本物の反応が集まるか」で順位が決まる。XやRedditで少し反応が集まってから（公開1〜2週間後）掲載するのが無難。知人への投票依頼の連打は規約違反になり得るのでしない。

## Name

```
PiyoBatch
```

## Tagline（60字以内）

```
Theme in, Shorts out — local AI video, no API keys
```

代替案:
```
Free local AI Shorts generator. No paid APIs, ever.
```

## Description

```
PiyoBatch turns a single theme into a ready-to-upload YouTube Short —
script, narration, animated karaoke subtitles, motion backgrounds,
transitions, sound effects, BGM, thumbnail, title and hashtags — entirely
on your own PC.

No paid APIs. No API keys. No usage limits. Scripts come from a local LLM
via Ollama, Japanese narration from VOICEVOX, English from edge-tts/piper,
and rendering from FFmpeg with GPU acceleration. Every stage has a
built-in fallback, so it works even before you install the optional AI
engines.

Built for batch workflows: generate many themes at once with cache/resume,
share visual templates as JSON/YAML, and use the beginner-friendly GUI if
you don't live in a terminal. Open source under the MIT license.
```

## Topics / Tags

```
Open Source, Artificial Intelligence, Video, YouTube, Developer Tools
```

## 最初のコメント（Maker's comment）

```
Hi Product Hunt! 👋

I'm the maker of PiyoBatch. I built it because most AI Shorts generators
quietly depend on paid cloud APIs — and stop working when your credits run
out. I wanted the opposite: a generator that runs 100% locally with free
tools, so anyone can make videos without an API bill.

How it works:
• Ollama writes the script (template fallback included)
• VOICEVOX narrates in Japanese; edge-tts/piper handle English
• FFmpeg renders motion, transitions, karaoke subtitles, SFX and BGM
  ducking, normalized to -14 LUFS
• Batch mode with cache/resume + shareable templates + beginner GUI

It's an early alpha and I'm looking for first users. I'd especially love
feedback on the setup experience and what genres/templates you'd want next.
The code is MIT-licensed on GitHub: https://github.com/aoiphoenix0/piyobatch

Thanks for checking it out!
```

## ギャラリー画像の構成案（1270×760）

1. ヒーロー: ロゴ＋「Theme in, Shorts out」＋生成動画のスマホモック3枚
2. GUI画面のスクリーンショット
3. パイプライン図（Theme → Script → Narration → Subtitles → Render → Short）
4. テンプレート比較（kids_pop / ranking_gold / calm_culture のフレーム）
5. 一括生成のターミナル画面＋出力フォルダ

動画: デモ動画（30〜60秒）をYouTubeに上げてリンク。
