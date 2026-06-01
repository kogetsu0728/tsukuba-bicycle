from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, request
from werkzeug.utils import secure_filename

from app.db import get_db

bp = Blueprint("api", __name__, url_prefix="/api")

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def row_to_post(row):
    db = get_db()
    caution_rows = db.execute(
        """
        SELECT caution_types.name
        FROM caution_types
        JOIN post_cautions
          ON caution_types.id = post_cautions.caution_type_id
        WHERE post_cautions.post_id = ?
        ORDER BY caution_types.id
        """,
        (row["id"],),
    ).fetchall()
    photo_rows = db.execute(
        """
        SELECT image_path
        FROM post_photos
        WHERE post_id = ?
        ORDER BY display_order, id
        """,
        (row["id"],),
    ).fetchall()

    return {
        "id": row["id"],
        "body": row["body"],
        "posted_at": row["posted_at"],
        "latitude": row["latitude"],
        "longitude": row["longitude"],
        "cautions": [caution["name"] for caution in caution_rows],
        "photos": [photo["image_path"] for photo in photo_rows],
    }


def allowed_file(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def save_photo(file_storage):
    original_name = secure_filename(file_storage.filename)
    extension = Path(original_name).suffix.lower()
    filename = f"{uuid4().hex}{extension}"
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)
    file_storage.save(upload_folder / filename)
    return f"/static/uploads/{filename}"


def parse_float(value, field_name):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a number") from None


@bp.get("/caution-types")
def caution_types():
    rows = get_db().execute("SELECT id, name FROM caution_types ORDER BY id").fetchall()
    return jsonify([{"id": row["id"], "name": row["name"]} for row in rows])


@bp.get("/posts")
def posts():
    rows = (
        get_db()
        .execute("SELECT * FROM posts ORDER BY posted_at DESC, id DESC")
        .fetchall()
    )
    return jsonify([row_to_post(row) for row in rows])


@bp.get("/posts/<int:post_id>")
def post_detail(post_id):
    row = get_db().execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    if row is None:
        return jsonify({"error": "post not found"}), 404

    return jsonify(row_to_post(row))


@bp.post("/posts")
def create_post():
    body = request.form.get("body", "").strip()
    caution_type_ids = request.form.getlist("caution_type_ids[]")
    photos = request.files.getlist("photos[]")

    if not body:
        return jsonify({"error": "body is required"}), 400

    if not caution_type_ids:
        return jsonify({"error": "caution_type_ids[] is required"}), 400

    try:
        latitude = parse_float(request.form.get("latitude"), "latitude")
        longitude = parse_float(request.form.get("longitude"), "longitude")
        caution_ids = [int(caution_id) for caution_id in caution_type_ids]
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    db = get_db()
    existing_cautions = db.execute(
        f"""
        SELECT id
        FROM caution_types
        WHERE id IN ({",".join("?" for _ in caution_ids)})
        """,
        caution_ids,
    ).fetchall()
    existing_caution_ids = {row["id"] for row in existing_cautions}

    if existing_caution_ids != set(caution_ids):
        return jsonify({"error": "unknown caution_type_ids[]"}), 400

    saved_photo_paths = []
    for photo in photos:
        if not photo or not photo.filename:
            continue
        if not allowed_file(photo.filename):
            return jsonify({"error": "unsupported photo file type"}), 400
        saved_photo_paths.append(save_photo(photo))

    posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor = db.execute(
        """
        INSERT INTO posts (body, posted_at, latitude, longitude)
        VALUES (?, ?, ?, ?)
        """,
        (body, posted_at, latitude, longitude),
    )
    post_id = cursor.lastrowid

    for caution_id in sorted(set(caution_ids)):
        db.execute(
            """
            INSERT INTO post_cautions (post_id, caution_type_id)
            VALUES (?, ?)
            """,
            (post_id, caution_id),
        )

    for display_order, image_path in enumerate(saved_photo_paths):
        db.execute(
            """
            INSERT INTO post_photos (post_id, image_path, display_order)
            VALUES (?, ?, ?)
            """,
            (post_id, image_path, display_order),
        )

    db.commit()

    row = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    return jsonify(row_to_post(row)), 201
