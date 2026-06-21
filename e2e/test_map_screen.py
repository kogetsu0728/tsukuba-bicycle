def test_map_screen_loads_leaflet_layout(page, live_server):
    """地図画面でLeafletのレイアウトが正しく読み込まれることを確認する。"""
    page.goto(live_server.url)

    page.locator(".leaflet-tile").first.wait_for()

    tile_position = page.locator(".leaflet-tile").first.evaluate(
        "element => getComputedStyle(element).position"
    )
    pane_position = page.locator(".leaflet-tile-pane").evaluate(
        "element => getComputedStyle(element).position"
    )

    assert tile_position == "absolute"
    assert pane_position == "absolute"


def test_current_location_shows_error_without_geolocation(page, live_server):
    """Geolocation APIが使えない場合にエラーを表示することを確認する。"""
    page.add_init_script(
        """
        Object.defineProperty(navigator, "geolocation", {
          configurable: true,
          value: undefined,
        });
        """
    )
    page.goto(live_server.url)

    page.get_by_role("button", name="現在地に戻る").click()

    assert page.locator("#map-message").inner_text() == "現在地を取得できませんでした。"


def test_map_legend_filters_markers(page, live_server):
    """凡例を押すと対応する注意種別のピンだけが表示されることを確認する。"""
    page.request.post(
        f"{live_server.url}/api/posts",
        form={
            "body": "水たまりがあります",
            "latitude": "36.083",
            "longitude": "140.110",
            "caution_type_ids[]": "1",
        },
    )
    page.request.post(
        f"{live_server.url}/api/posts",
        form={
            "body": "危険です",
            "latitude": "36.084",
            "longitude": "140.111",
            "caution_type_ids[]": "2",
        },
    )

    page.goto(live_server.url)
    page.locator(".caution-marker").first.wait_for()

    assert page.locator(".caution-marker").count() == 2
    assert page.locator(".caution-marker.caution-puddle").count() == 1
    assert page.locator(".caution-marker.caution-danger").count() == 1

    page.get_by_role("button", name="水たまり").click()

    assert page.locator(".caution-marker").count() == 1
    assert page.locator(".caution-marker.caution-puddle").count() == 1
    assert page.locator(".caution-marker.caution-danger").count() == 0

    page.get_by_role("button", name="水たまり").click()

    assert page.locator(".caution-marker").count() == 2


def test_map_marker_uses_highest_caution_color(page, live_server):
    """複数の注意種別があるピンで優先度の高い色が使われることを確認する。"""
    page.goto(live_server.url)
    page.evaluate(
        """
        async () => {
          const createPost = async (body, latitude, longitude, cautionIds) => {
            const formData = new FormData();
            formData.set("body", body);
            formData.set("latitude", latitude);
            formData.set("longitude", longitude);
            cautionIds.forEach((id) => {
              formData.append("caution_type_ids[]", id);
            });
            await fetch("/api/posts", {
              method: "POST",
              body: formData,
            });
          };

          await createPost("水たまりで危険です", "36.083", "140.110", ["1", "2"]);
          await createPost("通行止めもあります", "36.084", "140.111", ["1", "2", "3"]);
        }
        """,
    )

    page.reload()
    page.locator(".caution-marker").first.wait_for()

    assert page.locator(".caution-marker").count() == 2
    assert page.locator(".caution-marker.caution-puddle").count() == 0
    assert page.locator(".caution-marker.caution-danger").count() == 1
    assert page.locator(".caution-marker.caution-closed").count() == 1
