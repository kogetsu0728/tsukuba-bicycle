from flask import Blueprint, render_template

bp = Blueprint("pages", __name__)


@bp.get("/")
def map_page():
    """地図画面を表示する。"""
    return render_template("map.html")


@bp.get("/posts/new")
def post_new():
    """新しい投稿を作成する画面を表示する。"""
    return render_template("post_new.html")


@bp.get("/posts/<int:post_id>")
def post_detail(post_id):
    """指定された投稿の詳細画面を表示する。"""
    return render_template("post_detail.html", post_id=post_id)
