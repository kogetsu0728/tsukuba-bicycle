# 5. 投稿処理の流れ

## この章で分かること

- 投稿ボタンを押してDBへ保存されるまでの流れ
- 現在位置の取得と、文字・写真をまとめて送る方法
- APIでの入力確認とエラー応答
- 写真ファイルとDBの画像パスの違い

## 1. 投稿処理の全体像

利用者が文字やファイルを入力して送信する画面部品を**フォーム（form）**と呼びます。

```text
利用者がフォーム入力
  -> JavaScriptが現在位置を取得
  -> フォームの文字と写真をまとめてPOST /api/postsへ送信
  -> Flaskが入力を検証
  -> 写真をuploads/へ保存
  -> 投稿、注意種別、写真パスをSQLiteへ保存
  -> 作成した投稿をJSONで返す
  -> JavaScriptが地図画面へ移動
```

## 2. 注意種別を読み込む

[`post_new.html`](../../app/templates/post_new.html)には空の`#caution-types`があります。
ページ表示後、[`post_form.js`](../../app/static/js/post_form.js)が
`GET /api/caution-types`を呼び、チェックボックスを作ります。

注意種別をHTMLへ直接重複して書かず、APIから取得するため、DB側のIDと一致します。
HTMLはチェックボックスを置く場所だけを用意し、実際の選択肢はJavaScriptが作る構成です。

## 3. フォーム送信を止める

フォーム送信という出来事を表す値が`event`です。`submitPost(event)`の最初にある
`event.preventDefault()`は、ブラウザ標準のHTMLフォーム送信を
止め、JavaScriptが送信方法と画面遷移を管理するためです。

## 4. GPSを取得する

**GPS**は、人工衛星などを利用して現在位置を求める仕組みです。
`navigator.geolocation.getCurrentPosition()`はブラウザの位置情報機能です。
利用者が拒否した場合やタイムアウトした場合は、メッセージを表示して送信を止めます。

位置情報は次の2つをフォームへ追加します。

- `latitude`: 緯度
- `longitude`: 経度

位置情報は利用者の許可が必要です。拒否された場合に勝手な固定座標で投稿せず、
処理を止めて理由を表示します。

## 5. 文字と写真をまとめて送信する

フォームの入力値を送信用にまとめるJavaScriptの仕組みを
**FormData（フォームデータ）**と呼びます。`new FormData(form)`は入力欄、
チェックボックス、写真をまとめます。写真を含むため、データを複数の部分に分けて送る
`multipart/form-data`という通信形式になります。

HTTP通信で本文とは別に送る付加情報を**ヘッダー（header）**と呼びます。
データ形式を伝えるHTTPヘッダーが`Content-Type`です。このコードでは
`Content-Type`を手動指定していません。ブラウザがファイルの区切り情報を
含む正しいヘッダーを自動作成するためです。

## 6. Flaskで入力を確認する

受け取った値が決められた条件を満たすか確認することを**検証（validation）**と
呼びます。
[`app/routes/api.py`](../../app/routes/api.py)の`parse_post_form()`は次を確認します。

- 本文が空ではない
- 注意種別が1つ以上ある
- 緯度と経度が数値である
- 注意種別IDが実在し、利用可能である
- 写真の拡張子が許可されている

問題があれば`ValueError`を発生させ、`create_post()`がJSONと`400`を返します。

ブラウザにも`required`などの入力確認がありますが、APIはブラウザ以外からも
呼び出せます。そのため、保存直前のAPI側でも必ず確認します。

## 7. 写真を保存する

写真の元ファイル名はそのまま使いません。重複しにくいランダムな識別子を作る
`uuid4()`を使って新しい名前を作り、
[`app/static/uploads/`](../../app/static/uploads/)へ保存します。

```text
画像本体: app/static/uploads/ランダムな名前.png
DBの値:  /static/uploads/ランダムな名前.png
```

DBへ画像本体を入れず、ブラウザがアクセスするパスだけを保存します。

## 8. DBへまとめて保存する

`insert_post()`は次の順番で保存します。

1. `posts`へ本文、日時、緯度、経度を追加
2. 作成された投稿IDを取得
3. `post_cautions`へ注意種別との組み合わせを追加
4. `post_photos`へ画像パスと表示順を追加
5. `commit()`で一連のDB変更を確定

ここでの`commit()`はSQLiteへの変更を確定する操作です。Gitのコミットとは
同じ英単語ですが、対象が異なります。

## 演習: 必須項目エラーを見る

投稿画面で本文を空のまま送信してみてください。ブラウザ標準の`required`チェックが
先に動くため、通常はAPIまで送られません。

次にテストを使って、APIへ空本文を直接送る場合を確認します。

```bash
uv run pytest tests/test_api_posts.py::test_create_post_requires_body -v
```

**ヒント:** テストはブラウザの入力制限を通らず、Flask APIを直接呼びます。

**解答例:** テストが成功すれば、APIが`400`と`body is required`を返す仕様が
守られています。ファイル変更はないため、元に戻す作業は不要です。

## 確認チェックリスト

- [ ] GPSをJavaScriptで取得する理由が分かる
- [ ] FormDataを使う理由が分かる
- [ ] ブラウザ側とAPI側の両方で入力確認する理由が分かる
- [ ] 画像本体とDBの画像パスの違いを説明できる

## 公式リファレンス

- [MDN: FormDataの使用（日本語）](https://developer.mozilla.org/ja/docs/Web/API/XMLHttpRequest_API/Using_FormData_Objects)
- [MDN: Geolocation API（日本語）](https://developer.mozilla.org/ja/docs/Web/API/Geolocation_API)
- [Flask: ファイルアップロード（英語）](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/)

[前へ](04-page-flow.md) | [次へ: DBとAPI](06-database-api.md)
