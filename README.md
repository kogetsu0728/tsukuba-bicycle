# 危険まるわかりマップ

自転車で走る人向けに、道路や道沿いの危険情報を地図上で共有できるWebアプリです。

筑波大学 情報学群 知識情報・図書館学類の2026年度授業「知識情報システム実習A」において、グループ10が制作しました。

水たまり、危険、通行止めなどの注意情報を投稿し、ほかの人の投稿を地図で確認できます。

## 動作イメージ

<p>
  <img src="docs/images/map-screen.png" alt="" width="30%">
  <img src="docs/images/post-detail.png" alt="" width="30%">
  <img src="docs/images/image-preview.png" alt="" width="30%">
</p>

## できること

- 地図上で危険情報を見る
- 現在地を使って危険情報を投稿する
- 注意種別を選んで投稿する
- 写真を添付する
- 投稿の詳細を見る

## ドキュメント

このプロジェクトを使ってWebアプリ開発を学ぶための資料は
[初心者向けスタートアップガイド](docs/guide/README.md)にあります。

## セットアップ

事前にPython 3と[uv](https://docs.astral.sh/uv/)をインストールしてください。

初回は、プロジェクトのルートディレクトリで依存関係とPlaywrightのブラウザをインストールします。

```bash
uv sync
uv run playwright install --with-deps
```

次に、データベースを初期化します。

```bash
uv run flask --app app init-db
```

## 起動方法

開発サーバーを起動します。

```bash
uv run flask --app app run --debug
```

起動後、ブラウザで以下のURLを開きます。

```text
http://127.0.0.1:5000
```

サーバーを停止するときは、起動したターミナルで `Ctrl+C` を押します。

2回目以降は、通常データベースの初期化は不要です。以下のコマンドだけで起動できます。

```bash
uv run flask --app app run --debug
```

## テスト

フォーマットチェック、lint、pytest、E2Eテストをまとめて実行できます。

```bash
./scripts/check.sh
```

個別に確認したい場合は、以下のコマンドを使います。

```bash
uv run ruff format --check .
uv run ruff check .
uv run pytest
uv run pytest e2e
```
