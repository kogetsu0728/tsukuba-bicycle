import pytest

from app import create_app
from app.db import init_db


@pytest.fixture()
def app(tmp_path):
    """テスト専用のデータベースと保存先を使うFlaskアプリを作る。"""
    upload_folder = tmp_path / "uploads"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite"),
            "UPLOAD_FOLDER": upload_folder,
        }
    )

    with app.app_context():
        init_db()

    return app


@pytest.fixture()
def client(app):
    """テストからHTTPリクエストを送るためのクライアントを作る。"""
    return app.test_client()
