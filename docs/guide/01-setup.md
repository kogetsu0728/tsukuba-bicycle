# 1. 環境構築と起動

## この章で分かること

- ターミナルとコマンドの役割
- `uv`が何をしているか
- アプリを起動してブラウザで開く方法
- よくある起動エラーの調べ方

## 最初に知る言葉

- **リポジトリ（repository）**: プログラムのファイルと変更履歴をまとめた保管場所
- **クローン（clone）**: GitHubなどにあるリポジトリを手元へ複製すること
- **依存関係（dependency）**: このアプリを動かすために必要な外部ライブラリ
- **仮想環境（virtual environment）**: プロジェクトごとにPythonライブラリを分ける場所
- **DB**: データベース（database）の略。投稿などのデータを保存する仕組み

## 1. ターミナルを開く

ターミナルは、文字でコンピューターに命令を出す画面です。入力する一行の命令を
**コマンド**と呼びます。macOSやLinuxでは「ターミナル」、Windowsでは
「PowerShell」を開きます。

## 2. 必要なソフトウェアを確認する

- Git: ソースコードの変更履歴を管理する
- Python 3.11以上: Pythonコードを実行する
- uv: Python本体、ライブラリ、コマンド実行を管理する
- Webブラウザ: 画面を確認する

まだインストールしていない場合は、各公式サイトの手順に従ってください。

- [Gitのインストール](https://git-scm.com/downloads)
- [uvのインストール（英語）](https://docs.astral.sh/uv/getting-started/installation/)

学校や職場の端末ではインストール権限が制限されていることがあります。その場合は
端末の管理者へ確認してください。

バージョンは次のように確認します。

```bash
git --version
python --version
uv --version
```

`command not found`と表示された場合は、そのソフトウェアが未導入か、
ターミナルがコマンドを探す場所の一覧である**PATH（パス）**から見つけられない状態です。

## 3. リポジトリを取得する

GitHubにあるプロジェクトを手元へ複製します。この操作を**クローン（clone）**と
呼びます。

```bash
git clone git@github.com:kogetsu0728/tsukuba-bicycle.git
cd tsukuba-bicycle
```

1行目が複製、2行目が複製したディレクトリへの移動です。すでに取得済みの場合、
`git clone`は実行せず、`cd`だけでプロジェクトへ移動します。

このURLは**SSH**という認証方式を使います。初めて使う場合は、先に
[GitHubへSSH接続する手順（日本語）](https://docs.github.com/ja/authentication/connecting-to-github-with-ssh)
に従ってSSH鍵をGitHubへ登録してください。

現在いる場所は次のコマンドで確認できます。

```bash
pwd
```

WindowsのPowerShellでは、`pwd`の代わりに`Get-Location`も使えます。
[`README.md`](../../README.md)、[`app/`](../../app/)、
[`pyproject.toml`](../../pyproject.toml)が見える場所が、プロジェクトの一番上である
**ルートディレクトリ**です。以降のコマンドは、特に説明がない限りここで実行します。

## 4. 依存関係を準備する

外部ライブラリとは、自分たちで一から作らずに利用する、ほかの開発者が公開した
プログラムです。このプロジェクトが使う、Webアプリ作成用のFlaskや
自動テスト用のpytestは
[`pyproject.toml`](../../pyproject.toml)に書かれています。
次のコマンドは、その内容と[`uv.lock`](../../uv.lock)に従って必要なライブラリを
準備します。

```bash
uv sync
```

`uv sync`は、`uv.lock`に記録されたバージョンに合わせてライブラリをそろえます。
通常、ライブラリはプロジェクト内の仮想環境`.venv/`に入ります。
`.venv/`を手で編集する必要はありません。

アプリを起動するだけなら、ここまでで十分です。画面操作からデータ保存まで、端から端を
自動で確認するE2E（End-to-End）テストも実行する場合は、ブラウザ自動操作ツール
Playwright用のテストブラウザを追加で準備します。

```bash
uv run playwright install chromium
```

利用しているWindows、macOS、Linuxの種類によってテストブラウザを導入できない
場合でも、Google Chromeが
入っていれば[`./scripts/check.sh`](../../scripts/check.sh)がChromeを使用します。

## 5. DBを初期化する

ここでの**初期化**は、DBをアプリが使い始められる状態に作り直すことです。
**注意:** この操作はDBのテーブルを作り直します。すでに投稿データがある場合は
消えるため、初回セットアップ時、またはデータを消してよいと確認できた場合だけ
実行してください。

```bash
uv run flask --app app init-db
```

このコマンドは[`app/schema.sql`](../../app/schema.sql)を読み込み、
`instance/app.sqlite`を作ります。
成功すると`Initialized the database.`と表示されます。

## 6. 開発サーバーを起動する

```bash
uv run flask --app app run --debug
```

各部分には次の意味があります。

| 部分 | 意味 |
|---|---|
| `uv run` | プロジェクトの環境でコマンドを実行する |
| `flask` | Flaskの管理コマンドを使う |
| `--app app` | `app`パッケージからアプリを探す |
| `run` | 開発用Webサーバーを起動する |
| `--debug` | コード変更時の再起動と詳しいエラー表示を有効にする |

`uv run`は、コマンドを実行する前にプロジェクトの環境が最新か確認し、必要なら
同期します。そのため、仮想環境を手動で有効化しなくてもFlaskやpytestを実行できます。

ブラウザで次を開きます。

```text
http://127.0.0.1:5000
```

サーバーを停止するときは、起動したターミナルで`Ctrl+C`を押します。

## 7. うまく起動しない場合

### `No such command 'init-db'`

ルートディレクトリにいるか、`--app app`を付けたか確認します。

### `Address already in use`

5000番ポートを別のサーバーが使用しています。以前起動したサーバーを
`Ctrl+C`で停止するか、別のポートで起動します。

```bash
uv run flask --app app run --debug --port 5001
```

### DBに関するエラー

開発用データを消してよい場合は、DBを初期化し直します。

```bash
uv run flask --app app init-db
```

## 演習: 4つの画面を開く

サーバーを起動し、次のURLを順番に開いてください。

- `http://127.0.0.1:5000/`
- `http://127.0.0.1:5000/posts/new`
- `http://127.0.0.1:5000/posts`
- `http://127.0.0.1:5000/posts/999`

**ヒント:** 最後のURLは、画面自体は表示されますが、投稿が見つからないという
メッセージになります。

**解答例:** 地図、投稿フォーム、投稿一覧、投稿詳細の枠が表示されれば成功です。
最後の画面ではJavaScriptがAPIへ問い合わせ、存在しない投稿を処理します。

## 確認チェックリスト

- [ ] ルートディレクトリを説明できる
- [ ] `uv sync`と`uv run`の違いが分かる
- [ ] コマンドを実行するディレクトリを確認できる
- [ ] DBを初期化できる
- [ ] サーバーを起動・停止できる

## 公式リファレンス

- [uv: プロジェクトの同期（英語）](https://docs.astral.sh/uv/concepts/projects/sync/)
- [uv: プロジェクト内でコマンドを実行する（英語）](https://docs.astral.sh/uv/concepts/projects/run/)
- [Flask: 開発サーバーの実行（英語）](https://flask.palletsprojects.com/en/stable/quickstart/#a-minimal-application)

[前へ](README.md) | [次へ: Webアプリの基礎](02-web-basics.md)
