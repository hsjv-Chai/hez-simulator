"""Check visible frames after touch/resize in the stand-alone picker. No use of a live inbox."""
import argparse
import io
import json
import re
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
COVERAGE = json.loads((ROOT / "lib/coverage.json").read_text(encoding="utf-8"))
PORTRAIT = dict(width=390, height=844)


def visible_frame(page, canvas, case):
    """Count non-sky pixels in the actual composite, away from the pin and controls."""
    for _ in range(6):
        page.evaluate("new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))")
        box = canvas.bounding_box()
        cx = int(box["x"] + box["width"] / 2)
        cy = int(box["y"] + box["height"] / 2)
        image = Image.open(io.BytesIO(page.screenshot(animations="disabled"))).convert("RGB")
        colors = image.crop((cx - 114, cy - 44, cx + 114, cy + 44)).getcolors(228 * 88)
        main_color = max(count for count, _ in colors) / (228 * 88)
        # An empty canvas can still have an antialiased pin and a valid hit test.
        if main_color < 0.86:
            return
        page.wait_for_timeout(120)
    raise AssertionError(f"{case}: missing scene ({main_color:.1%} single color)")


def check_joystick(page, canvas):
    pad = page.locator(".loc-joystick")
    expect(pad).to_be_visible()
    box = pad.bounding_box()
    cx, cy = box["x"] + box["width"]/2, box["y"] + box["height"]/2
    label = page.locator(".loc-label").inner_text()
    pin = page.locator(".loc-stage .pin-target")
    # A held direction moves the camera even without another pointermove.
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx+box["width"]*.4, cy)
    page.wait_for_function("""() => parseFloat(document.querySelector('.loc-stage .pin-target').style.left)<48""",
                           timeout=4000)
    page.mouse.up()
    assert pad.locator("b").evaluate("e=>!e.style.transform")
    pos = pin.get_attribute("style")
    page.wait_for_timeout(150)
    assert pos == pin.get_attribute("style")
    assert label == page.locator(".loc-label").inner_text()
    if page.context.browser.browser_type.name != "chromium":
        return
    # Dispatch independent touch IDs, including non-primary touches. The
    # canvas must turn without pinching against the pad or moving the marker.
    cdp = page.context.new_cdp_session(page)
    view = canvas.bounding_box()
    x, y = view["x"] + view["width"]*.55, view["y"] + view["height"]*.45
    def send(event, *points):
        cdp.send("Input.dispatchTouchEvent", dict(type="touch"+event,
                 touchPoints=[dict(id=i, x=a, y=b) for i,a,b in points]))
    try:
        left, right = (1,cx,cy-14), (2,x,y)
        compass = page.locator(".north svg")
        angle = compass.get_attribute("style")
        send("Start", left)
        send("Start", left, right)
        send("Move", left, (2,x+38,y+17))
        page.wait_for_timeout(145)
        assert angle != compass.get_attribute("style")
        assert pad.get_attribute("data-held") == "true"
        send("End")
        assert pad.get_attribute("data-held") is None
        assert label == page.locator(".loc-label").inner_text()
        # A stationary second touch is also part of navigation, never a tap.
        send("Start", right)
        send("Start", right, left)
        send("End")
        assert label == page.locator(".loc-label").inner_text()
        send("Start", left)
        send("Cancel")
        assert pad.get_attribute("data-held") is None
        assert pad.locator("b").evaluate("e=>!e.style.transform")
    finally:
        cdp.detach()


def run(browser, pages=False):
    errors, requests = [], []
    page = browser.new_page(
        viewport=PORTRAIT, has_touch=True, is_mobile=True, locale="zh-CN",
        reduced_motion="reduce", device_scale_factor=1,
    )
    page.on("pageerror", lambda err: errors.append(str(err)))
    gate = "https://loughshinny102.github.io/HZ2-Binjiang/contribute/"
    resources = []
    def respond(route):
        req = route.request
        if pages and req.method == "GET" and req.url == gate:
            return route.fulfill(body=(ROOT / "dist/pages/index.html").read_bytes(),
                                 content_type="text/html; charset=utf-8")
        if pages and req.method == "GET" and req.url.startswith(gate):
            rel = req.url[len(gate):]
            if re.fullmatch(r"picker/(outside|inside)-[a-f0-9]{12}\.dat", rel):
                resources.append(rel)
                return route.fulfill(body=(ROOT / "dist/pages" / rel).read_bytes(),
                                     content_type="application/octet-stream")
        requests.append((req.method, req.url))
        return route.abort()
    page.route(re.compile("^https?://"), respond)
    page.goto(gate if pages else (ROOT / "dist/index.html").as_uri() + "?locate=1")
    expect(page.locator(".drop")).to_be_visible()
    expect(page.locator(".subject-map")).to_have_count(0)
    photos = page.locator("#photos")
    files = []
    for i in range(4):
        buf = io.BytesIO()
        Image.new("RGB", (220, 212), (25, 40+i*42, 170)).save(buf, format="JPEG")
        files.append(dict(name=f"{i}.jpg", mimeType="image/jpeg", buffer=buf.getvalue()))
    photos.set_input_files(files[:1])
    expect(page.locator(".photo .image")).to_be_enabled()
    overview = page.locator(".subject-map")
    overview.locator("img").evaluate("el => el.decode()")
    canvas = page.locator("canvas.campus-model[data-renderer]")

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def point(x, y):
        west, south, east, north = COVERAGE["extent"]
        box = overview.bounding_box()
        overview.tap(position=dict(x=(x-west) * box["width"] / (east-west),
                                   y=(north-y) * box["height"] / (north-south)))
        canvas.wait_for()

    def confirm():
        button("确认位置").tap()
        page.locator(".loc-dialog").wait_for(state="detached")

    assert not resources, resources
    point(171, 110)
    check_joystick(page, canvas)
    button("俯视图").tap()
    expect(page.locator(".loc-joystick")).to_have_count(0)
    button("关闭选点").tap()
    print("Movement pad, stop and return to plan OK")
    for room in COVERAGE["rooms"]:
        title = room["label"]
        if room["floor"] not in title:
            title = room["floor"] + " " + title
        point(*room["center"][:2])
        button(title).tap()
        canvas.wait_for()
        expect(page.locator(".loc-joystick")).to_be_visible()
        expect(button("确认位置")).to_be_disabled()
        canvas.tap()
        expect(button("确认位置")).to_be_enabled()
        expect(page.locator("#other-place")).to_have_value("")
        expect(page.locator("#place-hint")).to_contain_text("门牌号")
        visible_frame(page, canvas, room["id"] + " after tap")
        if room["id"] == "zhongyun-class2":
            # A turn in place leaves the same physical point selected. It
            # moves on screen, unlike an orbit with the pin at its centre.
            current = page.locator(".loc-label").inner_text()
            box = canvas.bounding_box()
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.move(cx + 44, cy + 18, steps=6)
            page.mouse.up()
            page.wait_for_function("""() => {
                const pin = document.querySelector('.loc-stage .pin-target')
                return !pin.hidden && parseFloat(pin.style.left)<47 && parseFloat(pin.style.top)<49
            }""")
            visible_frame(page, canvas, "in-place look")
            if page.locator(".loc-label").inner_text() != current:
                raise AssertionError("a drag must not replace the selected point")
            button("回到标记").tap()
            page.wait_for_function("""() => {
                const pin = document.querySelector('.loc-stage .pin-target')
                return !pin.hidden && Math.abs(parseFloat(pin.style.left)-50)<.1
            }""")
            for size in [dict(width=720, height=360), PORTRAIT]:
                page.set_viewport_size(size)
                visible_frame(page, canvas, room["id"] + " resize")
                expect(button("确认位置")).to_be_enabled()
        confirm()
        expect(page.locator(".picked-info")).to_contain_text(title)
        expect(page.locator(".thanks")).to_have_count(0)
        if room["id"] == "zhongyun-class2":
            page.locator(".picked-info").tap()
            canvas.wait_for()
            page.locator("#other-place").fill("203 室 · 后门")
            confirm()
            expect(page.locator(".picked-info")).to_contain_text(title)
            expect(page.locator(".picked-info")).to_contain_text("203 室 · 后门")
            page.locator(".picked-info").tap()
            canvas.wait_for()
            expect(page.locator("#other-place")).to_have_value("203 室 · 后门")
            page.locator("#other-place").fill("")
            confirm()
            expect(page.locator(".picked-info")).to_contain_text(title)
            expect(page.locator(".picked-info")).not_to_contain_text("203 室")
        print(room["id"], "OK")

    point(102.74, 110.36)
    expect(button("恢复全貌")).to_be_visible()
    canvas.tap()
    expect(page.locator(".loc-label")).to_contain_text("看台后南北通道")
    visible_frame(page, canvas, "passage")
    confirm()
    point(-232, 275)
    expect(page.locator("#place-hint")).to_contain_text("未建模")
    expect(page.locator("#other-place")).to_have_attribute("placeholder", "具体位置（选填）")
    expect(button("确认位置")).to_be_enabled()
    page.locator("#other-place").fill("   ")
    expect(button("确认位置")).to_be_enabled()
    confirm()
    expect(page.locator(".picked-info")).to_contain_text("校园场地")
    page.locator(".picked-info").tap()
    canvas.wait_for()
    expect(page.locator("#other-place")).to_have_value("")
    page.locator("#other-place").fill("西侧新走廊")
    confirm()
    expect(page.locator(".picked-info")).to_contain_text("西侧新走廊")
    expect(page.locator(".thanks")).to_have_count(0)
    # Corner pins turn inward while their tip stays at the original XY.
    tip = overview.locator(".pin-target")
    left, top = tip.evaluate("el => [parseFloat(el.style.left),parseFloat(el.style.top)]")
    if abs(left - 100 * 17 / 540) > 0.5 or abs(top - 100 * 6 / 300) > 0.5:
        raise AssertionError(("shifted point", left, top))
    head, plan = tip.locator("i").bounding_box(), overview.bounding_box()
    if head["y"] < plan["y"] or head["x"] < plan["x"]:
        raise AssertionError("clipped marker at north-west corner")
    photos.set_input_files(files[1:])
    row = page.locator(".photo .image")
    expect(row).to_have_count(4)
    expect(row.nth(1)).to_have_attribute("aria-pressed", "true")
    button("多选").tap()
    row.nth(3).tap()
    point(110, 111)
    button("对照照片").tap()
    button("下一张").tap()
    button("返回选点").tap()
    page.locator(".choose-target").tap()
    expect(row.nth(2)).to_have_attribute("aria-pressed", "true")
    expect(row.first).to_contain_text("西侧新走廊")
    expect(row.nth(1)).to_contain_text("西看台")
    expect(row.nth(3)).to_contain_text("西看台")
    expect(button("还需标记 1 张")).to_be_disabled()
    button("同上一张").tap()
    expect(button("提交照片")).to_be_disabled()
    page.locator("#attest").check()
    expect(button("提交照片")).to_be_enabled()
    button("多选").tap()
    button("全选").tap()
    expect(page.locator(".photo [aria-pressed=true]")).to_have_count(4)
    button("清空选择").tap()
    expect(overview).to_have_count(0)
    button("取消多选").tap()
    button("移除第 3 张").tap()
    expect(row).to_have_count(3)
    expect(row.last).to_contain_text("西看台")
    expect(page.locator("#attest")).not_to_be_checked()
    if pages:
        assert len(resources) == 2 and "/outside-" in resources[0] and "/inside-" in resources[1], resources
        print("Both deferred packs loaded once, no per-room requests")
    if requests or errors:
        raise AssertionError((requests, errors))
    print("Passage, manual, individual and shared locations OK. No network access.")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--browser", choices=("chromium", "webkit", "edge"), default="webkit")
    args.add_argument("--pages", action="store_true")
    opts = args.parse_args()
    engine = opts.browser
    with sync_playwright() as pw:
        instance = (pw.chromium.launch(channel="msedge") if engine == "edge"
                    else getattr(pw, engine).launch())
        try:
            run(instance, opts.pages)
        finally:
            instance.close()
