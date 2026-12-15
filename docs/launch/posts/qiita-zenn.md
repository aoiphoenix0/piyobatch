# Qiita / Zenn 記事ドラフト

## 構成

1. はじめに（何を作ったか、デモ動画GIF）
2. なぜ作ったか（有料API依存への不満）
3. アーキテクチャ（パイプライン図、モジュール構成）
4. 技術的な工夫
   - フォールバック設計（AIエンジンなしでも動く）
   - FFmpegフィルタグラフ（xfade、カラオケ字幕、sidechainダッキング、loudnorm）
   - 効果音をFFmpegで合成する（素材不要・ライセンス問題なし）
   - ハードウェアエンコーダー自動検出（NVENC / VideoToolbox / libx264）
   - キャッシュ／再開
5. 使い方（クイックスタート）
6. 競合との違い
7. 今後（ROADMAP）とフィードバック募集

タグ案: `Python` `FFmpeg` `Ollama` `VOICEVOX` `個人開発` `OSS`

---

## 本文ドラフト

### タイトル案

```
APIキー不要・完全ローカルでYouTube Shortsを自動生成するOSS「PiyoBatch」を作った
```

### 本文

テーマを入力するだけで、台本・ナレーション・字幕・BGM・サムネイルまで含めた
縦動画を自動生成するツール「PiyoBatch」を作って公開しました。

（デモ動画GIFをここに）

https://github.com/aoiphoenix0/piyobatch

#### なぜ作ったか

「AIでShortsを自動生成」系のツールを調べると、多くがOpenAIやElevenLabs等の
有料API前提で、クレジットが切れると止まります。台本生成も音声合成も、
今はローカルで無料で動く選択肢（Ollama、VOICEVOX）があるのに、です。

そこで「有料APIに一切依存しない」ことを設計の最優先にして作りました。

#### アーキテクチャ

```
テーマ → 台本生成(Ollama/テンプレート) → 音声合成(VOICEVOX/edge-tts/piper)
      → 字幕生成(ASS/SRT) → 動画レンダリング(FFmpeg) → サムネイル・メタデータ
```

各工程は独立したモジュールで、dataclassを共通契約にしています。
工程ごとに差し替え・改善できるようにするためです。

#### 工夫した点

**1. フォールバック設計**
Ollamaがなければ7ジャンル×日英のテンプレート台本、VOICEVOXがなければ
フォールバック音声、という具合に、AIエンジン未導入でもまず動きます。
「インストールしたのに動かない」がOSSの最初の離脱ポイントなので、
ここはかなり意識しました。

**2. FFmpegだけで音声仕上げまで**
シーン切替の効果音は、外部素材を使わずFFmpegのlavfiで合成しています
（ピンクノイズ＋バンドパス＋フェードでwhoosh、短いサイン波でpop）。
素材のライセンスを気にしなくて済むのが大きいです。
BGMはsidechaincompressでナレーション区間だけ自動で下げ、
最終出力はloudnormでYouTube目標の-14 LUFSに正規化しています。

**3. カラオケ字幕**
ASS字幕の `\k` タグで、日本語は文字単位・英語は単語単位にハイライトが
流れます。タイミングは実音声長から均等割りで、将来WhisperX等の
forced alignmentに差し替えられる設計にしています。

**4. ハードウェアエンコーダー自動検出**
NVENC（Windows/Linux）→ VideoToolbox（macOS）→ libx264の順に、
実際に短い映像をエンコードするprobeで使用可否を確認してから採用します。
「一覧にはあるけど実際は使えない」ケースで落ちないためです。

**5. 一括生成とキャッシュ**
複数テーマをまとめて生成でき、ジョブ単位でキャッシュするので、
失敗しても完了済みステップをスキップして再開できます。

#### 使い方

必要なのはPython 3.10+とFFmpegだけです。

```bat
setup.bat
.venv\Scripts\activate
piyobatch generate --theme "富士山" --genre trivia
```

macOS/Linuxは `./setup.sh` から。OllamaとVOICEVOXを入れると、
台本と日本語ナレーションの品質が上がります。

#### 競合との違い

MoneyPrinterTurboやShortGPT等の既存OSSと比べて、
「APIキー不要・ローカル完結が既定」「VOICEVOXによる日本語対応」
「初心者向けGUI」「テンプレート共有」「一括生成と再開」が特徴です。
詳細な比較はリポジトリの `docs/competitor-analysis.md` にまとめました。

#### 今後とお願い

まだAlphaで、利用実績もこれからです。Remotion連携、ローカル画像生成、
テンプレートギャラリー等をROADMAPに置いています。

使ってみた感想、バグ報告、テンプレートの投稿、全部歓迎します。
特に「セットアップで詰まった場所」を教えてもらえると助かります。

https://github.com/aoiphoenix0/piyobatch
