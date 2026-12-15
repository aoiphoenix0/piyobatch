# PiyoBatch

[![CI](https://github.com/aoiphoenix0/piyobatch/actions/workflows/ci.yml/badge.svg)](https://github.com/aoiphoenix0/piyobatch/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

**テーマを入れるだけでShorts完成 — 完全ローカル動作のAI動画自動生成ツール**

▶️ [サンプル動画を見る](samples/sample_trivia_fujisan_9x16.mp4) ·
🖼️ [サムネイル例](samples/sample_thumbnail.png) ·
🚀 [クイックスタート](#クイックスタート)

PiyoBatchは、テーマ（例：「富士山」）を入力するだけで、台本・ナレーション・
アニメーション字幕・モーション背景・トランジション・BGM・サムネイル・
タイトル・概要欄・ハッシュタグまで含めた、投稿可能な縦動画を自動生成します。

有料API不要、APIキー不要、使用量制限なし。すべて無料ツールでローカル動作し、
各工程にフォールバックがあるため、AIエンジン未導入でもまず動きます。

[English README](README.md)

## なぜPiyoBatch？

多くの「AI Shorts生成ツール」は有料クラウドAPI（OpenAI、ElevenLabs、
素材サブスクリプション）に依存し、クレジットが切れると止まります。
PiyoBatchは逆の設計です。

| | PiyoBatch | 一般的なクラウド型 |
|---|---|---|
| 費用 | 無料 | APIクレジット／課金 |
| APIキー | 不要 | 必須 |
| プライバシー | 完全ローカル | テーマ・台本をクラウド送信 |
| 日本語ナレーション | VOICEVOX（無料・ローカル） | 有料 or 非対応が多い |
| 英語ナレーション | edge-tts / piper（無料） | 有料TTS |
| 一括生成 | 標準搭載（キャッシュ／再開付き） | 少ない |
| テンプレート | JSON/YAMLで共有可能 | ハードコード |
| 初心者向けGUI | あり（追加依存なし） | CLIのみが多い |

競合との詳細比較は [docs/competitor-analysis.md](docs/competitor-analysis.md) を参照。

## 機能

- **台本生成** — [Ollama](https://ollama.com) のローカルLLM＋7ジャンル
  （子供向け知育／ランキング／雑学／ゲーム解説／商品紹介／日本文化紹介／
  ニュース解説）日英対応のテンプレートフォールバック
- **音声合成** — 日本語は [VOICEVOX](https://voicevox.hiroshiba.jp)、
  英語は edge-tts / piper、未導入時は自動フォールバック
- **アニメーション字幕** — 音声長に同期したASS字幕を焼き込み＋SRT出力。
  カラオケ字幕（`\k`タグ）で日本語は文字単位・英語は単語単位に
  ハイライト（`--no-karaoke` でオフ）
- **音声仕上げ** — シーン切替時の効果音（whoosh/popをFFmpegで合成する
  ので外部素材不要。`assets/se/` に自前素材を置けばそちらを優先）、
  ナレーション区間でBGMを下げるダッキング、-14 LUFSへの
  ラウドネス正規化。`--no-sfx` / `--no-ducking` / `--no-loudnorm` で
  個別にオフ、`--sfx-volume` / `--sfx-dir` で調整可能
- **静止画スライドショーにしない** — 全シーンにズーム／パン等のモーション、
  xfadeトランジション、生成背景または自前素材（画像・動画）の配置
- **画面比** — 9:16（Shorts/Reels/TikTok）、16:9、1:1
- **一括生成** — 複数テーマをまとめて生成。ジョブ単位のキャッシュ／再開で
  完了済みステップをスキップ
- **GPU高速処理** — ハードウェアエンコーダー自動検出: Windows/Linuxは
  NVENC（NVIDIA/RTX系）、macOSはVideoToolbox、libx264フォールバック
- **サムネイル＋メタデータ** — Pillowでサムネイル、タイトル・概要欄・
  ハッシュタグを自動生成
- **テンプレート** — `templates/` のJSON/YAMLで見た目を共有可能
- **プレビューと修正** — 台本を書き出して編集してから生成可能
- **初心者向けGUI** — `piyobatch gui`（tkinter、標準ライブラリのみ）

## クイックスタート

必要なもの: Python 3.10+ と [FFmpeg](https://ffmpeg.org/download.html)。
OllamaとVOICEVOXは任意の品質アップグレードです。

### Windows

```bat
setup.bat
.venv\Scripts\activate
piyobatch generate --theme "富士山" --genre trivia
```

PowerShellの場合は `.\install.ps1`

### macOS / Linux

```bash
./setup.sh
source .venv/bin/activate
piyobatch generate --theme "Mt. Fuji" --genre japan_culture --lang en
```

`setup.sh` は `.venv` を作成してPiyoBatchをインストールします。FFmpegが
無い場合は導入方法を表示します（macOSなら
[Homebrew](https://brew.sh) で `brew install ffmpeg`）。Macでのレンダリングは
VideoToolboxハードウェアエンコーダーを自動で使います。

環境チェック:

```bash
piyobatch doctor
```

## 使い方

```bash
# 1本生成
piyobatch generate --theme "宇宙の雑学" --genre trivia --aspect 9:16

# テンプレート＋BGM指定
piyobatch generate --theme "京都の秋" --genre japan_culture \
  --template calm_culture --bgm assets/bgm.mp3

# 台本を先に確認・修正
piyobatch script --theme "猫" --genre kids_education --save script.json
# ... script.json を編集 ...
piyobatch generate --theme "猫" --script-file script.json

# 一括生成（1行1テーマ）
piyobatch batch themes.txt --genre ranking

# GUI
piyobatch gui
```

出力は `output/<テーマ>/` に `video.mp4`、`thumbnail.png`、
`subtitles.srt`、`metadata.json` が生成されます。

### 任意の品質アップグレード（すべて無料・ローカル）

1. **Ollama** — <https://ollama.com> から導入し `ollama pull llama3.1`。
   自動検出してオリジナル台本を生成します。
2. **VOICEVOX** — <https://voicevox.hiroshiba.jp> から導入しエンジンを起動。
   日本語ナレーションが本物の音声になります。公開時は
   [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と各キャラクターの
   規約を確認してください。
3. **edge-tts** — `pip install edge-tts` で英語の自然な音声が使えます。

## 設定

`config.example.json` をコピーして `--config config.json` で指定するか、
環境変数（`PIYOBATCH_OLLAMA_MODEL` 等）で上書きできます。
全項目は `src/piyobatch/config.py` を参照。

## テンプレート

色・モーション・トランジション・字幕スタイル・BGM音量をJSON/YAMLで定義。
標準: `default`、`kids_pop`、`ranking_gold`、`calm_culture`、`game_neon`。
`templates/` に自作ファイルを追加して共有できます。

## 開発

```bash
pip install -e ".[dev]"
python -m pytest
```

モジュール構成（`script_gen`、`tts`、`subtitles`、`sfx`、`video`、`thumbnail`、
`metadata`、`pipeline`、`cli`、`gui`）で、各工程を独立に改善・差し替え可能です。
[CONTRIBUTING.md](CONTRIBUTING.md) を参照。

## ロードマップ

[ROADMAP.md](ROADMAP.md) を参照。Remotionシーンテンプレート、ローカル画像生成
連携、素材コネクタ、forced alignmentによるカラオケ字幕の高精度化、
テンプレートギャラリー等。

## ライセンス

ソースコード: [MIT](LICENSE)

**MITライセンスの対象外:** サンプル・ドキュメントに掲載するオリジナルの
ひよこ・背景・帽子の画像（`assets/`）。これらは紹介目的のみで、再配布・
商用利用はできません。第三者の素材・音声・フォントは各利用規約に従います。
詳細は [LICENSE](LICENSE) を参照。

## 免責

PiyoBatchは動画の自動投稿を行わず、各プラットフォームの規約回避を支援しません。
生成・公開するコンテンツ（素材・音楽・音声の権利含む）の責任は利用者にあります。
