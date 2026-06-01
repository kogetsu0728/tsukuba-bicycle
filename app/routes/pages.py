from flask import Blueprint, render_template

bp = Blueprint("pages", __name__)


@bp.get("/")
def map_page():
    return render_template("map.html")


@bp.get("/posts/new")
def post_new():
    return render_template("post_new.html")


@bp.get("/posts")
def posts():
    return render_template("posts.html")


@bp.get("/posts/<int:post_id>")
def post_detail(post_id):
    return render_template("post_detail.html", post_id=post_id)
