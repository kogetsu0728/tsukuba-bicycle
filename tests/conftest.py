import pytest

from app import create_app
from app.db import init_db


@pytest.fixture()
def app(tmp_path):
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
    return app.test_client()
