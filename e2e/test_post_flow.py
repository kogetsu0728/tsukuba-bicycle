def test_post_flow(page, live_server):
    """画面から投稿すると地図に新しいピンが表示されることを確認する。"""
    page.context.set_geolocation({"latitude": 36.083, "longitude": 140.110})
    page.context.grant_permissions(["geolocation"], origin=live_server.url)

    page.goto(live_server.url)
    page.get_by_role("link", name="投稿する", exact=True).click()

    page.get_by_label("本文").fill("水たまりがあります")
    page.get_by_label("水たまり").check()
    page.get_by_role("button", name="投稿する").click()

    page.locator(".caution-marker.caution-puddle").wait_for()
