# 5. 投稿処理の流れ

## この章で分かること

- 投稿ボタンを押してDBへ保存されるまでの流れ
- GPS、FormData、multipart/form-data
- APIでの入力確認とエラー応答
- 写真ファイルとDBの画像パスの違い

## 1. 投稿処理の全体像

```text
利用者がフォーム入力
  -> JavaScriptがGPSを取得
  -> FormDataをPOST /api/postsへ送信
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

## 3. フォーム送信を止める

`submitPost(event)`の最初に`event.preventDefault()`があります。通常のHTMLフォーム送信を
止め、JavaScriptが送信方法と画面遷移を管理するためです。

## 4. GPSを取得する

`navigator.geolocation.getCurrentPosition()`はブラウザの位置情報機能です。
利用者が拒否した場合やタイムアウトした場合は、メッセージを表示して送信を止めます。

位置情報は次の2つをフォームへ追加します。

- `latitude`: 緯度
- `longitude`: 経度

## 5. FormDataを送信する

`new FormData(form)`は入力欄、チェックボックス、写真をまとめます。
写真を含むため、通信形式は`multipart/form-data`になります。

JavaScriptで`Content-Type`を手動指定していません。ブラウザがファイルの区切り情報を
含む正しいヘッダーを自動作成するためです。

## 6. Flaskで入力を確認する

[`app/routes/api.py`](../../app/routes/api.py)の`parse_post_form()`は次を確認します。

- 本文が空ではない
- 注意種別が1つ以上ある
- 緯度と経度が数値である
- 注意種別IDが実在し、利用可能である
- 写真の拡張子が許可されている

問題があれば`ValueError`を発生させ、`create_post()`がJSONと`400`を返します。

## 7. 写真を保存する

写真の元ファイル名はそのまま使いません。`uuid4()`で重複しにくい名前を作り、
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
5. `commit()`で変更を確定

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

[前へ](04-page-flow.md) | [次へ: DBとAPI](06-database-api.md)
