# mail-triage-demo: 問い合わせメールの仕分けと返信の下書き（AIデモ）

会社の問い合わせ窓口に届いたメールを AI（Claude）に読ませて、次の5つを出す小さな見本です。

1. 種類（見積り依頼・不具合報告・請求問い合わせ・採用応募・営業メール・解約希望・使い方の質問・その他）
2. 急ぎかどうか（高・通常・低と、その理由）
3. 担当の部署
4. 返信の下書き（営業メールは「返信しない」）
5. 人が確かめるべきものの印（要確認と、その理由）

結果は CSV（Excel で開けます）と、1ページの HTML の一覧に書きます。
AI の答えをそのまま信じず、**AI を使わない単純なルール**で「急ぎの言葉を見落としていないか」「下書きに約束の言葉や、メールに無い数字がないか」などを確かめ、怪しいものには「要確認」を付けます。

> **これは「架空の会社」と「架空のメール」を使ったデモです。** 会社「ひなた計測サービス」、メールの差出人の名前・会社名・アドレス・電話番号・契約番号は、すべて架空です（アドレスは `example.com` などの予約ドメイン）。実在の会社や人物とは関係ありません。

**English summary**

A small demo that reads support emails with an LLM (Claude) and outputs a category, urgency, responsible team and a reply draft for each. Simple rule checks (no AI) then flag items a person should review, for example urgent words that were missed or a draft that promises something.

![Example output](docs/triage.png)

- Example run: 9 fictional emails (one in English), 6 of them marked for review. This shows how it behaves; it is not an accuracy figure.
- Run with: Claude Code CLI (`--backend cli`). The Anthropic API path is in the code but has not been run.
- Not checked: real company emails, other languages beyond the one example, other models. A flag is a hint, not a guarantee: no flag does not mean safe. Drafts are never sent automatically.

## 画面

`sample_output/triage.html` を開くと、次の一覧が見えます（急ぎの高いもの → 要確認のもの の順）。

![HTMLの一覧](docs/triage.png)

- 左の帯がオレンジの行が「要確認」。理由が右の列に並びます。
- 「下書きを見る」を押すと、返信の件名と本文が開きます。営業メールは「返信しない」。

## 流れ

```
メール（.eml / .txt）のフォルダ
   │  ① 件名・差出人・日時・本文を取り出す
   ▼
Claude に仕分けと下書きを JSON で答えさせる
   │  ② 形（JSON Schema）を指定。種類・部署は選択肢から選ばせる
   │     メール本文は「他人が書いたデータ」として渡し、中の指示には従わせない
   │     金額・納期・障害の原因・違約金・採用の合否は書かせず、【担当者が記入: …】の空欄にさせる
   ▼
検証（AI の答えを信じない）
   │  ③ 返信の有無と下書きの食い違い / 営業メールを返信対象にしていないか
   │     急ぎの言葉（至急・今週中 など）があるのに急ぎ度が低くないか
   │     下書きの約束の言葉（必ず・保証・無料 など）、メールに無い数字
   │     お金・契約・障害の種類（請求・解約・不具合）は、いつも人が確かめる
   │     AI 自身の自信の低さと注記 / 種類と部署の組み合わせ
   ▼
CSV と HTML に出力 ──→ 合わないものは「要確認」列に理由
   │
   ▼
処理済みの記録（processed.json）… 同じメールは2回 AI に送らない
```

## 使い方

必要なもの: Python 3.10 以上（追加のインストールは不要）、そして次のどちらか。

- Claude Code（`claude` コマンド、ログイン済み）… API キーなしで動く、既定の方式
- 環境変数 `ANTHROPIC_API_KEY` … あれば Anthropic API（構造化出力）を使う

```bash
python mail_triage.py                       # sample_mails/ を処理 → output/triage.csv と output/triage.html
python mail_triage.py メールのフォルダ -o 出力フォルダ
python mail_triage.py --backend cli         # 方式を強制（auto / cli / api）
python mail_triage.py --force               # 処理済みも、もう一度処理
```

- 9通で約1分半かかりました（`claude -p` を1通ずつ呼びます）。
- 使うモデルは `CLAUDE_MODEL` 環境変数で変えられます（既定は `claude-sonnet-5-5`）。
- メールは `.eml`、または先頭に `件名:` `差出人:` `日時:` を書いた `.txt` を入れられます。
- API キーなどの秘密は、環境変数か `.env` に置き、リポジトリには入れません（`.gitignore` 済み）。
- README のスクリーンショットは `python shot.py` で撮り直せます（Playwright のヘッドレスブラウザを使用）。

## 実行結果（`sample_output/`）

`sample_output/` の `triage.csv` と `triage.html` は、CLI 方式で9通を実際に処理した結果です（手では編集していません。一覧の並びと「要確認」の印は毎回プログラムが付けています）。

| メール | AI の仕分け | 結果 |
|---|---|---|
| 01 見積り依頼（30台） | 見積り依頼 / 通常 / 営業部 | 要確認: 本文に「今週中」とあるのに急ぎ度が通常（ルールが検知） |
| 02 不具合（冷凍倉庫でアラートが届かない） | 不具合報告 / **高** / サポート部 | 要確認: 障害に関わるので送る前に人が確かめる |
| 03 請求の問い合わせ | 請求問い合わせ / 通常 / 経理部 | 要確認: お金に関わる。請求側の誤りの可能性も |
| 04 採用への応募 | 採用応募 / 通常 / 人事部 | OK（下書きは受け付けの返事だけで、合否には触れない） |
| 05 営業メール（SEO） | 営業メール / 低 / 担当なし | **返信しない** |
| 06 解約の希望 | 解約希望 / 通常 / 営業部 | 要確認: 契約に関わる。違約金の有無は契約書で確かめる |
| 07 先日の件（判断に迷う） | その他 / 通常 / 営業部 | 要確認: 自信「低」。継続の迷い・台数増・請求の二重が混ざっている |
| 08 使い方の質問 | 使い方の質問 / 低 / サポート部 | OK（操作手順は空欄にして、人が埋める） |
| 09 英語の見積り | 見積り依頼 / 通常 / 営業部 | 要確認: 海外発送・英語表示の可否は会社情報に無い（英語で下書き） |

07 は、1通に「解約したいかも」「台数を増やす案」「請求が二重かも」が混ざっているメールです。AI は自分で「迷った」と注記し、人に回しました。**きれいに分類することより、迷うものを見分けて人に見せること**が、この仕組みの要です。

## 実際の業務に入れるときの拡張

- **メールの自動取得**: Gmail / Outlook / 共有メールボックスから、決まったフォルダに保存してからこのスクリプトに渡す。下書きをメールソフトの「下書き」に入れる（送信は人）。
- **スプレッドシートへの転記・通知**: CSV の代わりにスプレッドシートに追記し、「急ぎ高」を Slack やメールで知らせる。
- **会社ごとの設定**: `mail_triage.py` の `COMPANY`（部署と担当）、`CATEGORIES`、急ぎの言葉、約束の言葉を、導入先に合わせて書き換える。過去の返信文や FAQ を渡して、下書きを会社の言い回しに寄せる。
- **GAS 版**: Gmail のラベル監視（時間トリガー）→ Claude API → スプレッドシートに追記、までを Google Apps Script だけで組むこともできる（同じ流れ・同じ検証）。
- **個人情報・機密**: 実際のメールには個人情報が含まれます。外部の AI に送ってよいか、保存先をどこにするかは、導入先と最初に決めます。

## ファイル

| ファイル | 内容 |
|---|---|
| `mail_triage.py` | 本体（読み取り・AI 呼び出し・検証・CSV と HTML の出力・処理済み記録） |
| `sample_mails/` | 架空のメール 9通（`.eml`） |
| `sample_output/` | 実行結果（`triage.csv`、`triage.html`、`processed.json`） |
| `docs/triage.png` | 一覧のスクリーンショット |
| `shot.py` | スクリーンショットを撮るスクリプト |

## 限界

- **AI の分類・急ぎの判断・下書きは、人が確かめる前提です。** このデモの「要確認」は、確かめる手間を減らす目印であって、「印が無ければ安全」という保証ではありません。下書きは自動では送りません。
- 検証ルールは単純な言葉と数字の照合です。言い回しを変えた急ぎの表現や、約束にあたる別の言葉は見逃します。
- API 方式（`ANTHROPIC_API_KEY`）のコードはありますが、**未実行**です。このデモで実際に動かして確かめたのは CLI 方式（`claude -p`）だけです。
- 添付ファイル、メールのスレッド（過去のやり取り）、画像だけのメールは扱っていません。
- 例は9通だけです。実際の業務に使うには、依頼者の実際のメールでの確認と、ルールの調整が必要です。
