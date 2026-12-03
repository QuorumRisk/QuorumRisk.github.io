"""Capturas antes (izquierda) y después (derecha) en docs/design/evidence/."""
import io

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

import harness as H

OUT = H.NEW_DIR / "docs" / "design" / "evidence"
GAP, BAR, MAX_H = 24, 40, 9000


def shot(page, url):
    H.goto(page, url)
    page.mouse.move(0, 0)
    return Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")


def pair(a, b, scale, name):
    a, b = (i.crop((0, 0, i.width, min(i.height, MAX_H))) for i in (a, b))
    a, b = (i.resize((round(i.width * scale), round(i.height * scale)), Image.LANCZOS) for i in (a, b))
    sheet = Image.new("RGB", (a.width + b.width + GAP, max(a.height, b.height) + BAR), "#8b94a3")
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 14), "ANTES  (ff20288)", fill="#ffffff")
    draw.text((a.width + GAP + 10, 14), "DESPUES", fill="#ffffff")
    sheet.paste(a, (0, BAR))
    sheet.paste(b, (a.width + GAP, BAR))
    sheet.save(OUT / f"{name}.webp", quality=62, method=6)


OUT.mkdir(parents=True, exist_ok=True)
base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)
    for width, height, scale in ((1440, 900, .5), (390, 844, .75)):
        _, before = H.new_page(browser, width, height, reduced_motion="reduce")
        _, after = H.new_page(browser, width, height, reduced_motion="reduce")
        for name, path in H.PAGES:
            pair(shot(before, base + path), shot(after, new + path), scale, f"{name}-{width}")
            print(name, width)

    _, page = H.new_page(browser, 1440, 900)
    H.goto(page, new + "/")
    box = page.locator(".hero .button").first.bounding_box()
    union = page.locator(".hero .button").last.bounding_box()
    clip = {"x": box["x"] - 24, "y": box["y"] - 24, "width": union["x"] + union["width"] - box["x"] + 48, "height": box["height"] + 64}
    states = []
    for action in ("reposo", "hover", "foco"):
        if action == "hover":
            page.locator(".hero .button").first.hover()
        if action == "foco":
            page.mouse.move(0, 0)
            page.locator(".hero .button").first.focus()
            page.keyboard.press("Tab")
            page.keyboard.press("Shift+Tab")
        page.wait_for_timeout(500)
        states.append((action, Image.open(io.BytesIO(page.screenshot(clip=clip))).convert("RGB")))
    sheet = Image.new("RGB", (states[0][1].width + 110, sum(s.height for _, s in states)), "#ffffff")
    draw, y = ImageDraw.Draw(sheet), 0
    for label, image in states:
        draw.text((16, y + image.height // 2 - 6), label.upper(), fill="#13283b")
        sheet.paste(image, (110, y))
        y += image.height
    sheet.save(OUT / "estados-botones.webp", quality=86, method=6)
    browser.close()
