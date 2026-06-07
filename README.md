# 注意マップアプリ

地図上に「水たまり」「通行止め」「工事中」などの注意情報を投稿・閲覧できるWebアプリです。

## 概要

このアプリでは、ブラウザから現在地を取得し、その場所に注意情報を投稿できます。

主な機能は以下です。

- 地図上で注意投稿を閲覧する
- 現在地を取得して投稿する
- 注意種別を選択する
- 文章を入力する
- 写真を添付する
- 投稿一覧を確認する
- 投稿詳細を確認する

## まず起動する

事前にPython 3と[uv](https://docs.astral.sh/uv/)をインストールしてください。

初回は、プロジェクトのルートディレクトリで依存関係のインストールとDBの初期化を行います。

```bash
uv sync
uv run flask --app app init-db
```

次に、開発サーバーを起動します。

```bash
uv run flask --app app run --debug
```

起動後、ブラウザで以下のURLを開きます。

```text
http://127.0.0.1:5000
```

サーバーを停止するときは、起動したターミナルで `Ctrl+C` を押します。

2回目以降は、通常DBの初期化は不要です。以下のコマンドだけで起動できます。

```bash
uv run flask --app app run --debug
```

## 技術構成

| 種類 | 使用技術 |
|---|---|
| 開発言語 | Python 3 |
| Webフレームワーク | Flask |
| データベース | SQLite |
| パッケージ管理 | uv |
| コード品質管理 | ruff |
| 単体テスト | pytest |
| E2Eテスト | Playwright |
| 地図表示 | Leaflet |
| バージョン管理 | Git / GitHub |

## 初めて開発する方へ

Pythonの基礎学習を終え、このプロジェクトで初めてWebアプリ開発をする方向けに、
環境構築からコードの読み方、DB、API、テスト、Gitまでを説明する教材があります。

[初心者向けスタートアップガイドを読む](docs/guide/README.md)

## ディレクトリ構成

```text
app/
  __init__.py
  db.py
  schema.sql

  routes/
    pages.py
    api.py

  templates/
    base.html
    map.html
    post_new.html
    posts.html
    post_detail.html

  static/
    css/
      style.css
    js/
      map.js
      post_form.js
      posts.js
      post_detail.js
    uploads/

tests/
  conftest.py
  test_db.py
  test_api_posts.py

e2e/
  conftest.py
  test_map_screen.py
  test_post_flow.py

scripts/
  check.sh

docs/
  guide/

pyproject.toml
README.md
AGENTS.md
```

## 画面一覧

| URL | 画面 | 内容 |
|---|---|---|
| `/` | 地図画面 | 投稿ピンを地図上に表示する |
| `/posts/new` | 投稿画面 | 注意情報を投稿する |
| `/posts` | 投稿一覧画面 | 投稿を一覧表示する |
| `/posts/<id>` | 投稿詳細画面 | 1件の投稿を詳しく表示する |

## API一覧

| メソッド | URL | 内容 |
|---|---|---|
| `GET` | `/api/posts` | 投稿一覧をJSONで取得する |
| `GET` | `/api/posts/<id>` | 投稿詳細をJSONで取得する |
| `POST` | `/api/posts` | 新しい投稿を作成する |
| `GET` | `/api/caution-types` | 注意種別一覧を取得する |

## DB設計

### posts

投稿本体を保存するテーブルです。

| カラム | 型 | 説明 |
|---|---|---|
| `id` | INTEGER | 投稿ID |
| `body` | TEXT | 投稿本文 |
| `posted_at` | TEXT | 投稿日時 |
| `latitude` | REAL | 緯度 |
| `longitude` | REAL | 経度 |

### post_photos

投稿に添付された写真を保存するテーブルです。

| カラム | 型 | 説明 |
|---|---|---|
| `id` | INTEGER | 写真ID |
| `post_id` | INTEGER | 投稿ID |
| `image_path` | TEXT | 画像ファイルのパス |
| `display_order` | INTEGER | 表示順 |

### caution_types

注意種別を保存するテーブルです。

| カラム | 型 | 説明 |
|---|---|---|
| `id` | INTEGER | 注意種別ID |
| `name` | TEXT | 注意種別名 |

注意種別の例：

- 水たまり
- 通行止め
- 工事中
- 段差
- 滑りやすい

### post_cautions

投稿と注意種別の対応を保存する中間テーブルです。

| カラム | 型 | 説明 |
|---|---|---|
| `post_id` | INTEGER | 投稿ID |
| `caution_type_id` | INTEGER | 注意種別ID |

## テーブル定義例

```sql
CREATE TABLE posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    body TEXT NOT NULL,
    posted_at TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL
);

CREATE TABLE post_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    display_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE
);

CREATE TABLE caution_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE post_cautions (
    post_id INTEGER NOT NULL,
    caution_type_id INTEGER NOT NULL,
    PRIMARY KEY (post_id, caution_type_id),
    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    FOREIGN KEY (caution_type_id) REFERENCES caution_types(id)
);
```

## セットアップ

### 1. リポジトリを取得

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. 依存関係をインストール

```bash
uv sync
```

### 3. Playwrightのブラウザをインストール

```bash
uv run playwright install
```

### 4. DBを初期化

```bash
uv run flask --app app init-db
```

### 5. 開発サーバーを起動

```bash
uv run flask --app app run --debug
```

ブラウザで以下を開きます。

```text
http://127.0.0.1:5000
```

## 開発用コマンド

### アプリ起動

```bash
uv run flask --app app run --debug
```

### ruffで確認

```bash
uv run ruff check .
```

### ruffで整形

```bash
uv run ruff format .
```

### pytestを実行

```bash
uv run pytest
```

### Playwrightを実行

```bash
uv run pytest e2e
```

### すべてのチェックを一括実行

```bash
./scripts/check.sh
```

フォーマットチェック、lint、pytest、Playwrightを順番に実行します。
フォーマットチェックではファイルを書き換えません。
Google Chromeがインストールされている環境では、E2Eテストに使用します。

## 実装する機能

### 1. 地図表示

- `/` に地図を表示する
- Leafletを使う
- `/api/posts` から投稿データを取得する
- 投稿の緯度経度にピンを表示する
- ピンを押すと投稿内容の一部を表示する

### 2. 現在地取得

- 投稿画面でブラウザのGPS機能を使う
- 緯度と経度を取得する
- 取得できない場合はエラーメッセージを表示する

### 3. 投稿作成

- 投稿本文を入力できる
- 注意種別を選択できる
- 写真を添付できる
- 現在地の緯度経度を保存する
- 投稿日時を保存する

### 4. 写真アップロード

- 投稿時に複数の写真を添付できる
- 画像ファイルは `app/static/uploads/` に保存する
- DBには画像ファイルのパスを保存する

### 5. 注意種別

- 注意種別は自由入力ではなく、あらかじめ決められた選択肢にする
- 注意種別は `caution_types` テーブルで管理する
- 投稿には複数の注意種別を付けられる

### 6. 投稿一覧

- `/posts` で投稿一覧を表示する
- 投稿日時、本文、注意種別、写真の有無を表示する
- 投稿詳細画面へ移動できる

### 7. 投稿詳細

- `/posts/<id>` で投稿詳細を表示する
- 本文、投稿日、注意種別、写真、位置情報を表示する
- 地図画面へ戻れるようにする

### 8. テスト

pytestでは以下を確認する。

- DBを初期化できる
- 注意種別を取得できる
- 投稿を作成できる
- 投稿一覧を取得できる
- 投稿詳細を取得できる
- 存在しない投稿では404になる

Playwrightでは以下を確認する。

- 地図画面を開ける
- 投稿画面へ移動できる
- 投稿フォームに入力できる
- 注意種別を選択できる
- 投稿できる
- 投稿一覧に反映される

## 開発方針

- 最初から完璧に作らない
- まずは仮データで画面を作る
- 次にAPIを作る
- 最後にDBとつなぐ
- 初心者でも触れるように、タスクを小さく分ける

## ブランチ運用

基本のブランチは以下です。

```text
main
dev
feature/map-screen
feature/post-screen
feature/post-list
feature/database
feature/tests
```

ルール：

- `main` に直接pushしない
- 作業は `feature/...` ブランチで行う
- Pull Requestを作る
- レビュー後に `dev` へmergeする
- 完成版だけ `main` にmergeする

## 役割分担

| 役割 | 担当内容 |
|---|---|
| 技術リード | Flask基盤、DB、API、レビュー、統合 |
| UI担当 | HTML、CSS、画面レイアウト |
| 投稿機能担当 | 投稿画面、GPS取得、写真選択 |
| 表示・テスト担当 | 地図表示、一覧、詳細、テスト、発表資料 |

## 注意点

- 画像そのものはDBに入れない
- DBには画像ファイルのパスを保存する
- GPSから取得するため、地名カラムは持たない
- 注意種別は自由入力にしない
- 複数の注意種別は中間テーブルで管理する
