# PiyoBatch ローンチ手順書

実績ゼロの新規OSSとして、正直に・無理なく最初のユーザーを集めるための手順書。
誇大表現、架空の実績、スター購入、相互スターの依頼はしない。

## 0. 前提

- 対象バージョン: v0.2.0（Alpha）。「完成品」ではなく「育てていくOSS」として出す。
- 売りは3つだけに絞る: **APIキー不要・完全ローカル・無料** / **日本語（VOICEVOX）と英語の両対応** / **初心者GUIと一括生成**。
- 弱みも正直に書く: Ollama/VOICEVOXなしだと台本はテンプレート、音声はフォールバック。品質は環境依存。

## 1. 公開前チェックリスト

### リポジトリ
- [ ] `pyproject.toml` の `OWNER` プレースホルダを実際のGitHubアカウント名に置換
- [ ] README.md / README_ja.md のリンク切れチェック（`docs/configuration.md` 等、存在しないリンクがないか）
- [ ] バッジのURLが正しいか（CIバッジはワークフロー名と一致させる）
- [ ] サンプル動画・サムネイルがリポジトリに含まれ、READMEから辿れる
- [ ] LICENSE（MIT＋オリジナル画像は対象外）の記載確認
- [ ] 秘密情報・APIキー・個人情報・キャッシュが含まれていないか `git log -p` と `.gitignore` を確認
- [ ] Issueテンプレート（bug / feature / template_share）とPRテンプレートが有効
- [ ] GitHub Actions CIが緑（Ubuntu/Windows × Python 3.10/3.12）
- [ ] リポジトリ説明文・Topics・About・ソーシャルプレビュー画像を設定（→ [github-repo-settings.md](github-repo-settings.md)）
- [ ] Discussionsを有効化するか決める（→ [feedback.md](feedback.md)）
- [ ] v0.2.0 タグとGitHub Releaseを作成（CHANGELOGの内容を転記、ZIP添付は任意）

### 動作確認（クリーン環境で）
- [ ] Windows: `setup.bat` → `piyobatch doctor` → サンプル生成1本
- [ ] macOS: `./setup.sh` → `piyobatch doctor` → サンプル生成1本
- [ ] Ollamaあり／なし、VOICEVOXあり／なしの4パターンで落ちないこと
- [ ] READMEのクイックスタートをそのままコピペして動くこと

### 投稿準備
- [ ] 投稿文ドラフトのプレースホルダ（リポジトリURL等）を置換（→ [posts/](posts/)）
- [ ] デモ動画（30〜60秒、VOICEVOX実音声入り）を1本用意し、X/YouTubeに上げられる状態にする
- [ ] スクリーンショット（GUI画面、生成動画のフレーム、サムネイル）を用意

## 2. 公開直後（Day 0〜1）にやること

順番が大事。一度に全部投げず、反応を見ながら広げる。

1. **GitHub公開** → Release作成 → 自分でIssueを2〜3件立てる（既知の制限・次バージョンの予定）。「メンテナンスされている」状態を最初から見せる。
2. **X（日本語）** に投稿（[posts/x.md](posts/x.md)）。デモ動画を添付。固定ポストにする。
3. **Qiita/Zenn** に技術記事（[posts/qiita-zenn.md](posts/qiita-zenn.md)）。X投稿からリンク。
4. 反応・質問に24時間以内に返信。バグ報告はすぐIssue化して感謝を伝える。

## 3. 最初の2週間の動き

| 時期 | やること |
|---|---|
| Day 2〜3 | X（英語）投稿、Reddit r/opensource へ投稿（[posts/reddit.md](posts/reddit.md)）。自己宣伝ルール（投稿比率・事前の参加）を確認してから |
| Day 4〜7 | フィードバック反映の小さい修正を1回リリース（v0.2.1）。「言ったら直った」体験が最初のファンを作る |
| Week 2 | Product Hunt 掲載（[posts/product-hunt.md](posts/product-hunt.md)）。火〜木曜の掲載が無難。Show HN は反応が安定してから（[posts/hacker-news.md](posts/hacker-news.md)） |
| Week 2 | note に開発ストーリー（[posts/note.md](posts/note.md)）。技術記事とは読者層を分ける |
| 随時 | テンプレート投稿の呼びかけ（[feedback.md](feedback.md)）。もらったテンプレートは `templates/` に取り込んでクレジット表記 |

やらないこと:
- 同じ文面を複数コミュニティに一斉コピペ（スパム判定・嫌悪の元）
- 「バズる」前提の誇大なタイトル（「完全自動で月100万」等）
- 反応がないからと毎日再投稿

## 4. 計測する指標

週1回、スプレッドシート等に記録する。数字の大小より「増え方」と「質」を見る。

| 指標 | 見る場所 | 意味 |
|---|---|---|
| スター / フォーク | リポジトリ | 関心の量 |
| クローン数・ユニーク訪問者 | Insights → Traffic | 実際に試そうとした人の量 |
| Issue数（自分以外） | Issues | 使われている証拠。バグ報告は宝 |
| PR数（自分以外） | Pull requests | コントリビュータの芽 |
| テンプレート投稿数 | template_share Issue | コミュニティ参加の深さ |
| リリースダウンロード数 | Releases | 配布物がある場合 |
| 投稿ごとの反応 | X / Reddit / PH / HN | どの訴求が刺さったか |

目安（目標ではなく観察用）: 公開2週間で「自分以外のIssueが1件でも来たら成功」。スター数だけで一喜一憂しない。

## 5. Codex for Open Source 応募への接続

- 応募は「公開→複数リリース→利用実績」の後（[../codex-for-oss.md](../codex-for-oss.md) 参照）。
- ローンチで集めた数字（スター、Issue、利用事例）と、リリース履歴・CHANGELOGがそのまま応募材料になる。
- 応募文では「完全ローカル・無料・日英対応」という独自性と、Codexの活用計画（PRレビュー、Issueトリアージ、ドキュメント整備）を具体的に書く。

## ファイル一覧

- [github-repo-settings.md](github-repo-settings.md) — 説明文・Topics・About・ソーシャルプレビュー
- [posts/x.md](posts/x.md) — X/Twitter（日英＋スレッド）
- [posts/reddit.md](posts/reddit.md) — Reddit（英語）
- [posts/product-hunt.md](posts/product-hunt.md) — Product Hunt
- [posts/hacker-news.md](posts/hacker-news.md) — Show HN
- [posts/qiita-zenn.md](posts/qiita-zenn.md) — Qiita/Zenn記事
- [posts/note.md](posts/note.md) — note開発ストーリー
- [faq.md](faq.md) — 想定質問と回答
- [feedback.md](feedback.md) — フィードバック収集の仕組み
