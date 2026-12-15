# フィードバック収集の仕組み

最初のユーザーの声を、確実に受け取って次バージョンに反映するための設計。

## チャネル設計

| チャネル | 用途 | 運用 |
|---|---|---|
| GitHub Issues | バグ報告、機能要望、テンプレート投稿 | テンプレート3種（bug_report / feature_request / template_share）設定済み |
| GitHub Discussions | 質問、使い方相談、作った動画の共有、雑談 | 有効化推奨。カテゴリ: Announcements / Q&A / Ideas / Show and tell |
| X | 気軽な感想、デモ動画への反応 | 固定ポストへのリプライを拾う。引用ポストは積極的に反応 |
| 投稿先コメント | Reddit / PH / HN / Qiita / Zenn / note | 全部に返信する。良い指摘はIssue化してリンクを返す |

## Issueテンプレート活用

既存テンプレート:
- `bug_report.yml` — 環境（OS、Python、FFmpeg、Ollama/VOICEVOX有無）と再現手順を聞く
- `feature_request.yml` — 用途と困りごとを聞く
- `template_share.yml` — テンプレート投稿用

運用ルール:
- 24〜48時間以内に一次返信（直せなくても「見た、ありがとう、次で直す」を返す）
- ラベル付け: `bug` / `enhancement` / `good first issue` / `template` / `question`
- 直したらリリースノートに報告者の名前を記載して感謝する
- 自分で既知の制限をIssue化しておき、「未対応だが把握している」状態を見せる

## Discussions案

有効化した場合の初期投稿（ピン留め）:

```
Welcome to PiyoBatch discussions! 🐣

- Questions about setup or usage → Q&A
- Feature ideas → Ideas
- Videos you made with PiyoBatch → Show and tell (we'd love to see them!)
- Bugs → please use Issues instead

Japanese and English are both welcome.
日本語・英語どちらでも大丈夫です。
```

Show and tell に作例が集まると、そのまま社会的証明になる。最初の数件は自分で作例を投稿して空気を温める（自作であることは明記する）。

## テンプレート投稿の呼びかけ文

### X / Discussions / README用（日本語）

```
PiyoBatchのテンプレートを募集しています🐣
色・モーション・字幕スタイルはJSON/YAMLファイル1つで共有できます。
templates/ のサンプルを真似して作ったら、Issue（template_share）から投稿してください。
取り込んだテンプレートには作者クレジットを記載します。
```

### 英語版

```
Share your PiyoBatch template! 🐣
Colors, motion and subtitle styles live in a single JSON/YAML file.
Copy a sample from templates/, make it yours, and submit it via the
template_share issue template. Accepted templates get author credit
in the repo.
```

## フィードバックを次バージョンにつなげる流れ

1. 声を集める（上記チャネル）
2. Issue化してラベル付け、ROADMAPに反映
3. 小さく直して頻繁にリリース（v0.2.1, v0.2.2...）。CHANGELOGに「誰の声で直したか」を書く
4. リリースしたら報告者に通知し、Xでも告知（「○○さんの報告で直りました」）

この循環自体が、Codex for Open Source応募時の「活発なメンテナンス」の証拠になる。
