from io import BytesIO


def test_get_caution_types(client):
    """注意種別一覧APIが既定の注意種別を返すことを確認する。"""
    response = client.get("/api/caution-types")

    assert response.status_code == 200
    assert response.get_json()[0] == {"id": 1, "name": "水たまり"}


def test_create_post(client):
    """投稿作成APIで本文、位置、注意種別を保存できることを確認する。"""
    response = client.post(
        "/api/posts",
        data={
            "body": "水たまりがあります",
            "latitude": "36.083",
            "longitude": "140.110",
            "caution_type_ids[]": ["1", "2"],
        },
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["body"] == "水たまりがあります"
    assert data["latitude"] == 36.083
    assert data["longitude"] == 140.110
    assert data["cautions"] == ["水たまり", "危険"]
    assert data["photos"] == []


def test_get_posts(client):
    """投稿一覧APIが作成済みの投稿を返すことを確認する。"""
    client.post(
        "/api/posts",
        data={
            "body": "危険です",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["2"],
        },
    )

    response = client.get("/api/posts")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["body"] == "危険です"
    assert data[0]["cautions"] == ["危険"]


def test_get_post_detail(client):
    """投稿詳細APIが指定された投稿を返すことを確認する。"""
    create_response = client.post(
        "/api/posts",
        data={
            "body": "通行止めです",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["3"],
        },
    )
    post_id = create_response.get_json()["id"]

    response = client.get(f"/api/posts/{post_id}")

    assert response.status_code == 200
    assert response.get_json()["body"] == "通行止めです"


def test_get_missing_post_returns_404(client):
    """存在しない投稿の詳細APIが404を返すことを確認する。"""
    response = client.get("/api/posts/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "post not found"}


def test_create_post_with_photo_saves_path(client):
    """写真付き投稿で保存した写真のパスが返ることを確認する。"""
    response = client.post(
        "/api/posts",
        data={
            "body": "危険です",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["2"],
            "photos[]": (BytesIO(b"fake image"), "photo.png"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["photos"][0].startswith("/static/uploads/")
    assert data["photos"][0].endswith(".png")


def test_create_post_requires_body(client):
    """本文が空の投稿を作成できないことを確認する。"""
    response = client.post(
        "/api/posts",
        data={
            "body": "",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["1"],
        },
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "body is required"}
