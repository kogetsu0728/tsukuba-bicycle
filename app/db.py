import sqlite3
from pathlib import Path

import click
from flask import current_app, g


def get_db():
    """現在の処理で共有するデータベース接続を返す。"""
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection

    return g.db


def close_db(_error=None):
    """現在の処理で使ったデータベース接続を閉じる。"""
    connection = g.pop("db", None)

    if connection is not None:
        connection.close()


def init_db():
    """schema.sqlを実行してデータベースを初期化する。"""
    database_path = Path(current_app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = get_db()
    schema_path = Path(current_app.root_path) / "schema.sql"

    with schema_path.open(encoding="utf-8") as schema_file:
        connection.executescript(schema_file.read())


@click.command("init-db")
def init_db_command():
    """コマンドラインからデータベースを初期化する。"""
    init_db()
    click.echo("Initialized the database.")


def init_app(app):
    """データベース関連の後処理とコマンドをアプリに登録する。"""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
