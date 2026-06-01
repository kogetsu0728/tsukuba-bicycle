def test_post_flow(page, live_server):
    page.goto(live_server.url)
    page.get_by_role("link", name="投稿", exact=True).click()

    page.get_by_label("本文").fill("水たまりがあります")
    page.get_by_label("水たまり").check()
    page.get_by_role("button", name="固定座標を使う").click()
    page.get_by_role("button", name="投稿する").click()

    page.get_by_text("水たまりがあります").wait_for()
    assert page.get_by_text("水たまり", exact=True).is_visible()

    page.get_by_role("link", name="地図", exact=True).click()
    page.locator(".caution-marker.caution-puddle").wait_for()
