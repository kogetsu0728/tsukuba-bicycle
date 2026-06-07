# 8. Gitでの開発

## この章で分かること

- GitとGitHubの違い
- ブランチを使う理由
- 変更確認、コミット、Push、Pull Requestの流れ
- 他の変更を誤って消さないための基本

## 1. GitとGitHub

- Git: 手元のコンピューターで変更履歴を管理するソフトウェア
- GitHub: Gitの履歴を共有し、レビューやPull Requestを行うサービス

**コミット**は変更内容と説明をひとまとまりの履歴として保存する操作です。

## 2. 作業前に状態を確認する

```bash
git status
git branch
```

`git branch`で先頭に`*`があるものが現在のブランチです。
このプロジェクトでは`main`へ直接変更を入れず、作業ブランチを作ります。

## 3. ブランチを作る

ブランチ名は目的が分かる名前にします。

```bash
git switch -c docs/beginner-guide
```

すでに別の作業ブランチにいる場合は、勝手に新しいブランチへ移動せず、
その作業の方針を確認します。

## 4. 小さく変更する

1つの目的に必要なファイルだけを変更します。変更中はこまめに確認します。

```bash
git status --short
git diff
```

`git diff`はまだコミットしていない変更を表示します。意図しないファイルや、
デバッグ用の文字が入っていないか確認します。

## 5. チェックを実行する

```bash
./scripts/check.sh
```

エラーがある状態でコミットやPull Requestへ進まず、原因を直して再実行します。

## 6. コミットする

まず、コミットへ含めるファイルを指定します。

```bash
git add README.md docs/guide
git status
```

内容を確認してコミットします。

```bash
git commit -m "Add beginner startup guide"
```

`git add .`は関係ない変更も追加しやすいため、初心者のうちはファイルを指定する方が
安全です。

## 7. GitHubへPushする

```bash
git push -u origin docs/beginner-guide
```

初回の`-u`で手元のブランチとGitHub上のブランチを対応させます。
2回目以降は通常`git push`だけで送れます。

## 8. Pull Requestを作る

Pull Requestには次を書きます。

- 何を変更したか
- なぜ変更したか
- どのように確認したか
- レビュー時に見てほしい点

レビュー後、このプロジェクトの運用に従って`dev`または`main`へマージします。
自分で判断して`main`へ直接Pushしません。

## 9. やってはいけない操作

- 他の人の未コミット変更を消す
- 内容を確認せず`git add .`する
- `main`へ直接Pushする
- 意味を理解せず`git reset --hard`や強制Pushを使う
- DB、アップロード画像、秘密情報をコミットする

## 演習: 現在の差分を説明する

次を実行し、変更ファイルと差分を確認してください。

```bash
git status --short --branch
git diff --stat
git diff
```

**ヒント:** `M`は変更済み、`??`はGitがまだ追跡していないファイルです。

**解答例:** 「現在のブランチ名」「変更したファイル」「追加・削除行数」を自分の言葉で
説明できれば成功です。この演習はGitを変更しないため、元に戻す操作は不要です。

## 確認チェックリスト

- [ ] 現在のブランチを確認できる
- [ ] `git status`と`git diff`の役割が分かる
- [ ] 関係するファイルだけをコミットへ追加できる
- [ ] Pull Requestまでの流れを説明できる

[前へ](07-testing.md) | [次へ: 用語集](09-glossary.md)
