from app.db import get_db


def test_init_db_adds_caution_types(app):
    with app.app_context():
        rows = get_db().execute("SELECT name FROM caution_types ORDER BY id").fetchall()

    assert [row["name"] for row in rows] == [
        "水たまり",
        "通行止め",
        "工事中",
        "段差",
        "滑りやすい",
    ]
