from io import BytesIO


def test_get_caution_types(client):
    response = client.get("/api/caution-types")

    assert response.status_code == 200
    assert response.get_json()[0] == {"id": 1, "name": "水たまり"}


def test_create_post(client):
    response = client.post(
        "/api/posts",
        data={
            "body": "水たまりがあります",
            "latitude": "36.083",
            "longitude": "140.110",
            "caution_type_ids[]": ["1", "4"],
        },
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["body"] == "水たまりがあります"
    assert data["latitude"] == 36.083
    assert data["longitude"] == 140.110
    assert data["cautions"] == ["水たまり", "段差"]
    assert data["photos"] == []


def test_get_posts(client):
    client.post(
        "/api/posts",
        data={
            "body": "段差があります",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["4"],
        },
    )

    response = client.get("/api/posts")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["body"] == "段差があります"
    assert data[0]["cautions"] == ["段差"]


def test_get_post_detail(client):
    create_response = client.post(
        "/api/posts",
        data={
            "body": "工事中です",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["3"],
        },
    )
    post_id = create_response.get_json()["id"]

    response = client.get(f"/api/posts/{post_id}")

    assert response.status_code == 200
    assert response.get_json()["body"] == "工事中です"


def test_get_missing_post_returns_404(client):
    response = client.get("/api/posts/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "post not found"}


def test_create_post_with_photo_saves_path(client):
    response = client.post(
        "/api/posts",
        data={
            "body": "滑りやすいです",
            "latitude": "36.08",
            "longitude": "140.11",
            "caution_type_ids[]": ["5"],
            "photos[]": (BytesIO(b"fake image"), "photo.png"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["photos"][0].startswith("/static/uploads/")
    assert data["photos"][0].endswith(".png")


def test_create_post_requires_body(client):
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
