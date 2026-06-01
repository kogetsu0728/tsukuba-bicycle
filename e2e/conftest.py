from threading import Thread

import pytest
from werkzeug.serving import make_server

from app import create_app
from app.db import init_db


class LiveServer:
    def __init__(self, app):
        self.server = make_server("127.0.0.1", 0, app)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = Thread(target=self.server.serve_forever)
        self.thread.daemon = True

    def start(self):
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.thread.join()


@pytest.fixture()
def live_server(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "e2e.sqlite"),
            "UPLOAD_FOLDER": tmp_path / "uploads",
        }
    )

    with app.app_context():
        init_db()

    server = LiveServer(app)
    server.start()
    yield server
    server.stop()
