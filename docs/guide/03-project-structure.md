# 3. プロジェクト構成

## この章で分かること

- 各ディレクトリと主要ファイルの役割
- 初めてコードを読むときの順番
- 生成物とソースコードの違い

## 1. 全体構成

```text
app/                 アプリ本体
  routes/            URLごとのPython処理
  templates/         HTMLテンプレート
  static/            CSS、JavaScript、投稿画像
tests/               DBとAPIの自動テスト
e2e/                 ブラウザ操作の自動テスト
scripts/             開発を補助するスクリプト
docs/guide/          この教材
instance/            開発用SQLite DB（Git管理外）
pyproject.toml        Pythonプロジェクトとツールの設定
uv.lock               ライブラリの正確なバージョン
README.md             プロジェクトの入口
AGENTS.md             開発ルール
```

## 2. [`app/`](../../app/): アプリ本体

### [`app/__init__.py`](../../app/__init__.py)

Flaskアプリを組み立てる入口です。`create_app()`は設定、保存先、DB、
Blueprintを準備します。この作り方をApplication Factoryと呼びます。

### [`app/routes/pages.py`](../../app/routes/pages.py)

HTML画面を返します。例えば`/`にアクセスすると
[`map.html`](../../app/templates/map.html)を返します。

### [`app/routes/api.py`](../../app/routes/api.py)

JSON APIを返します。入力確認、DB読み書き、写真保存も担当します。
このプロジェクトで最も処理が多いファイルなので、最初から全部理解する必要はありません。

### [`app/db.py`](../../app/db.py)と[`app/schema.sql`](../../app/schema.sql)

[`db.py`](../../app/db.py)はSQLiteへの接続と初期化コマンドを管理します。
[`schema.sql`](../../app/schema.sql)はテーブルの形と初期データを定義します。

## 3. 画面関係

### [`app/templates/`](../../app/templates/)

FlaskがHTMLを生成するためのテンプレートです。
[`base.html`](../../app/templates/base.html)が共通の土台で、各画面がそれを継承します。

### [`app/static/`](../../app/static/)

Flaskで加工せず、そのままブラウザへ渡すファイルです。

- [`css/style.css`](../../app/static/css/style.css): 全画面の見た目
- [`js/map.js`](../../app/static/js/map.js): 地図とピン
- [`js/post_form.js`](../../app/static/js/post_form.js): GPS取得と投稿送信
- [`js/posts.js`](../../app/static/js/posts.js): 投稿一覧
- [`js/post_detail.js`](../../app/static/js/post_detail.js): 投稿詳細と写真拡大
- [`uploads/`](../../app/static/uploads/): 投稿された画像

## 4. テスト関係

- [`tests/conftest.py`](../../tests/conftest.py): テスト用アプリとクライアントを準備
- [`tests/test_db.py`](../../tests/test_db.py): DB初期化を確認
- [`tests/test_api_posts.py`](../../tests/test_api_posts.py): APIの正常系とエラーを確認
- [`e2e/conftest.py`](../../e2e/conftest.py): テスト用Webサーバーを準備
- [`e2e/test_map_screen.py`](../../e2e/test_map_screen.py)と
  [`e2e/test_post_flow.py`](../../e2e/test_post_flow.py): Playwrightでブラウザを操作

## 5. Git管理されないファイル

[`.gitignore`](../../.gitignore)には履歴へ含めないファイルが書かれています。

- `.venv/`: uvが作るPython環境
- `instance/`: ローカルのDB
- [`app/static/uploads/*`](../../app/static/uploads/): 利用者が投稿した画像
- キャッシュ: Pythonやテストツールが自動生成する一時ファイル

これらは別の環境で再作成できるか、個人の実行結果なのでGitへ入れません。

## 6. おすすめの読み順

1. [`app/routes/pages.py`](../../app/routes/pages.py)でURLと画面の対応を見る
2. [`app/templates/map.html`](../../app/templates/map.html)で地図画面のHTMLを見る
3. [`app/static/js/map.js`](../../app/static/js/map.js)でAPI通信を見る
4. [`app/routes/api.py`](../../app/routes/api.py)の`posts()`でAPIを見る
5. [`app/db.py`](../../app/db.py)と[`app/schema.sql`](../../app/schema.sql)で保存方法を見る
6. 対応するテストを読む

## 演習: URLを担当するファイルを探す

`/posts/new`を開いたときに使われるPython、HTML、JavaScriptを探してください。

**ヒント:** [`pages.py`](../../app/routes/pages.py)からテンプレート名を見つけ、
テンプレート末尾の`script`を見ます。

**解答例:** 次の3ファイルです。

1. [`app/routes/pages.py`](../../app/routes/pages.py)
2. [`app/templates/post_new.html`](../../app/templates/post_new.html)
3. [`app/static/js/post_form.js`](../../app/static/js/post_form.js)

ファイルは変更していないため、元に戻す作業は不要です。

## 確認チェックリスト

- [ ] `routes`、`templates`、`static`の違いが分かる
- [ ] DB定義があるファイルを見つけられる
- [ ] APIテストとE2Eテストの場所が分かる
- [ ] `instance/`をGit管理しない理由が分かる

[前へ](02-web-basics.md) | [次へ: 画面表示の流れ](04-page-flow.md)
