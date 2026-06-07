# 2. Webアプリの基礎

## この章で分かること

- ブラウザとWebサーバーの役割
- HTTPリクエストとレスポンス
- HTML、CSS、JavaScriptの分担
- APIとJSONの役割

## 最初に知る言葉

- **クライアント（client）**: サーバーへ処理を依頼する側。この教材では主にブラウザ
- **サーバー（server）**: 依頼を受け取り、画面やデータを返す側。この教材ではFlask
- **HTTP**: Webで使う通信規約。Hypertext Transfer Protocolの略

## 1. Webアプリの全体像

このアプリでは、クライアントであるブラウザと、サーバーであるFlaskが
ネットワーク越しに会話します。

```text
利用者
  |
  v
ブラウザ -- HTTPリクエスト --> Flask -- 保存・検索 --> データベース
ブラウザ <-- HTTPレスポンス -- Flask <--   結果   -- データベース
```

クライアントからサーバーへ送る問い合わせを**リクエスト（request）**、
サーバーからクライアントへ返す結果を**レスポンス（response）**と呼びます。
HTTPでは、原則として1回のリクエストに対して1回のレスポンスが返ります。

## 2. URL

Web上の場所を表す文字列を**URL**と呼びます。URLはUniform Resource Locatorの略です。

例として`http://127.0.0.1:5000/posts/1`を分解します。

| 部分 | 意味 |
|---|---|
| `http` | 通信方法 |
| `127.0.0.1` | 自分のコンピューター |
| `5000` | Flaskサーバーの受付番号（ポート） |
| `/posts/1` | サーバー内の場所（パス） |

`127.0.0.1`は「このコンピューター自身」を指す特別なアドレスです。通常、このURLで
起動した開発サーバーは、同じコンピューターのブラウザから確認します。

## 3. HTTPメソッド

リクエストが行いたい操作の種類を**HTTPメソッド**と呼びます。同じURLでも、
メソッドによって目的が変わります。

| メソッド | 主な用途 | このアプリの例 |
|---|---|---|
| `GET` | 情報を取得する | 投稿一覧を取得する |
| `POST` | 新しい情報を送る | 投稿を作成する |

レスポンスには処理結果を3桁の数字で表す**ステータスコード（status code）**があります。

- `200`: 正常に取得できた
- `201`: 新しく作成できた
- `400`: 送信内容に問題がある
- `404`: 対象が見つからない

## 4. 画面を作る3つの技術

### HTML

HTMLはHyperText Markup Languageの略です。
見出し、入力欄、ボタンなど、ページの構造を作ります。
このプロジェクトでは[`app/templates/`](../../app/templates/)にあります。

### CSS

CSSはCascading Style Sheetsの略です。
色、余白、文字サイズ、配置など、見た目を指定します。
このプロジェクトでは
[`app/static/css/style.css`](../../app/static/css/style.css)にあります。

### JavaScript

JavaScriptはブラウザでも動くプログラミング言語です。
ボタン操作、API通信、地図表示など、ブラウザ内の動きを作ります。
このプロジェクトでは[`app/static/js/`](../../app/static/js/)にあります。

## 5. APIとJSON

プログラム同士が決められた方法で情報をやり取りする窓口を**API**と呼びます。
APIはApplication Programming Interfaceの略です。
このアプリの`GET /api/posts`は投稿一覧をJSONで返します。

```json
[
  {
    "id": 1,
    "body": "水たまりがあります",
    "posted_at": "2026-06-01 12:00:00",
    "latitude": 36.083,
    "longitude": 140.11,
    "cautions": ["水たまり"],
    "photos": []
  }
]
```

**JSON**はJavaScript Object Notationの略で、文字列、数値、配列、オブジェクトなどを
テキストで表すデータ形式です。Pythonの辞書やリストに似ています。JavaScriptはこのデータを
受け取り、地図のピンや投稿カードを作ります。

## 6. 同期と非同期

通信やファイル読み込みの完了を待つ間に、別の処理を進められる仕組みを
**非同期処理（asynchronous processing）**と呼びます。API通信には時間がかかるため、
JavaScriptでは`async`、`await`を使います。

```javascript
const response = await fetch("/api/posts");
const posts = await response.json();
```

`fetch()`はHTTPリクエストを送るブラウザの機能です。1行目でAPIへ問い合わせ、
サーバーからのレスポンスを表す値を受け取ります。2行目でレスポンス本文のJSONを
JavaScriptの値に変換します。

## 演習: APIをブラウザで見る

サーバー起動中に、ブラウザで次を開きます。

```text
http://127.0.0.1:5000/api/caution-types
```

**ヒント:** 画面らしい見た目ではなく、角括弧や波括弧を含む文字が表示されます。

**解答例:** `id`と`name`を持つJSONの配列が表示されれば成功です。
これはHTML画面ではなく、JavaScript向けのデータです。

## 確認チェックリスト

- [ ] リクエストとレスポンスを説明できる
- [ ] GETとPOSTの違いが分かる
- [ ] HTML、CSS、JavaScriptの役割を分けて説明できる
- [ ] APIがJSONを返す理由が分かる

## 公式リファレンス

- [MDN: HTTPの概要（日本語）](https://developer.mozilla.org/ja/docs/Web/HTTP/Guides/Overview)
- [MDN: Fetch APIの使用（日本語）](https://developer.mozilla.org/ja/docs/Web/API/Fetch_API/Using_Fetch)
- [MDN: JSON（日本語）](https://developer.mozilla.org/ja/docs/Learn_web_development/Core/Scripting/JSON)

[前へ](01-setup.md) | [次へ: プロジェクト構成](03-project-structure.md)
