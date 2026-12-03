"""Capturas y animaciones del laboratorio de la primera vista.

Requisitos: Python Playwright, Chrome o Chromium, Pillow y ffmpeg. Ninguna petición
sale a Internet: se reutiliza el arnés de docs/design/tests, que sirve Manrope
desde una copia local (QR_FONTS) y bloquea cualquier otro destino externo.

Uso, desde la raíz del repositorio:
    python3 design-lab/hero-dashboard/build.py
    QR_FONTS=/ruta/a/google-fonts/ofl CHROME=/usr/bin/google-chrome \
        python3 design-lab/hero-dashboard/capture.py
"""
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

LAB = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parents[1] / "docs" / "design" / "tests"))
import harness as H  # noqa: E402

OUT = LAB / "capturas"
OUT.mkdir(exist_ok=True)
CHROME = os.environ.get("CHROME")
VIDEO_DIR = os.environ.get("QR_VIDEO_DIR", "")
SLUGS = ["control", "a-instrumento", "b-escala", "c-motor", "d-agenda", "e-capas"]
NAMES = {"control": "Control publicado", "a-instrumento": "A. Instrumento", "b-escala": "B. Escala",
         "c-motor": "C. Motor", "d-agenda": "D. Agenda", "e-capas": "E. Capas"}
SETTLE = 4200  # la secuencia más larga (C) termina en 3,4 s


def launch(p):
    return p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]) if CHROME else H.launch(p)


def png(page, **kw):
    return Image.open(io.BytesIO(page.screenshot(**kw))).convert("RGB")


def module(page):
    return page.locator(".hero-grid > div:last-child")


def clip_of(page, pad=28):
    box = module(page).bounding_box()
    return {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad), "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad}


def interact(page, slug):
    """Deja cada opción en un estado de interacción representativo."""
    if slug == "a-instrumento":
        page.locator(".va-table tbody tr").nth(1).hover()
    elif slug == "b-escala":
        page.locator(".vb-rows li").nth(2).hover()
    elif slug == "c-motor":
        page.locator(".vc-table tbody tr").nth(1).hover()
    elif slug == "d-agenda":
        row = page.locator(".vd-table tbody tr").nth(1)
        box = row.bounding_box()
        page.mouse.move(box["x"] + box["width"] * .2, box["y"] + box["height"] / 2)
    elif slug == "e-capas":
        page.locator(".ve-tab").nth(2).click()
        box = page.locator(".ve-stack").bounding_box()
        page.mouse.move(box["x"] + box["width"] * .85, box["y"] + box["height"] * .25)
    else:
        page.locator(".priority-table tbody tr").nth(1).hover()
    page.wait_for_timeout(1300)


def stills(browser, base):
    sheet = []
    for slug in SLUGS:
        url = f"{base}/design-lab/hero-dashboard/{slug}/?captura"
        _, page = H.new_page(browser, 1440, 900)
        H.goto(page, url)
        page.wait_for_timeout(SETTLE)
        first = png(page)
        first.save(OUT / f"{slug}-1440.webp", quality=80, method=6)
        sheet.append(first)
        interact(page, slug)
        png(page, clip=clip_of(page)).save(OUT / f"{slug}-interaccion.webp", quality=82, method=6)
        assert not page.errors, (slug, page.errors)
        page.context.close()

        _, page = H.new_page(browser, 390, 844, device_scale_factor=2)
        H.goto(page, url)
        module(page).scroll_into_view_if_needed()
        page.wait_for_timeout(SETTLE)
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        hero = page.locator(".hero").bounding_box()
        full = png(page, full_page=True, clip={"x": 0, "y": 0, "width": 390, "height": hero["y"] + hero["height"]})
        full.save(OUT / f"{slug}-390.webp", quality=78, method=6)
        assert not page.errors, (slug, page.errors)
        page.context.close()
        print("capturas", slug)

    # hoja comparativa 3 x 2 de la primera vista
    scale, gap, bar = .42, 18, 34
    tiles = [i.resize((round(i.width * scale), round(i.height * scale)), Image.LANCZOS) for i in sheet]
    w, h = tiles[0].size
    canvas = Image.new("RGB", (3 * w + 4 * gap, 2 * (h + bar) + 3 * gap), "#e9ebf0")
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(H._font_file("manrope") or "", 15)
    except OSError:
        font = ImageFont.load_default()
    for k, (slug, tile) in enumerate(zip(SLUGS, tiles)):
        x = gap + (k % 3) * (w + gap)
        y = gap + (k // 3) * (h + bar + gap)
        draw.text((x + 2, y + 8), NAMES[slug], fill="#0c2037", font=font)
        canvas.paste(tile, (x, y + bar))
    canvas.save(OUT / "comparativa-1440.webp", quality=82, method=6)


SCRIPTS = {
    "a-instrumento": [("wait", 2000), ("path", [(.15, .2), (.5, .35), (.85, .55), (.6, .8), (.3, .62)]), ("wait", 600)],
    "b-escala": [("wait", 2300), ("hover", ".vb-rows li", 2), ("wait", 1100), ("hover", ".vb-rows li", 0), ("wait", 1100), ("leave",), ("wait", 600)],
    "c-motor": [("wait", 4000), ("click", ".vc-replay"), ("wait", 3800)],
    "d-agenda": [("wait", 600), ("path", [(.1, .45), (.8, .45), (.8, .62), (.2, .62), (.2, .78)]), ("wait", 600)],
    "e-capas": [("wait", 800), ("path", [(.2, .3), (.8, .2), (.7, .7)]), ("click", ".ve-tab", 2), ("wait", 1300), ("click", ".ve-tab", 1), ("wait", 1300), ("click", ".ve-tab", 0), ("wait", 1200)],
}


def films(browser, base):
    if not shutil.which("ffmpeg"):
        print("sin ffmpeg: no se generan animaciones")
        return
    for slug, steps in SCRIPTS.items():
        tmp = tempfile.mkdtemp()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=tmp, record_video_size={"width": 1440, "height": 900})
        ctx.route("**/*", H.route)
        page = ctx.new_page()
        page.goto(f"{base}/design-lab/hero-dashboard/{slug}/?captura", wait_until="load")
        clip = clip_of(page, pad=16)
        for step in steps:
            if step[0] == "wait":
                page.wait_for_timeout(step[1])
            elif step[0] == "path":
                for fx, fy in step[1]:
                    page.mouse.move(clip["x"] + clip["width"] * fx, clip["y"] + clip["height"] * fy, steps=28)
                    page.wait_for_timeout(250)
            elif step[0] == "hover":
                page.locator(step[1]).nth(step[2]).hover()
            elif step[0] == "click":
                page.locator(step[1]).nth(step[2] if len(step) > 2 else 0).click()
            elif step[0] == "leave":
                page.mouse.move(5, 5)
        video = page.video.path()
        ctx.close()
        crop = f"crop={int(clip['width'])}:{int(clip['height'])}:{int(clip['x'])}:{int(clip['y'])}"
        anim = OUT / f"{slug}-animacion.webp"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", f"{crop},fps=15,scale=600:-1:flags=lanczos",
                        "-c:v", "libwebp_anim", "-lossless", "0", "-q:v", "72", "-loop", "0", str(anim)], check=True)
        if VIDEO_DIR:  # copia en MP4 para revisarla fuera de GitHub
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", f"{crop},scale=trunc(iw/2)*2:trunc(ih/2)*2",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                            str(pathlib.Path(VIDEO_DIR) / f"{slug}.mp4")], check=True)
        shutil.rmtree(tmp, ignore_errors=True)
        print("animación", slug, f"{anim.stat().st_size // 1024} KB")


if __name__ == "__main__":
    base = H.serve(H.NEW_DIR)
    only = sys.argv[1:]  # "fotos" o "animaciones" para repetir solo una parte
    with sync_playwright() as p:
        browser = launch(p)
        if not only or "fotos" in only:
            stills(browser, base)
        if not only or "animaciones" in only:
            films(browser, base)
        browser.close()
    print("externas bloqueadas:", H.EXTERNAL)
