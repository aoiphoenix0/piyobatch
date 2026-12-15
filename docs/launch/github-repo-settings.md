# GitHubリポジトリ設定案

公開時にそのままコピペできる設定値。`OWNER` は実際のアカウント名に置換すること。

## リポジトリ名

`piyobatch`（小文字）。既存プロジェクト名と一致させる。

## 説明文（Description、350字以内）

### 英語（推奨：海外ユーザー向けに英語を主にする）

```
Local-first AI video generator: theme in, YouTube Shorts out. No paid APIs, no API keys — Ollama scripts, VOICEVOX Japanese narration, FFmpeg rendering, batch generation, beginner GUI.
```

### 日本語版（日本語圏を主にする場合）

```
テーマを入れるだけでShorts完成。完全ローカル動作のAI動画自動生成ツール。有料API・APIキー不要、Ollama台本生成、VOICEVOX日本語音声、FFmpegレンダリング、一括生成、初心者向けGUI付き。
```

## About欄

- **Website**: 空欄でよい（将来ドキュメントサイトを作ったら設定）
- **Topics**（下記から最大20件、推奨は10件前後）

## Topics候補

優先度順:

```
ai-video-generator
youtube-shorts
video-generation
local-ai
ollama
voicevox
ffmpeg
text-to-speech
shorts
python
open-source
batch-processing
subtitles
tts
ai-tools
content-creation
japanese
vertical-video
no-api-key
self-hosted
```

推奨セット（12件）:
`ai-video-generator`, `youtube-shorts`, `local-ai`, `ollama`, `voicevox`,
`ffmpeg`, `text-to-speech`, `python`, `batch-processing`, `subtitles`,
`content-creation`, `self-hosted`

## ピン留め用一文（プロフィール／ピン留めリポジトリの説明）

英語:
> PiyoBatch — theme in, Shorts out. A free, local-first AI video generator (Ollama + VOICEVOX + FFmpeg). No API keys, ever.

日本語:
> PiyoBatch — テーマを入れるだけでShorts完成。完全ローカル・無料のAI動画生成ツール（Ollama + VOICEVOX + FFmpeg）。

## ソーシャルプレビュー画像の仕様案

GitHub推奨サイズ: **1280 × 640 px**（PNG/JPG、1MB以下目安）。

レイアウト案:
- 背景: テンプレート `kids_pop` 系の明るいグラデーション、またはダーク背景に黄色アクセント（ひよこ色）
- 左側: ひよこマスコット（オリジナル画像。※リポジトリ同梱のサンプル画像はMIT対象外なので、プレビュー画像自体の再配布可否は自分で決める。公式の顔として使う分には問題ない）
- 中央〜右: 大きく「PiyoBatch」、下に「Theme in, Shorts out.」
- 下部に小さく: `No paid APIs · No API keys · 100% local` と対応比 `9:16 / 16:9 / 1:1`
- 右端に生成動画のスマホモック（9:16フレームにサンプル動画のスクリーンショット）

作り方: Pillowスクリプトで生成するか、Canva/Figmaで作成。文字は端から40px以上離す（SNSで切り取られるため）。

## その他の設定

- **Issues**: 有効（テンプレート設定済み）
- **Discussions**: 有効化を推奨（→ [feedback.md](feedback.md)）。カテゴリは Announcements / Q&A / Ideas / Show and tell
- **Wiki**: 無効でよい（ドキュメントはリポジトリ内 `docs/` に集約）
- **Projects**: 最初は無効。Issueが増えたら検討
- **Sponsorships**: 任意。最初は無効でもよい
- **ブランチ保護**: `main` にPR必須＋CI必須（自分1人でも、将来のコントリビュータ向けに）
- **Release**: v0.2.0 タグを作成し、CHANGELOGの該当節をリリースノートに転記
