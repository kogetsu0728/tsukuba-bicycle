# AGENTS.md

このプロジェクトで作業する人・AIエージェント向けの開発ルールです。

## プロジェクト概要

このプロジェクトは、地図上に注意情報を投稿・閲覧するFlaskアプリです。

投稿には以下の情報を持たせます。

- 本文
- 投稿日時
- 緯度
- 経度
- 写真
- 注意種別

注意種別は自由入力ではなく、あらかじめ用意された選択肢です。

例：

- 水たまり
- 通行止め
- 工事中
- 段差
- 滑りやすい

## 使用技術

- Python 3
- Flask
- SQLite
- uv
- ruff
- pytest
- Playwright
- Leaflet
- HTML / CSS / JavaScript

## 基本方針

- できるだけ単純に実装する
- 初心者が読めるコードにする
- 複雑な抽象化を避ける
- 1つの関数に詰め込みすぎない
- 画面、API、DB処理をなるべく分ける
- 動く状態を保ちながら小さく変更する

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
    uploads/

tests/
  conftest.py
  test_db.py
  test_api_posts.py

e2e/
  test_post_flow.py
```

## Flaskの方針

FlaskアプリはApplication Factory構成にする。

```python
def create_app(test_config=None):
    app = Flask(__name__)

    if test_config is not None:
        app.config.update(test_config)

    return app
```

ルーティングは以下に分ける。

| ファイル | 役割 |
|---|---|
| `app/routes/pages.py` | HTML画面を返す |
| `app/routes/api.py` | JSON APIを返す |

## DBの方針

SQLiteを使う。

テーブルは以下を基本とする。

```text
posts
post_photos
caution_types
post_cautions
```

### posts

投稿本体。

```text
id
body
posted_at
latitude
longitude
```

### post_photos

投稿に添付された写真。

```text
id
post_id
image_path
display_order
```

### caution_types

注意種別。

```text
id
name
```

### post_cautions

投稿と注意種別の中間テーブル。

```text
post_id
caution_type_id
```

主キーは以下にする。

```sql
PRIMARY KEY (post_id, caution_type_id)
```

## DB設計ルール

- 画像ファイル本体をDBに保存しない
- 画像は `app/static/uploads/` に保存する
- DBには画像パスだけ保存する
- GPSを使うため、地名カラムは原則として作らない
- 注意種別は文字列で直接 `posts` に保存しない
- 注意種別は `caution_types` と `post_cautions` で管理する

## API設計

APIはJSONを返す。

必要なAPIは以下。

```text
GET  /api/posts
GET  /api/posts/<id>
POST /api/posts
GET  /api/caution-types
```

### GET /api/posts

地図表示・投稿一覧で使う。

返す情報：

```json
[
  {
    "id": 1,
    "body": "水たまりがあります",
    "posted_at": "2026-06-01 12:00:00",
    "latitude": 36.083,
    "longitude": 140.11,
    "cautions": ["水たまり"],
    "photos": ["/static/uploads/example.jpg"]
  }
]
```

### GET /api/posts/<id>

投稿詳細で使う。

### POST /api/posts

投稿作成で使う。

受け取る情報：

```text
body
latitude
longitude
caution_type_ids[]
photos[]
```

写真があるため、`multipart/form-data` を使う。

### GET /api/caution-types

投稿画面で注意種別を表示するために使う。

## HTML / CSSの方針

- テンプレートは `templates/` に置く
- 共通部分は `base.html` に置く
- CSSは `static/css/style.css` にまとめる
- まずは見た目より動作を優先する

## JavaScriptの方針

JavaScriptは必要最小限にする。

主な用途は以下。

- 地図表示
- 現在地取得
- 投稿フォーム送信
- APIから投稿取得

ファイルは以下に分ける。

| ファイル | 役割 |
|---|---|
| `static/js/map.js` | 地図表示、ピン表示 |
| `static/js/post_form.js` | GPS取得、投稿フォーム送信 |

## 地図機能の方針

地図表示にはLeafletを使う。

地図画面では以下を行う。

1. 地図を表示する
2. `/api/posts` から投稿を取得する
3. 投稿の緯度経度にピンを置く
4. ピンを押すと投稿内容を表示する
5. 投稿詳細画面へのリンクを表示する

## GPS取得の方針

GPS取得はブラウザのJavaScriptで行う。

取得する値：

```text
latitude
longitude
```

GPS取得に失敗した場合は、画面にエラーを表示する。

テスト時はGPSを扱いにくいため、固定座標を使えるようにしてよい。

例：

```text
latitude = 36.083
longitude = 140.110
```

## 写真アップロードの方針

- 複数枚アップロード可能にする
- 開発時は `app/static/uploads/` に保存する
- ファイル名の衝突を避ける
- 許可する拡張子を制限する

許可する拡張子の例：

```text
.jpg
.jpeg
.png
.gif
.webp
```

## ruffの方針

作業後は以下を実行する。

```bash
uv run ruff format .
uv run ruff check .
```

Pythonコードはruffで整形する。

## pytestの方針

pytestでは主にAPIとDB処理を確認する。

最低限必要なテスト：

- DB初期化
- 注意種別取得
- 投稿作成
- 投稿一覧取得
- 投稿詳細取得
- 404確認

テスト用DBは本番DBと分ける。

## Playwrightの方針

Playwrightでは主要な画面操作を確認する。

最低限必要なE2Eテスト：

- 地図画面を開く
- 投稿画面へ移動する
- 本文を入力する
- 注意種別を選択する
- 投稿する
- 投稿一覧に表示される

GPSはE2Eテストで扱いにくいため、テスト用の固定座標を使ってよい。

## uvの使い方

依存関係の追加。

```bash
uv add <package>
```

開発用依存関係の追加。

```bash
uv add --dev <package>
```

コマンド実行。

```bash
uv run <command>
```

## よく使うコマンド

アプリ起動。

```bash
uv run flask --app app run --debug
```

DB初期化。

```bash
uv run flask --app app init-db
```

ruff。

```bash
uv run ruff format .
uv run ruff check .
```

pytest。

```bash
uv run pytest
```

Playwright。

```bash
uv run pytest e2e
```

## Git運用

`main` に直接pushしない。

基本の流れ：

1. `dev` から作業ブランチを作る
2. 作業する
3. ruffとpytestを実行する
4. Pull Requestを作る
5. レビュー後に `dev` へmergeする
6. 完成版を `main` へmergeする

ブランチ名の例：

```text
feature/map-screen
feature/post-screen
feature/post-api
feature/post-list
feature/database
feature/tests
fix/upload-error
```

## コミットメッセージ例

```text
Add map screen
Add post form
Implement post API
Add caution type table
Fix photo upload path
Add API tests
```

## 実装順序

基本的には以下の順に進める。

1. Flaskの空アプリを作る
2. HTML画面を作る
3. 仮データで地図にピンを出す
4. DBを作る
5. APIを作る
6. 投稿フォームを作る
7. 写真アップロードを作る
8. 投稿一覧・詳細を作る
9. pytestを書く
10. Playwrightを書く

## 初心者向けタスクの切り方

悪いタスク例：

```text
投稿機能を作る
```

良いタスク例：

```text
投稿画面に本文入力欄を追加する
注意種別のチェックボックスを表示する
投稿ボタンを押したら入力内容をconsole.logする
```

タスクは小さく、画面上で確認できる形にする。

## やってはいけないこと

- `main` に直接pushする
- DBに画像本体を保存する
- 注意種別を自由入力にする
- `posts` テーブルに `tag1`, `tag2`, `tag3` のようなカラムを作る
- 巨大な関数を作る
- ruffを通さずにPRを出す
- 動かない状態で長く放置する

## 完了条件

機能を実装したら、最低限以下を確認する。

```bash
uv run ruff format .
uv run ruff check .
uv run pytest
```

画面に関わる変更なら、ブラウザで手動確認も行う。

確認すること：

- 画面が開ける
- ボタンが動く
- エラーが出ない
- DBに保存される
- 一覧・地図に反映される
