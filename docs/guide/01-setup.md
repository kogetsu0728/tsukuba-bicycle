# 1. 環境構築と起動

## この章で分かること

- ターミナルとコマンドの役割
- `uv`が何をしているか
- アプリを起動してブラウザで開く方法
- よくある起動エラーの調べ方

## 1. リポジトリを取得する

GitHubにあるプロジェクトを手元へ取得します。この操作を**clone**と呼びます。

```bash
git clone https://github.com/kogetsu0728/tsukuba-bicycle.git
cd tsukuba-bicycle
```

すでにリポジトリを取得済みの場合、`git clone`は不要です。

## 2. ターミナルとは

ターミナルは、文字でコンピューターに命令を出す画面です。
入力する一行の命令を**コマンド**と呼びます。

まず、プロジェクトのルートディレクトリへ移動します。

```bash
cd /path/to/tsukuba-bicycle
```

現在いる場所は次のコマンドで確認できます。

```bash
pwd
```

WindowsのPowerShellでは、`pwd`の代わりに`Get-Location`も使えます。
[`README.md`](../../README.md)、[`app/`](../../app/)、
[`pyproject.toml`](../../pyproject.toml)が見える場所がルートです。

## 3. 必要なソフトウェア

- Git: ソースコードの変更履歴を管理する
- Python 3.11以上: Pythonコードを実行する
- uv: Python本体、ライブラリ、コマンド実行を管理する
- Webブラウザ: 画面を確認する

バージョンは次のように確認します。

```bash
git --version
python --version
uv --version
```

`command not found`と表示された場合は、そのソフトウェアが未導入か、
ターミナルから見つけられない状態です。

## 4. 依存関係を準備する

このプロジェクトが使うFlaskやpytestは
[`pyproject.toml`](../../pyproject.toml)に書かれています。
次のコマンドは、その内容と[`uv.lock`](../../uv.lock)に従って必要なライブラリを
準備します。

```bash
uv sync
```

通常、ライブラリはプロジェクト内の`.venv/`に入ります。
`.venv/`を手で編集する必要はありません。

E2Eテスト用ブラウザも準備します。

```bash
uv run playwright install chromium
```

OSによってPlaywrightのブラウザを導入できない場合でも、Google Chromeが
入っていれば[`./scripts/check.sh`](../../scripts/check.sh)がChromeを使用します。

## 5. DBを初期化する

```bash
uv run flask --app app init-db
```

このコマンドは[`app/schema.sql`](../../app/schema.sql)を読み込み、
`instance/app.sqlite`を作ります。
初期化すると既存テーブルを作り直すため、開発中の投稿データは消えます。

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
- [ ] DBを初期化できる
- [ ] サーバーを起動・停止できる

[前へ](README.md) | [次へ: Webアプリの基礎](02-web-basics.md)
