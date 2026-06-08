from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, request
from werkzeug.utils import secure_filename

from app.db import get_db

bp = Blueprint("api", __name__, url_prefix="/api")

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
ACTIVE_CAUTION_NAMES = ("水たまり", "危険", "通行止め")


def posts_to_json(rows):
    """複数の投稿データをAPIで返せる辞書の一覧に変換する。"""
    post_ids = [row["id"] for row in rows]
    cautions_by_post_id = fetch_cautions_by_post_id(post_ids)
    photos_by_post_id = fetch_photos_by_post_id(post_ids)

    return [row_to_post(row, cautions_by_post_id, photos_by_post_id) for row in rows]


def row_to_post(row, cautions_by_post_id=None, photos_by_post_id=None):
    """1件の投稿データを注意種別と写真を含む辞書に変換する。"""
    cautions_by_post_id = cautions_by_post_id or {}
    photos_by_post_id = photos_by_post_id or {}

    return {
        "id": row["id"],
        "body": row["body"],
        "posted_at": row["posted_at"],
        "latitude": row["latitude"],
        "longitude": row["longitude"],
        "cautions": cautions_by_post_id.get(row["id"], []),
        "photos": photos_by_post_id.get(row["id"], []),
    }


def placeholders(values):
    """SQLのIN句で使う値の数に合わせて疑問符を並べる。"""
    return ",".join("?" for _ in values)


def active_caution_order_sql():
    """注意種別を画面に表示する順番を決めるSQLを返す。"""
    return """
        CASE name
            WHEN '水たまり' THEN 1
            WHEN '危険' THEN 2
            WHEN '通行止め' THEN 3
        END
    """


def ensure_active_caution_types():
    """現在使用する注意種別がデータベースに存在するようにする。"""
    db = get_db()
    for caution_name in ACTIVE_CAUTION_NAMES:
        db.execute(
            "INSERT OR IGNORE INTO caution_types (name) VALUES (?)",
            (caution_name,),
        )
    db.commit()


def fetch_cautions_by_post_id(post_ids):
    """投稿IDごとに注意種別名をまとめて取得する。"""
    if not post_ids:
        return {}

    rows = (
        get_db()
        .execute(
            """
        SELECT post_cautions.post_id, caution_types.name
        FROM caution_types
        JOIN post_cautions
          ON caution_types.id = post_cautions.caution_type_id
        WHERE post_cautions.post_id IN ({post_id_placeholders})
        ORDER BY post_cautions.post_id, caution_types.id
        """.format(post_id_placeholders=placeholders(post_ids)),
            post_ids,
        )
        .fetchall()
    )

    cautions_by_post_id = {}
    for row in rows:
        cautions_by_post_id.setdefault(row["post_id"], []).append(row["name"])

    return cautions_by_post_id


def fetch_photos_by_post_id(post_ids):
    """投稿IDごとに写真のパスをまとめて取得する。"""
    if not post_ids:
        return {}

    rows = (
        get_db()
        .execute(
            """
        SELECT post_id, image_path
        FROM post_photos
        WHERE post_id IN ({post_id_placeholders})
        ORDER BY post_id, display_order, id
        """.format(post_id_placeholders=placeholders(post_ids)),
            post_ids,
        )
        .fetchall()
    )

    photos_by_post_id = {}
    for row in rows:
        photos_by_post_id.setdefault(row["post_id"], []).append(row["image_path"])

    return photos_by_post_id


def load_post(post_id):
    """指定されたIDの投稿をAPI用の辞書として読み込む。"""
    row = get_db().execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    if row is None:
        return None

    return posts_to_json([row])[0]


def find_existing_caution_ids(caution_ids):
    """指定された注意種別IDのうち、現在使用できるIDを取得する。"""
    ensure_active_caution_types()
    rows = (
        get_db()
        .execute(
            """
        SELECT id
        FROM caution_types
        WHERE id IN ({caution_id_placeholders})
          AND name IN ({active_caution_placeholders})
        """.format(
                caution_id_placeholders=placeholders(caution_ids),
                active_caution_placeholders=placeholders(ACTIVE_CAUTION_NAMES),
            ),
            [*caution_ids, *ACTIVE_CAUTION_NAMES],
        )
        .fetchall()
    )

    return {row["id"] for row in rows}


def validate_caution_ids(caution_type_ids):
    """フォームから受け取った注意種別IDが正しいか確認する。"""
    try:
        caution_ids = [int(caution_id) for caution_id in caution_type_ids]
    except ValueError:
        raise ValueError("caution_type_ids[] must be numbers") from None

    if find_existing_caution_ids(caution_ids) != set(caution_ids):
        raise ValueError("unknown caution_type_ids[]")

    return sorted(set(caution_ids))


def save_photos(photos):
    """アップロードされた写真を検証して保存し、保存先を返す。"""
    saved_photo_paths = []

    for photo in photos:
        if not photo or not photo.filename:
            continue
        if not allowed_file(photo.filename):
            raise ValueError("unsupported photo file type")
        saved_photo_paths.append(save_photo(photo))

    return saved_photo_paths


def insert_post(body, latitude, longitude, caution_ids, photo_paths):
    """投稿本体、注意種別、写真の情報をデータベースに保存する。"""
    db = get_db()
    posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor = db.execute(
        """
        INSERT INTO posts (body, posted_at, latitude, longitude)
        VALUES (?, ?, ?, ?)
        """,
        (body, posted_at, latitude, longitude),
    )
    post_id = cursor.lastrowid

    for caution_id in caution_ids:
        db.execute(
            """
            INSERT INTO post_cautions (post_id, caution_type_id)
            VALUES (?, ?)
            """,
            (post_id, caution_id),
        )

    for display_order, image_path in enumerate(photo_paths):
        db.execute(
            """
            INSERT INTO post_photos (post_id, image_path, display_order)
            VALUES (?, ?, ?)
            """,
            (post_id, image_path, display_order),
        )

    db.commit()
    return post_id


def parse_post_form():
    """投稿フォームの入力値を取得して検証する。"""
    body = request.form.get("body", "").strip()
    caution_type_ids = request.form.getlist("caution_type_ids[]")

    if not body:
        raise ValueError("body is required")

    if not caution_type_ids:
        raise ValueError("caution_type_ids[] is required")

    latitude = parse_float(request.form.get("latitude"), "latitude")
    longitude = parse_float(request.form.get("longitude"), "longitude")
    caution_ids = validate_caution_ids(caution_type_ids)
    photo_paths = save_photos(request.files.getlist("photos[]"))

    return body, latitude, longitude, caution_ids, photo_paths


def allowed_file(filename):
    """写真の拡張子がアップロード可能か確認する。"""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def save_photo(file_storage):
    """写真を重複しないファイル名でアップロード先に保存する。"""
    original_name = secure_filename(file_storage.filename)
    extension = Path(original_name).suffix.lower()
    filename = f"{uuid4().hex}{extension}"
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)
    file_storage.save(upload_folder / filename)
    return f"/static/uploads/{filename}"


def parse_float(value, field_name):
    """フォームの値を小数に変換し、失敗時は入力エラーにする。"""
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a number") from None


@bp.get("/caution-types")
def caution_types():
    """現在使用できる注意種別の一覧をJSONで返す。"""
    ensure_active_caution_types()
    rows = (
        get_db()
        .execute(
            """
            SELECT id, name
            FROM caution_types
            WHERE name IN ({active_caution_placeholders})
            ORDER BY {active_caution_order}
            """.format(
                active_caution_placeholders=placeholders(ACTIVE_CAUTION_NAMES),
                active_caution_order=active_caution_order_sql(),
            ),
            ACTIVE_CAUTION_NAMES,
        )
        .fetchall()
    )
    return jsonify([{"id": row["id"], "name": row["name"]} for row in rows])


@bp.get("/posts")
def posts():
    """すべての投稿を新しい順にJSONで返す。"""
    rows = (
        get_db()
        .execute("SELECT * FROM posts ORDER BY posted_at DESC, id DESC")
        .fetchall()
    )
    return jsonify(posts_to_json(rows))


@bp.get("/posts/<int:post_id>")
def post_detail(post_id):
    """指定された投稿をJSONで返し、存在しなければ404を返す。"""
    post = load_post(post_id)

    if post is None:
        return jsonify({"error": "post not found"}), 404

    return jsonify(post)


@bp.post("/posts")
def create_post():
    """投稿フォームを検証して新しい投稿を作成する。"""
    try:
        body, latitude, longitude, caution_ids, photo_paths = parse_post_form()
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    post_id = insert_post(body, latitude, longitude, caution_ids, photo_paths)
    return jsonify(load_post(post_id)), 201
