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
