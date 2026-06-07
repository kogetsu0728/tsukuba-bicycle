# 7. テストとコード品質

## この章で分かること

- 自動テストを使う理由
- テスト前の準備を共通化する方法とテスト用DB
- APIだけのテストと、ブラウザを含むテストの違い
- Pythonコードの自動確認と一括チェックスクリプトの使い方

## 最初に知る言葉

- **自動テスト**: コマンドで同じ確認を繰り返せるようにしたプログラム
- **テストケース（test case）**: 1つの条件と期待結果を確認する単位
- **表明（assertion）**: 実際の値が期待どおりであると確認すること
- **fixture（フィクスチャ）**: テストに必要な準備や後片付けを再利用する仕組み
- **E2Eテスト**: End-to-Endの略で、利用者に近い操作を最初から最後まで確認するテスト
- **lint（リント）**: コードを実行せずに解析し、問題やルール違反を探すこと
- **pytest（パイテスト）**: Pythonのテストを実行し、結果を表示するツール
- **Playwright（プレイライト）**: ブラウザを自動操作するツール
- **Ruff（ラフ）**: Pythonコードの整形とlintを行うツール

## 1. なぜテストを書くのか

変更した機能だけを目で確認しても、別の機能が壊れていることがあります。
自動テストは決められた操作と期待結果を繰り返し確認します。

このプロジェクトではテストを2段階に分けています。

| 種類 | ツール | 確認する範囲 |
|---|---|---|
| DB・APIテスト | pytest | Python、入力確認、SQLite、JSON |
| E2Eテスト | pytest + Playwright | ブラウザ、HTML、JavaScript、API、DB |

## 2. pytestの基本

pytestが自動で見つけられるテスト関数は`test_`から始まります。`assert`は
実際の値が期待どおりであることを表明します。期待と異なる場合はテストが失敗します。

```python
def test_example():
    assert 1 + 1 == 2
```

通常のテストは次で実行します。

```bash
uv run pytest
```

特定のファイルだけを実行できます。

```bash
uv run pytest tests/test_api_posts.py -v
```

## 3. fixture（フィクスチャ）

fixtureは、複数のテストで使う準備や後片付けをまとめる仕組みです。
[`tests/conftest.py`](../../tests/conftest.py)には次があります。

- `app`: 一時ディレクトリにテスト専用DBと画像保存先を作る
- `client`: ブラウザなしでFlaskへリクエストを送る

pytestは`conftest.py`を自動的に探すため、各テストファイルでfixtureを
`import`する必要はありません。テスト関数の引数へ`client`と書くと、同名のfixtureが
テスト実行前に呼び出されます。

本番の`instance/app.sqlite`を使わないため、テストを実行しても開発中の投稿を
壊しません。`tmp_path`はpytestが用意する一時ディレクトリです。

## 4. APIテスト

[`tests/test_api_posts.py`](../../tests/test_api_posts.py)では次を確認します。

- 注意種別を取得できる
- 投稿を作成、一覧取得、詳細取得できる
- 存在しない投稿が`404`になる
- 写真パスが保存される
- 本文なしが`400`になる

APIテストは高速で、エラー原因を絞り込みやすいのが利点です。

## 5. E2Eテスト

E2EはEnd-to-End（端から端まで）の略で、利用者に近い形で最初から最後まで確認します。

[`e2e/conftest.py`](../../e2e/conftest.py)はテスト用Flaskサーバーを
空いているポートで起動します。
Playwrightはブラウザを開き、リンク、入力欄、ボタンを操作します。

```bash
uv run pytest e2e
```

E2Eは広い範囲を確認できますが、APIテストより遅く、ブラウザの準備も必要です。

## 6. ruff

ruffはPythonコードの整形とlintを行うツールです。整形は空白や改行などの書き方を
そろえること、lintはコードを解析して問題やルール違反を探すことです。

```bash
uv run ruff format --check .
uv run ruff check .
```

`format --check`は書き換えず、整形が必要か確認します。実際に整形する場合だけ
`uv run ruff format .`を使います。

## 7. 一括チェック

```bash
./scripts/check.sh
```

次を順番に実行し、途中で失敗しても残りを確認します。

1. フォーマットチェック
2. lintチェック
3. 単体・APIテスト
4. E2Eテスト

最後に失敗した項目を日本語で一覧表示します。pytestやruff自身の詳しいエラーは
加工せず表示されるため、その直前の日本語見出しと合わせて読みます。

## 演習: APIテストを1件追加する

[`tests/test_api_posts.py`](../../tests/test_api_posts.py)へ
「投稿一覧が最初は空」のテストを一時的に追加します。

```python
def test_get_posts_is_empty_at_first(client):
    response = client.get("/api/posts")

    assert response.status_code == 200
    assert response.get_json() == []
```

**ヒント:** 各テストは新しい一時DBを使うため、他のテストで作った投稿は残りません。

**解答例:** 次で追加したテストだけを実行します。

```bash
uv run pytest tests/test_api_posts.py::test_get_posts_is_empty_at_first -v
```

成功を確認したら、教材演習だけの変更を残さない場合は追加した関数を削除します。
`git diff`で削除できたことを確認してください。

## 確認チェックリスト

- [ ] APIテストとE2Eテストの違いが分かる
- [ ] fixtureが準備処理だと説明できる
- [ ] 開発用DBとテスト用DBが分かれている理由が分かる
- [ ] 一括チェックの失敗箇所を見つけられる

## 公式リファレンス

- [pytest: fixtureの使い方（英語）](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [pytest: fixtureリファレンス（英語）](https://docs.pytest.org/en/stable/reference/fixtures.html)
- [Playwright: pytestプラグイン（英語）](https://playwright.dev/python/docs/test-runners)
- [Ruff: Formatter（英語）](https://docs.astral.sh/ruff/formatter/)

[前へ](06-database-api.md) | [次へ: Gitでの開発](08-git-workflow.md)
