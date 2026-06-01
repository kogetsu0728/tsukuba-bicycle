def test_map_screen_loads_leaflet_layout(page, live_server):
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


def test_map_legend_filters_markers(page, live_server):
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
            "body": "工事中です",
            "latitude": "36.084",
            "longitude": "140.111",
            "caution_type_ids[]": "3",
        },
    )

    page.goto(live_server.url)
    page.locator(".caution-marker").first.wait_for()

    assert page.locator(".caution-marker").count() == 2
    assert page.locator(".caution-marker.caution-puddle").count() == 1
    assert page.locator(".caution-marker.caution-work").count() == 1

    page.get_by_role("button", name="水たまり").click()

    assert page.locator(".caution-marker").count() == 1
    assert page.locator(".caution-marker.caution-puddle").count() == 1
    assert page.locator(".caution-marker.caution-work").count() == 0

    page.get_by_role("button", name="水たまり").click()

    assert page.locator(".caution-marker").count() == 2
