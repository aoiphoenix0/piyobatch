# PiyoBatch 競合調査

- 調査日: 2026-12-15（JST）
- 対象: ローカル動作のAI動画自動生成OSS（テーマ入力 → YouTube Shorts等を生成、Ollama / VOICEVOX / FFmpeg、無料・ローカル優先、日英対応）
- 注意: スター数は変動するため「目安」。出典で確認できた数値のみ記載し、確認できないものは「未確認／推測」と明記する。品質評価は実機比較ではなく、README・第三者レビューからの推定を含む。

## 結論（要約）

1. **最大競合は MoneyPrinterTurbo**（約14.9万スター）。機能・対応プロバイダ・GUI/API/CLI・バッチ生成まで揃い、正面から「汎用AIショート動画生成」で競うと不利。
2. ShortGPT（約8.2k）と MoneyPrinterV2（約32.7k）は知名度はあるが、前者は2025年2月以降ほぼ停滞、後者はCLI中心・AGPL-3.0・「稼ぐ系」寄りで、初心者向け日本語体験は弱い。
3. AI-Youtube-Shorts-Generator / yt-short-clipper は「長尺動画の切り抜き」であり、テーマから新規生成するPiyoBatchとは入力が違う。競合というより隣接カテゴリ。
4. PiyoBatchの勝ち筋は **「APIキー不要・完全ローカル・無料で、日本語（VOICEVOX）と英語の両方を、初心者GUIで一括生成できる」** ことに絞ること。競合の多くは「ローカルも可能だが、既定は有料API／素材API／オンラインTTS」である。

---

## 1. MoneyPrinterTurbo（harry0703/MoneyPrinterTurbo）

- 概要: テーマ／キーワードから台本生成、素材（Pexels/Pixabay/Coverr等）取得、TTS、字幕、BGM合成まで行いHD短尺動画を生成。Streamlit WebUI、REST API、CLI、バッチ生成、デスクトップアプリ（2026年12月時点のリリース情報あり）。
- スター数目安: **約149,000**（2026-12-14〜15時点の複数集計で149,122〜149,204）。フォーク約24,100。
- ライセンス: MIT（集計サイト記載）。
- 強み:
  - 圧倒的な認知・コミュニティ、活発なリリース（v1.3.12、2026-12-08）。
  - LLMプロバイダが非常に広い（OpenAI、Claude、Gemini、DeepSeek、Qwen等＋ローカルOllama）。
  - 素材ソース、TTS、AI動画サービスまでプラガブル。9:16 / 16:9 / 1:1対応。
  - WebUI/API/CLI/バッチと入口が多い。
- 弱み／PiyoBatchとの差:
  - **既定はオンライン依存**: 台本は選んだLLM、素材はPexels等のAPIキー、Edge TTSはMicrosoftのオンライン音声。完全ローカル化は「Ollama＋自前素材＋自前TTS」を自分で組み立てる必要があると指摘されている。
  - 日本語音声の定番であるVOICEVOX中心の体験ではない（多言語対応はあるが、日本語特化ではない）。※VOICEVOX対応の有無は今回の出典範囲では未確認。
  - 選択肢が多すぎて初心者には設定項目が重い（推測：プロバイダ／キー／素材設定の多さから）。
  - 素材はストック映像中心で、テンプレート／モーションで見せる「解説・ランキング・クイズ」型の作り込みは主戦場ではない（推測）。
- 出典:
  - https://openpick.ing/r/moneyprinterturbo
  - https://gitstars.io/repo/github/harry0703/MoneyPrinterTurbo
  - https://selfhostmap.com/apps/moneyprinterturbo/
  - https://www.reviewramble.com/github-repos/moneyprinterturbo

## 2. MoneyPrinterV2（FujiwaraChoki/MoneyPrinterV2）

- 概要: YouTube Shorts自動化に加え、Twitterボット、アフィリエイト、ローカルビジネスへのコールドアウトリーチまで含む「オンラインで稼ぐ自動化」スイート。Python 3.12、CLI中心、CRONスケジューラ、Seleniumによる自動投稿。
- スター数目安: **約32,700**（2026-12-09前後で32,692〜32,697）。
- ライセンス: **AGPL-3.0**（改変してサービス提供する場合はソース公開義務。MIT系より制約が強い）。
- 強み:
  - 認知度が高く、投稿まで含む全自動化志向。
  - 2026年3月の更新でOllama＋KittenTTSによるローカル実行も可能になったと第三者ガイドが記載（要原典確認）。
- 弱み／PiyoBatchとの差:
  - GUIではなくCLI／対話メニュー中心で初心者向けではない。
  - 自動投稿（ブラウザ自動化）はYouTube/Xの規約・凍結リスクが指摘されている。PiyoBatchが「生成まで」に絞るなら安全性で差別化できる。
  - 日本語・VOICEVOX特化ではない。動画品質はストック／AI画像中心で「カスタム撮影のようにはならない」との指摘あり。
  - 「MoneyPrinter」ブランド自体が量産・収益化イメージで、教育・解説・創作用途のユーザーには訴求しにくい（推測）。
- 出典:
  - https://github.com/FujiwaraChoki/MoneyPrinterV2
  - https://webnexa.nl/moneyprinterv2-github-guide/
  - https://gittrend.io/repo/FujiwaraChoki/MoneyPrinterV2

## 3. ShortGPT（RayVentura/ShortGPT）

- 概要: YouTube Shorts / TikTok自動化の実験的フレームワーク。台本、Pexels素材、音声（Edge TTS / ElevenLabs）、字幕、編集、既存動画の多言語吹き替え。Gradio GUI（localhost:31415）、Docker / Google Colab。
- スター数目安: **約8,200〜8,300**（8,190〜8,262、2026-12-14前後）。
- ライセンス: MIT。
- 強み:
  - カテゴリの先駆けで、GUIがあり、吹き替え（30言語超のEdge TTS）まで含む。
  - MITで商用利用しやすい（ただし外部APIの規約は別途適用）。
- 弱み／PiyoBatchとの差:
  - **メンテナンス停滞**: 最終コミット／リリース v0.3.0 が2025-02-10で、約22か月更新なしと集計されている。
  - **有料／クラウドAPI必須**: LLMはOpenAIまたはGeminiのみでローカルモデル選択肢なし。加えてElevenLabs、Pexelsのキーが必要（README記載）。
  - Docker前提が強く、依存関係のピン留めが古いとの指摘あり。初心者の導入摩擦が大きい。
  - 日本語音声品質・VOICEVOX連携は主軸ではない。
- 出典:
  - https://github.com/RayVentura/ShortGPT
  - https://repoquarry.dev/projects/shortgpt
  - https://github.com/camenduru/shortgpt/blob/HEAD/README.md

## 4. AI-Youtube-Shorts-Generator（SamurAIGPT / Anil-matcha）

- 概要: **切り抜き型**。長尺YouTube動画URLから、LLMによるハイライト検出＋Whisper文字起こし＋自動縦型クロップで9:16ショートを生成。Opus Clip等のOSS代替を標榜。
- スター数目安: **約6,800**（6,787、2026-12-11 push時点の集計）。※リポジトリ所有者表記が SamurAIGPT と Anil-matcha で揺れている点は出典でも指摘あり。
- ライセンス: MIT。
- 強み:
  - 「長尺→ショート」という需要が明確で、バイラルスコア／フック文まで出す。
  - APIモード（MuAPI）とローカルモード（yt-dlp + faster-whisper + FFmpeg/OpenCV）の2モード。
- 弱み／PiyoBatchとの差:
  - テーマから台本・音声・映像を新規生成するツールではない。元動画が必須。
  - 既定のAPIモードはMuAPI依存で従量課金。ローカルモードでもハイライト判定にOpenAI/Geminiキーが必要と記載。
  - CLI／Pythonライブラリ中心で初心者GUIは弱い（推測：出典の機能一覧にGUI記載なし）。
  - 日本語生成・VOICEVOXとは無関係。
- 出典:
  - https://raw.githubusercontent.com/Anil-matcha/AI-Youtube-Shorts-Generator/main/README.md
  - https://git-homed.org/repo/anil-matcha__ai-youtube-shorts-generator
  - https://dudarik.com/en/blog/ai-youtube-shorts-generator/

## 5. yt-short-clipper（jipraks/yt-short-clipper、現Cuplik）

- 概要: **切り抜き型**のWindowsデスクトップアプリ（Tauri + React + Python sidecar）。YouTube長尺からLLMがハイライト提案、顔追跡で9:16リフレーム、単語単位字幕。
- スター数目安: **約1,000〜1,100**（1,049〜1.1k+、2026年10〜11月時点）。
- ライセンス: MIT。ステータスはbeta。
- 強み:
  - デスクトップGUI、顔追跡リフレーム、字幕品質など「切り抜きUX」は作り込まれている。
  - OpenAI互換エンドポイント経由でローカルOllamaも使える。
- 弱み／PiyoBatchとの差:
  - Windows専用（macOS/Linux未対応と明記）、betaで破壊的変更あり。
  - YouTube字幕トラックとcookies.txt依存。字幕のない動画に弱い。
  - 新規生成・日本語TTS・一括テーマ生成とは別カテゴリ。
- 出典:
  - https://github.com/jipraks/yt-short-clipper
  - https://repoquarry.dev/projects/yt-short-clipper
  - https://hysenlabs.com/projects/jipraks-yt-short-clipper

## 6. その他・隣接

### auto-short-form について
- 「auto-short-form」という単一の代表的OSSリポジトリは今回の検索では特定できなかった（同名の有料デスクトップ製品 AutoShortFormVideoGenerator や、AutoShorts等の切り抜き系が混在）。**スター数・ライセンスは未確認として扱い、競合表には入れない。** 必要なら正式なリポジトリURLを指定して再調査すること。
- 出典: https://kanonagent.com/en/p/p49349/autoshortformvideogenerator

### Pixelle-Video（ATH-MaaS/Pixelle-Video）※参考
- テーマ1行から台本・映像・音声・音楽まで生成するWeb型。ComfyUI / RunningHubや各種APIと連携。Apache-2.0と記載。
- 弱みとして「外部LLM/画像/動画/TTSのAPIキーかローカルGPU環境なしでは使えない」との第三者評価あり。スター数は今回未確認。
- 出典: http://pikvori.com/t/ath-maas--pixelle-video?lang=en

---

## 比較表（要約）

| 項目 | MoneyPrinterTurbo | MoneyPrinterV2 | ShortGPT | AI-YT-Shorts-Gen | yt-short-clipper | **PiyoBatch（狙い）** |
|---|---|---|---|---|---|---|
| 入力 | テーマ | テーマ | テーマ／既存動画 | 長尺URL | 長尺URL | **テーマ** |
| スター目安 | 約149k | 約32.7k | 約8.2k | 約6.8k | 約1.0k | 公開前 |
| ライセンス | MIT | AGPL-3.0 | MIT | MIT | MIT | 要決定（MIT推奨） |
| 完全ローカル・無料 | 組み立て次第 | 一部可能（要確認） | 不可（クラウドLLM必須） | 部分的（LLMキー必要） | LLMはローカル可 | **既定で可能** |
| APIキー | 素材等で必要 | 構成次第 | OpenAI/Gemini等必須 | MuAPI or LLMキー | 構成次第 | **不要が既定** |
| 日本語音声 | 多言語の一部 | 特化なし | Edge/ElevenLabs | 対象外 | 対象外 | **VOICEVOX中心** |
| 英語対応 | あり | あり | あり | あり | UI英/尼 | **日英両対応** |
| GUI | WebUI/デスクトップ | CLI | Gradio | CLI中心 | デスクトップ(Win) | **初心者GUI** |
| 一括生成 | あり | スケジューラ | 弱い（推測） | 複数クリップ | 複数クリップ | **テーマ一括** |
| メンテ状況 | 活発 | 継続 | 2025-02以降停滞 | 継続 | beta・継続 | 公開前 |

## PiyoBatchの差別化ポイント（打ち出し方）

README・LP・リリースノートでは、競合名を出して貶めるのではなく、以下の「約束」として明記するのが有効。

1. **ローカル完結・無料が既定** — Ollama + VOICEVOX + FFmpegで、APIキー登録なしに最初の1本が作れる。競合の多くは「無料OSSだが外部API課金が前提」。
2. **日本語VOICEVOX + 英語の両対応** — 日本語はキャラクター音声・読み上げ品質で差が出る領域。英語版も同じテンプレートで出せる「日英同時展開」は、英語圏／中国語圏発の競合が手薄な隙間。
3. **初心者GUI** — Docker・.env・APIキー地獄を避け、テーマ入力→プレビュー→生成までを画面で完結。ShortGPT/MoneyPrinterV2の導入摩擦が反面教師。
4. **テンプレート共有** — 解説／ランキング／クイズ／ニュース等の型をファイルとして共有・再利用できる仕組みは、ストック映像合成型の競合にない「作風の再現性」になる。
5. **一括生成（バッチ）** — テーマ一覧から複数本をまとめて生成。MoneyPrinterTurboにもバッチはあるため、「日本語テンプレート×一括」で組み合わせて訴求する。
6. **キャッシュ／再開** — 台本・音声・素材の中間成果物をキャッシュし、失敗箇所から再開できること。長時間生成のUXとして競合READMEで目立たない点（推測：各出典に明記なし）。
7. **モーション品質** — ストック映像の垂れ流しではなく、文字アニメーション・ズーム・切り替えなど「Shortsらしい動き」をテンプレート側で担保する。品質はサンプル動画で証明するのが必須。
8. **安全な立ち位置** — 自動投稿・規約回避を売りにしない。「生成までをローカルで、投稿は自分で」という線引きは、MoneyPrinterV2型の凍結リスクと対照的に信頼材料になる。

### リスク・正直な注意
- MoneyPrinterTurboがVOICEVOX対応や日本語テンプレートを追加すれば差は縮まる。差別化は機能一覧ではなく「日本語ユーザーの最初の成功体験の速さ」で守る。
- ローカルLLM（Ollama）の台本品質は有料APIに劣る場面がある。「無料・ローカル優先、必要なら有料APIも任意で接続可」という逃げ道を用意すると離脱を防げる（推測・設計提案）。
- VOICEVOXの各音声ライブラリ／キャラクターの利用規約（商用・クレジット表記）は、PiyoBatch本体のライセンスとは別にREADMEで案内する必要がある。
