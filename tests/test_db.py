from app.db import get_db


def test_init_db_adds_caution_types(app):
    """DB初期化時に既定の注意種別が登録されることを確認する。"""
    with app.app_context():
        rows = get_db().execute("SELECT name FROM caution_types ORDER BY id").fetchall()

    assert [row["name"] for row in rows] == [
        "水たまり",
        "危険",
        "通行止め",
    ]
