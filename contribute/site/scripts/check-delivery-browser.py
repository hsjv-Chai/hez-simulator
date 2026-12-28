"""In-memory browser test. No network forwarding, live accounts or actual photos."""
import argparse
import hashlib
import io
import re
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FORM = (ROOT / "dist/index.html").read_bytes()
CONFIG = (ROOT / "lib/intake.ts").read_text(encoding="utf-8")
API = re.search(r"export const INBOX = '(https://[^']+)'", CONFIG)[1] + "/api/"
OLD = re.search(r"export const SITE = '(https://[^']+)'", CONFIG)[1] + "/api/"
ORIGIN = "https://campus-qa.test"
CODE = "1EST" + "TEST" * 5
PROGRESS = dict(id="TEST" * 3, count=9, stage="pending", created=1770000000000,
                updated=1770000000000, timeline=[])


def cards():
    for i in range(9):
        buf = io.BytesIO()
        Image.new("RGB", (360 + 2 * i, 256), (36, 40 + i * 20, 180)).save(buf, "JPEG")
        yield dict(name=f"card-{i}.jpg", mimeType="image/jpeg", buffer=buf.getvalue())


def run(browser):
    print("Testing", browser.browser_type.name)
    ctx = browser.new_context(viewport=dict(width=390, height=844), locale="zh-CN",
                              has_touch=True, is_mobile=True, reduced_motion="reduce",
                              service_workers="block")
    errors, requests, starts, slots, documents = [], [], [], [], []
    cors = {"Access-Control-Allow-Origin": ORIGIN, "Access-Control-Allow-Methods": "POST",
            "Access-Control-Allow-Headers": "Content-Type, X-Campus-Client, X-Campus-Receipt, X-Campus-Index, X-Campus-Part"}

    def respond(route):
        req = route.request
        if req.url in (ORIGIN + "/", ORIGIN + "/?progress=1"):
            documents.append(req.url)
            return route.fulfill(body=FORM, content_type="text/html; charset=utf-8")
        if req.url.startswith(OLD):
            if req.method == "OPTIONS":
                return route.fulfill(status=204, headers=cors)
            where = req.url[len(OLD):]
            if where not in ("status", "withdraw") or req.post_data_json != {"receipt": "TEST" * 6}:
                errors.append(("new data sent to former host", where))
                return route.abort()
            requests.append("old/" + where)
            return route.fulfill(json=dict(removed=True) if where == "withdraw" else PROGRESS, headers=cors)
        if not req.url.startswith(API):
            errors.append(("unexpected request", urlsplit(req.url).path))
            return route.abort()
        if req.method == "OPTIONS":
            return route.fulfill(status=204, headers=cors)
        action = req.url[len(API):]
        requests.append(action)
        headers = req.all_headers()
        if req.method != "POST" or headers.get("x-campus-client") != "web" or "cookie" in headers:
            errors.append(("unexpected method, client or cookie", action))
            return route.abort()
        if action == "start":
            starts.append(req.post_data_json)
            if len(starts) == 1:
                return route.abort()
            return route.fulfill(json=dict(receipt=CODE, id=PROGRESS["id"]), status=201, headers=cors)
        if action == "photo":
            index = int(headers["x-campus-index"])
            slots.append(index)
            meta = starts[-1]["manifest"][index]
            body = req.post_data_buffer
            if headers["x-campus-receipt"] != CODE or headers["content-type"] != "image/jpeg":
                errors.append(("wrong receipt or content type", index))
            # Playwright WebKit may omit XHR Blob bodies from the interception API.
            # The ordered dimensions below still identify every card in that engine.
            if body is None:
                if browser.browser_type.name != "webkit":
                    errors.append(("missing file", index))
            elif len(body) != meta["bytes"] or hashlib.sha256(body).hexdigest() != meta["sha"]:
                errors.append(("wrong file", index))
            if slots == [0, 1]:
                return route.abort()
            return route.fulfill(json=dict(received=index), headers=cors)
        if action in ("finish", "status", "withdraw") and req.post_data_json == {"receipt": CODE}:
            return route.fulfill(json=dict(removed=True) if action == "withdraw" else PROGRESS,
                                 headers=cors)
        errors.append(("unexpected action", action))
        return route.abort()

    # All HTTP requests are fulfilled by the fixture or aborted, including retries.
    ctx.route(re.compile(r"^https?://"), respond)
    page = ctx.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_default_timeout(17000)
    page.goto(ORIGIN + "/")
    expect(page.locator(".drop")).to_be_visible()
    expect(page.locator(".subject-map")).to_have_count(0)
    with page.expect_file_chooser() as picker:
        page.locator(".drop").tap()
    assert picker.value.is_multiple()
    picker.value.set_files(list(cards()))
    row = page.locator(".photo .image")
    try:
        expect(row).to_have_count(9, timeout=14000)
    except AssertionError:
        print("Local preparation", page.locator("body").inner_text()[:300], errors)
        raise
    expect(row.first).to_be_enabled(timeout=10000)

    def tap(name):
        page.get_by_role("button", name=name, exact=True).tap()

    def mark(x, y, other=None):
        plan = page.locator(".subject-map")
        plan.locator("img").evaluate("e => e.decode()")
        box = plan.bounding_box()
        plan.tap(position=dict(x=(x+249)*box["width"]/540, y=(281-y)*box["height"]/300))
        if other:
            page.locator("#other-place").fill(other)
        page.locator(".choose-target").tap()
        page.locator(".loc-dialog").wait_for(state="detached")

    tap("多选")
    tap("全选")
    mark(110, 111)
    row.nth(2).tap()
    mark(-232, 275, "西侧走廊")
    page.locator("#attest").check()
    assert not requests and not errors, (requests, errors)
    tap("提交照片")
    expect(page.get_by_role("alert")).to_contain_text("保留本页")
    expect(row).to_have_count(9)
    expect(row.nth(2)).to_contain_text("西侧走廊")
    expect(page.locator(".done")).to_have_count(0)
    tap("提交照片")
    page.get_by_role("button", name="继续上传").wait_for()
    expect(row.first).to_be_disabled()
    expect(page.locator(".done")).to_have_count(0)
    tap("继续上传")
    expect(page.locator(".done code")).to_have_count(1)
    expect(page.locator(".thanks")).to_have_text("感谢你的照片！让我们一起构建记忆中的二中吧！")
    assert documents == [ORIGIN + "/"]
    assert len(starts) == 2 and starts[0] == starts[1]
    data = starts[0]
    assert data["details"]["taken"] == "近期照片"
    assert data["details"]["permit"] == "model"
    assert len(data["manifest"]) == 9 and len({f["sha"] for f in data["manifest"]}) == 9
    first = data["manifest"][0]["location"]
    assert first["place"] == "stand"
    for i, item in enumerate(data["manifest"]):
        assert (item["w"], item["h"]) == (360 + 2 * i, 256)
        loc = item["location"]
        if i == 2:
            assert loc["target"]["kind"] == "manual" and loc["other"] == "西侧走廊"
        else:
            assert loc == first
    assert slots == [0, 1] + list(range(1, 9)), slots
    assert requests == ["start", "start"] + ["photo"]*10 + ["finish"]
    code = page.locator(".done code").inner_text()
    assert code.replace("-", "") == CODE
    page.goto(ORIGIN + "/?progress=1")
    page.locator("#receipt").fill(code)
    tap("查询")
    tap("撤回这组投稿")
    tap("确认撤回")
    expect(page.locator("body")).to_contain_text("已撤回")
    assert requests[-2:] == ["status", "withdraw"]
    page.locator("#receipt").fill("test-test-test-test-test-test")
    tap("查询")
    tap("撤回这组投稿")
    tap("确认撤回")
    expect(page.locator("body")).to_contain_text("已撤回")
    assert requests[-2:] == ["old/status", "old/withdraw"]
    assert not errors, errors
    ctx.close()
    print("PASS: photo-first, nine locations, failed start, resume, new/legacy receipt isolation, status and withdrawal")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=("chromium", "webkit", "edge"), default="webkit")
    engine = parser.parse_args().browser
    with sync_playwright() as pw:
        browser = (pw.chromium.launch(channel="msedge") if engine == "edge"
                   else getattr(pw, engine).launch())
        try:
            run(browser)
        finally:
            browser.close()
