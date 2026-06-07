# 6. データベースとAPI

## この章で分かること

- アプリのデータを保存する仕組みと、保存・検索を命令する言語の基本
- 4つのテーブルの関係
- 主キー、外部キー、中間テーブル
- APIの入力と出力

## 最初に知る言葉

- **データベース（database）**: データを決まった形で保存し、検索しやすくする仕組み
- **テーブル（table）**: データを行と列で保存する単位
- **行（row）**: 1件分のデータ
- **列・カラム（column）**: 本文や投稿日時など、データの項目
- **SQL**: データベースへ検索や保存を命令する言語
- **SQLite（エスキューライト）**: 1つのファイルへデータを保存できるデータベース
- **トランザクション（transaction）**: 複数のDB変更をひとまとまりとして扱う仕組み

## 1. SQLiteとSQL

**データベース**は、データを決まった形で保存し、検索しやすくする仕組みです。
このアプリは1つのファイルで扱えるSQLiteを使います。

**SQL**はStructured Query Languageの略で、データベースへ命令する言語です。

```sql
SELECT * FROM posts;
```

このSQLは`posts`テーブルの全行を取得します。

## 2. テーブルの関係

```text
posts 1 -------- 多 post_photos
  |
  | 1
  |
  | 多
post_cautions
  | 多
  |
  | 1
caution_types
```

- 1つの投稿は複数の写真を持てる
- 1つの投稿は複数の注意種別を持てる
- 1つの注意種別は複数の投稿で使える

## 3. 各テーブル

### `posts`

投稿の中心です。本文、投稿日時、緯度、経度を持ちます。

### `post_photos`

写真のパスを持ちます。`post_id`によって所属する投稿を示します。

### `caution_types`

利用できる注意種別を管理します。自由入力にせず、表記とIDを統一します。

### `post_cautions`

投稿と注意種別を結びつける中間テーブルです。2つのIDの組み合わせを主キーにし、
同じ注意種別が同じ投稿へ重複登録されないようにします。

## 4. 主キーと外部キー

「一意」とは重複がなく、1つだけに決まるという意味です。
**主キー（primary key）**は行を一意に見分ける値です。`posts.id`が例です。

**外部キー（foreign key）**は別テーブルの行を指す値です。`post_photos.post_id`は
`posts.id`を指します。存在しない投稿IDの写真を防ぎます。

## 5. DB接続

[`app/db.py`](../../app/db.py)の`get_db()`は、1つのリクエスト中で同じ接続を
再利用します。
Flaskの`g`は、1回のリクエスト処理中だけ共有する値を保存する場所です。

リクエスト終了時には`close_db()`が接続を閉じます。接続の閉じ忘れを各API関数で
繰り返し書かない構成です。

## 6. SQLの`?`

次のSQLでは、投稿IDを文字列へ直接埋め込まず`?`を使います。

```python
get_db().execute("SELECT * FROM posts WHERE id = ?", (post_id,))
```

値とSQLを分けて渡すことで、入力をSQLとして実行される危険を防ぎます。

## 7. API一覧

| メソッド | URL | 成功時 | 主な失敗 |
|---|---|---|---|
| GET | `/api/caution-types` | `200` 注意種別配列 | - |
| GET | `/api/posts` | `200` 投稿配列 | - |
| GET | `/api/posts/<id>` | `200` 投稿 | `404` 投稿なし |
| POST | `/api/posts` | `201` 作成した投稿 | `400` 入力不正 |

APIはDBの行をそのまま返しません。`posts_to_json()`で注意種別と写真を集め、
ブラウザが使いやすい1つの投稿オブジェクトへ変換します。

## 演習: SQLiteの内容を見る

まずDBを初期化し、アプリから1件投稿します。その後、Python標準の`sqlite3`を使って
投稿を確認します。

```bash
uv run python -c "import sqlite3; print(sqlite3.connect('instance/app.sqlite').execute('SELECT id, body FROM posts').fetchall())"
```

**ヒント:** 結果は`[(1, '本文')]`のようなタプルのリストです。

**解答例:** 投稿IDと本文が表示されれば、ブラウザから送ったデータがSQLiteへ
保存されています。この演習で作った投稿を消してよい場合は、次でDB全体を初期化します。

```bash
uv run flask --app app init-db
```

## 確認チェックリスト

- [ ] 4テーブルの役割を説明できる
- [ ] 主キーと外部キーの違いが分かる
- [ ] 中間テーブルが必要な理由が分かる
- [ ] APIのステータスコードを説明できる

## 公式リファレンス

- [SQLite: SQL構文（英語）](https://www.sqlite.org/lang.html)
- [SQLite: 外部キー（英語）](https://www.sqlite.org/foreignkeys.html)
- [Flask: リクエストごとのDB接続（英語）](https://flask.palletsprojects.com/en/stable/patterns/sqlite3/)

[前へ](05-post-flow.md) | [次へ: テストとコード品質](07-testing.md)
