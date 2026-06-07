# 4. 画面表示の流れ

## この章で分かること

- `/`を開いて地図が表示されるまでの流れ
- Blueprintとテンプレート継承
- HTMLからJavaScriptへURLを渡す方法
- Leafletがピンを表示する仕組み

## 1. Flaskアプリを組み立てる

[`app/__init__.py`](../../app/__init__.py)の`create_app()`が最初の中心です。

```text
create_app()
  |- Flaskを作る
  |- DBと画像保存先を設定する
  |- 必要なディレクトリを作る
  |- DB終了処理とCLIを登録する
  |- pages Blueprintを登録する
  `- api Blueprintを登録する
```

**Blueprint**は、関連するURL処理をまとめるFlaskの仕組みです。このアプリは
HTML画面用の`pages`とJSON用の`api`に分けています。

## 2. URLからテンプレートへ

ブラウザが`GET /`を送ると、[`app/routes/pages.py`](../../app/routes/pages.py)の
次の関数が選ばれます。

```python
@bp.get("/")
def map_page():
    return render_template("map.html")
```

デコレーター`@bp.get("/")`は「GETで`/`へ来たら、この関数を使う」という意味です。

## 3. テンプレート継承

[`map.html`](../../app/templates/map.html)は
[`base.html`](../../app/templates/base.html)を継承します。

```text
base.html
  |- 共通のhead、ヘッダー、ナビゲーション
  |- contentを入れる場所
  `- scriptsを入れる場所
       ^
       |
map.html
  |- 地図用HTML
  `- Leafletとmap.js
```

Jinjaの`{% block content %}`は、子テンプレートが内容を差し込む場所です。
`url_for()`を使うと、URLを文字列で重複して書かずに生成できます。

## 4. HTMLからJavaScriptへ

[`map.html`](../../app/templates/map.html)には次のような`data-*`属性があります。

```html
<div id="map" data-posts-url="..."></div>
```

[`map.js`](../../app/static/js/map.js)は`mapElement.dataset.postsUrl`で値を読み取ります。これにより、
Flaskが作ったAPIのURLをJavaScriptへ安全に渡せます。

## 5. APIからピンを表示する

[`map.js`](../../app/static/js/map.js)の流れは次のとおりです。

```text
loadPosts()
  |- fetch()でGET /api/posts
  |- JSONをallPostsへ保存
  `- renderPosts()
       |- 選択中の注意種別で絞り込む
       |- 以前のピンを消す
       |- 投稿ごとにLeafletのマーカーを作る
       `- 全ピンが見える範囲へ地図を移動する
```

ポップアップへ投稿本文を入れる前に`escapeHtml()`を通しています。利用者が入力した
文字をHTMLとして実行させないための重要な処理です。

## 6. 注意種別フィルター

凡例ボタンにはクリックイベントを登録します。押した注意種別を
`selectedCaution`へ保存し、`renderPosts()`をもう一度呼びます。
DBやAPIへ再問い合わせず、すでに取得した`allPosts`を絞り込みます。

## 演習: 地図画面の見出しを変更する

[`app/templates/map.html`](../../app/templates/map.html)の`<h1>地図</h1>`を
`<h1>注意情報マップ</h1>`へ変更し、
ブラウザを再読み込みしてください。

**ヒント:** `--debug`で起動していれば、Python側の変更は自動反映されます。
テンプレート変更は通常、ブラウザの再読み込みだけで確認できます。

**解答例:** `<h1>注意情報マップ</h1>`と書き換え、画面の見出しが変われば成功です。

確認後は元の`<h1>地図</h1>`へ戻してください。Gitで戻す前に、他の変更を
消さないよう`git diff app/templates/map.html`で差分を確認します。

## 確認チェックリスト

- [ ] URLとPython関数の対応を説明できる
- [ ] Blueprintの目的が分かる
- [ ] [`base.html`](../../app/templates/base.html)と
      [`map.html`](../../app/templates/map.html)の関係が分かる
- [ ] APIのJSONからピンが作られる流れを説明できる

[前へ](03-project-structure.md) | [次へ: 投稿処理の流れ](05-post-flow.md)
