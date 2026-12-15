# X / Twitter 投稿ドラフト

`OWNER` は実際のアカウント名に置換。デモ動画（30〜60秒）を添付する前提。

## 日本語（単発ポスト）

```
テーマを入れるだけでYouTube Shortsが完成する、完全ローカル動作のAI動画生成ツール「PiyoBatch」を公開しました🐣

・有料API不要、APIキー不要
・Ollamaで台本、VOICEVOXで日本語ナレーション
・字幕・効果音・BGM・サムネイルまで自動
・一括生成＆初心者向けGUI付き

MITライセンスです。
https://github.com/aoiphoenix0/piyobatch
```

## 英語（単発ポスト）

```
I built PiyoBatch: theme in, Shorts out — a local-first AI video generator that runs entirely on your PC. 🐣

No paid APIs. No API keys. Ollama scripts, VOICEVOX Japanese narration, FFmpeg rendering. Batch mode + beginner GUI.

MIT: https://github.com/aoiphoenix0/piyobatch
```

## スレッド案（日本語、5ポスト）

1/5（上の単発ポストと同じ＋デモ動画）

```
2/5 作った理由: 「AI Shorts生成ツール」の多くは有料API前提で、クレジットが切れると止まります。台本も音声も素材も、全部ローカルの無料ツールで完結させたかった。
```

```
3/5 仕組み: Ollama（台本）→ VOICEVOX（日本語音声）/ edge-tts・piper（英語）→ FFmpeg（モーション・トランジション・カラオケ字幕・効果音・BGMダッキング・-14 LUFS正規化）。AIエンジンがなくてもフォールバックでまず動きます。
```

```
4/5 できること: 9:16/16:9/1:1、複数テーマの一括生成（キャッシュで再開可能）、JSON/YAMLテンプレート共有、サムネイルとタイトル・概要欄・ハッシュタグ生成。Windows/macOS/Linux対応、GPUエンコード自動検出。
```

```
5/5 まだAlphaで、実績もこれからです。使ってみた感想、バグ報告、テンプレート投稿、全部歓迎します。IssueやPRもお待ちしています🙏
https://github.com/aoiphoenix0/piyobatch
```

## スレッド案（英語、4ポスト）

1/4（上の英語単発ポスト＋デモ動画）

```
2/4 Why: most AI shorts generators depend on paid cloud APIs and stop when credits run out. PiyoBatch runs script, narration, subtitles, SFX, BGM and rendering locally with free tools — and every stage has a fallback, so it works before you install any AI engine.
```

```
3/4 Pipeline: Ollama (script) → VOICEVOX (Japanese) / edge-tts or piper (English) → FFmpeg (motion, xfade transitions, karaoke subtitles, synthesized SFX, BGM ducking, -14 LUFS loudnorm). 9:16 / 16:9 / 1:1, batch generation with cache/resume, shareable JSON/YAML templates.
```

```
4/4 It's an early alpha and I'm looking for first users. Feedback, bug reports and template contributions are very welcome:
https://github.com/aoiphoenix0/piyobatch
```

## ハッシュタグ（任意、付けすぎない）

日本語: `#OSS` `#個人開発` `#VOICEVOX` `#Ollama`
英語: `#opensource` `#buildinpublic` `#ollama` `#ffmpeg`
