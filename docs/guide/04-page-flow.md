# 4. 画面表示の流れ

## この章で分かること

- `/`を開いて地図が表示されるまでの流れ
- URL処理をまとめる仕組みと、共通HTMLを再利用する方法
- HTMLからJavaScriptへURLを渡す方法
- 地図上へ投稿のピンを表示する仕組み

## 最初に知る言葉

- **ルーティング（routing）**: URLと、実行するPython関数を対応させること
- **デコレーター（decorator）**: 関数の直前に`@`で書き、関数へ設定を追加する仕組み
- **テンプレート継承**: 共通HTMLを親として再利用し、画面固有部分だけを書く方法
- **属性（attribute）**: HTML要素へ追加する設定値。`id`や`data-posts-url`など
- **Blueprint（ブループリント）**: 関連するURL処理を部品としてまとめるFlaskの仕組み
- **Leaflet（リーフレット）**: ブラウザへ地図やピンを表示するJavaScriptライブラリ

## 1. Flaskアプリを組み立てる

[`app/__init__.py`](../../app/__init__.py)の`create_app()`が最初の中心です。

```text
create_app()
  |- Flaskを作る
  |- DBと画像保存先を設定する
  |- 必要なディレクトリを作る
  |- DBの終了処理とターミナル用コマンドを登録する
  |- pages Blueprintを登録する
  `- api Blueprintを登録する
```

関連するURL処理をまとめ、あとからFlaskアプリへ登録する部品を
**Blueprint（ブループリント）**と呼びます。このアプリは
HTML画面用の`pages`とJSON用の`api`に分けています。

## 2. URLからテンプレートへ

ブラウザが`GET /`を送ると、[`app/routes/pages.py`](../../app/routes/pages.py)の
次の関数が選ばれます。

```python
@bp.get("/")
def map_page():
    return render_template("map.html")
```

関数へ追加設定を付けるPythonの仕組みを**デコレーター（decorator）**と呼びます。
`@bp.get("/")`は「GETで`/`へ来たら、この関数を使う」という設定です。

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

Flaskが標準で利用するテンプレート処理ツールを**Jinja（ジンジャ）**と呼びます。
Jinjaの`{% block content %}`は、子テンプレートが内容を差し込む場所です。
`url_for()`を使うと、URLを文字列で重複して書かずに生成できます。

## 4. HTMLからJavaScriptへ

HTML要素へ独自の情報を持たせる仕組みを**`data-*`属性**と呼びます。
[`map.html`](../../app/templates/map.html)には次のような属性があります。

```html
<div id="map" data-posts-url="..."></div>
```

[`map.js`](../../app/static/js/map.js)は`mapElement.dataset.postsUrl`で値を読み取ります。
これにより、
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

利用者が入力した記号をHTMLの命令ではなく通常の文字として扱える形へ変換することを
**エスケープ（escape）**と呼びます。ポップアップへ投稿本文を入れる前に
`escapeHtml()`を通し、入力された文字がHTMLとして実行されることを防いでいます。

## 6. 注意種別フィルター

クリックなど、ブラウザ内で起きた出来事を**イベント（event）**と呼びます。
凡例ボタンにはクリックイベントが起きたときの処理を登録します。押した注意種別を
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

## 公式リファレンス

- [Flask: Blueprint（英語）](https://flask.palletsprojects.com/en/stable/blueprints/)
- [Flask: テンプレート（英語）](https://flask.palletsprojects.com/en/stable/templating/)
- [MDN: `data-*`属性（日本語）](https://developer.mozilla.org/ja/docs/Learn_web_development/Howto/Solve_HTML_problems/Use_data_attributes)

[前へ](03-project-structure.md) | [次へ: 投稿処理の流れ](05-post-flow.md)
