"""Comprobaciones básicas de las seis opciones del laboratorio.

Para cada opción y a 1440, 390 y 360 px: errores de JavaScript, desbordamiento
horizontal, que el módulo conserve exactamente los tres campos y los cuatro
registros, estado final con movimiento reducido, foco visible en los controles
y contraste de los textos del módulo sobre su fondo real (muestreado de la captura).
No es una auditoría WCAG: es un control de regresión para comparar opciones.

Uso: igual que capture.py (QR_FONTS y CHROME).
"""
import io
import os
import pathlib
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

LAB = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parents[1] / "docs" / "design" / "tests"))
import harness as H  # noqa: E402

CHROME = os.environ.get("CHROME")
SLUGS = ["control", "a-instrumento", "b-escala", "c-motor", "d-agenda", "e-capas"]
RECORDS = [("CLI-0001", "92 %", "Cobrar hoy"), ("CLI-0002", "71 %", "Llamar esta semana"),
           ("CLI-0003", "45 %", "Ofrecer acuerdo de pago"), ("CLI-0004", "9 %", "Mensaje automático")]
FIELDS = ["Cliente", "Probabilidad de pago", "Qué hacer"]


def lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb[:3])
    return .2126 * r + .7152 * g + .0722 * b


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


TEXTS_JS = """
(sel) => {
  const root = document.querySelector(sel);
  const out = [];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (!node.textContent.trim() || el.closest('.lab-sr')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
    const range = document.createRange(); range.selectNodeContents(node);
    const r = range.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    if (!hit || !el.contains(hit)) continue; // texto recortado o tapado: no se ve
    const m = cs.color.match(/[\\d.]+/g).map(Number);
    out.push({text: node.textContent.trim(), color: m.slice(0, 3), size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight),
              x: r.left, y: r.top, w: r.width, h: r.height});
  }
  return out;
}
"""


def contrast(page, results, slug):
    """Compara el color del texto con el fondo real, tomado de la captura justo a la izquierda de cada texto."""
    module = ".hero-grid > div:last-child"
    shot = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    worst = None
    for t in page.evaluate(TEXTS_JS, module):
        clamp = lambda x, y: (min(shot.width - 1, max(0, int(x))), min(shot.height - 1, max(0, int(y))))
        points = [(t["x"] - 3, t["y"] + t["h"] / 2), (t["x"] + t["w"] / 2, t["y"] - 2), (t["x"] + t["w"] / 2, t["y"] + t["h"] + 1)]
        samples = sorted((shot.getpixel(clamp(*pt)) for pt in points), key=lum)
        bg = samples[1]  # mediana: descarta un punto que caiga sobre un glifo vecino
        r = ratio(t["color"], bg)
        large = t["size"] >= 24 or (t["size"] >= 18.66 and t["weight"] >= 700)
        need = 3 if large else 4.5
        if worst is None or r - need < worst[0] - worst[1]:
            worst = (r, need, t["text"][:28])
    ok = worst[0] >= worst[1]
    results.append(("PASS " if ok else "FAIL ") + f"{slug} 1440 contraste mínimo {worst[0]:.2f}:1 (requiere {worst[1]}) en «{worst[2]}»")


def main():
    base = H.serve(H.NEW_DIR)
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]) if CHROME else H.launch(p)
        for slug in SLUGS:
            url = f"{base}/design-lab/hero-dashboard/{slug}/?captura"
            for width in (1440, 390, 360):
                _, page = H.new_page(browser, width, 900)
                H.goto(page, url)
                page.locator(".hero-grid > div:last-child").scroll_into_view_if_needed()
                page.wait_for_timeout(4200)
                page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
                page.wait_for_timeout(300)
                overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                results.append(("PASS " if overflow <= 0 else "FAIL ") + f"{slug} {width} sin desbordamiento horizontal ({overflow}px)")
                results.append(("PASS " if not page.errors else "FAIL ") + f"{slug} {width} sin errores de JavaScript {page.errors or ''}")
                if width == 1440:
                    text = page.locator(".hero-grid > div:last-child").inner_text()
                    flat = " ".join(text.split())
                    missing = [v for rec in RECORDS for v in rec if v not in flat] + [f for f in FIELDS if f not in flat]
                    results.append(("PASS " if not missing else "FAIL ") + f"{slug} tres campos y cuatro registros visibles {missing or ''}")
                    links = page.locator('.hero-grid > div:last-child a[href="/casos/recuperacion-de-cartera/"]').count()
                    results.append(("PASS " if links == 1 else "FAIL ") + f"{slug} conserva el enlace al ejemplo completo")
                    contrast(page, results, slug)
                page.context.close()

            # movimiento reducido: el estado final debe verse sin esperar
            _, page = H.new_page(browser, 1440, 900, reduced_motion="reduce")
            H.goto(page, url)
            text = " ".join(page.locator(".hero-grid > div:last-child").inner_text().split())
            hidden = page.evaluate("""() => [...document.querySelectorAll('.hero-grid > div:last-child *')]
                .filter(e => e.textContent.trim() && !e.children.length && !e.closest('.lab-sr,.ve-detail,.is-open .ve-mini,.is-open .ve-act-mini') && parseFloat(getComputedStyle(e).opacity) < .99).length""")
            ok = all(v in text for rec in RECORDS for v in rec) and hidden == 0
            results.append(("PASS " if ok else "FAIL ") + f"{slug} movimiento reducido muestra el estado final ({hidden} textos atenuados)")

            # foco visible en cada control del módulo
            controls = page.locator(".hero-grid > div:last-child a, .hero-grid > div:last-child button:not([hidden])")
            n = controls.count()
            missing = 0
            for i in range(n):
                controls.nth(i).focus()
                if page.evaluate("getComputedStyle(document.activeElement).outlineStyle") == "none":
                    missing += 1
            results.append(("PASS " if missing == 0 else "FAIL ") + f"{slug} foco visible en {n} control(es) del módulo")
            page.context.close()
            print("revisado", slug)
        browser.close()
    out = LAB / "resultados-comprobaciones.txt"
    fails = sum(r.startswith("FAIL") for r in results)
    out.write_text("\n".join(results) + f"\n\n{fails} fallo(s). Peticiones externas bloqueadas: {len(H.EXTERNAL)}\n", encoding="utf-8")
    print("\n".join(r for r in results if r.startswith("FAIL")) or "sin fallos")
    print(fails, "fallo(s)")


if __name__ == "__main__":
    main()
