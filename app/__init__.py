from pathlib import Path

from flask import Flask

from app import db
from app.routes import api, pages


def create_app(test_config=None):
    """設定を読み込み、Flaskアプリを作成して返す。"""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "app.sqlite"),
        UPLOAD_FOLDER=Path(app.root_path) / "static" / "uploads",
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    app.register_blueprint(pages.bp)
    app.register_blueprint(api.bp)

    return app
