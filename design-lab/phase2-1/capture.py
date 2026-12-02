from pathlib import Path
from os import environ
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
out = root / "screenshots"
out.mkdir(exist_ok=True)
source = (root / "index.html").read_text(encoding="utf-8")
with sync_playwright() as p:
    options = {"executable_path": environ["CHROMIUM_PATH"]} if "CHROMIUM_PATH" in environ else {}
    browser = p.chromium.launch(**options)
    for accent in "abc":
        for width, height in [(1440, 900), (390, 844)]:
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            errors, requests = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda r: requests.append(r.url))
            page.set_content(source.replace('data-accent="b"', f'data-accent="{accent}"', 1))
            page.screenshot(path=str(out / f"{accent}-{width}.png"), full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.locator("h1").count() == 1 and page.locator("tbody tr").count() == 4
            assert not errors and not any(r.startswith("http") for r in requests)
            page.keyboard.press("Tab")
            assert page.locator(".skip").evaluate("(e) => e === document.activeElement")
            if width == 390:
                page.locator(".mobile-nav summary").focus()
                page.keyboard.press("Enter")
                assert page.locator(".mobile-nav").get_attribute("open") is not None
            print(accent, width, page.evaluate("document.documentElement.scrollHeight"), "PASS")
            page.close()
    browser.close()
