#!/usr/bin/env bash

set -u

failed_checks=()

# 指定されたチェックを実行し、失敗した項目を一覧に記録する。
run_check() {
    local check_name="$1"
    shift

    printf '\n[%s] を開始します。\n' "$check_name"

    if "$@"; then
        printf '[%s] は成功しました。\n' "$check_name"
    else
        local exit_code=$?
        printf '[%s] でエラーが発生しました（終了コード: %s）。\n' \
            "$check_name" "$exit_code"
        failed_checks+=("$check_name")
    fi
}

if ! command -v uv >/dev/null 2>&1; then
    printf 'エラー: uvコマンドが見つかりません。\n' >&2
    printf 'uvをインストールし、PATHが通っていることを確認してください。\n' >&2
    exit 1
fi

printf 'コードのフォーマット、lint、テストを一括で確認します。\n'

run_check "フォーマットチェック" uv run ruff format --check .
run_check "lintチェック" uv run ruff check .
run_check "単体・APIテスト" uv run pytest

e2e_command=(uv run pytest e2e)
if command -v google-chrome >/dev/null 2>&1; then
    e2e_command+=(--browser-channel=chrome)
fi
run_check "E2Eテスト" "${e2e_command[@]}"

printf '\n'

if ((${#failed_checks[@]} > 0)); then
    printf '以下のチェックでエラーが発生しました。\n'
    for check_name in "${failed_checks[@]}"; do
        printf '  - %s\n' "$check_name"
    done
    printf '上に表示された各コマンドのエラーメッセージを確認してください。\n'
    exit 1
fi

printf 'すべてのチェックが成功しました。\n'
