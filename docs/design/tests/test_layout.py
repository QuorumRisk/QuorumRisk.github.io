"""Desbordamientos, recortes, cabecera, contraste medido sobre píxeles y tamaño de objetivos."""
import io

from PIL import Image
from playwright.sync_api import sync_playwright

import harness as H

WIDTHS = [320, 345, 350, 351, 360, 361, 390, 421, 430, 580, 768, 820, 821, 880, 920, 950, 951, 1024, 1100, 1101, 1280, 1440, 1920]

LAYOUT = r"""() => {
  const vw = document.documentElement.clientWidth;
  const out = {overflow: document.documentElement.scrollWidth - vw, wide: [], clipped: [], overlap: []};
  const clips = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX; if (o !== 'visible') return true; } return false; };
  for (const el of document.body.querySelectorAll('*')) {
    if (!el.checkVisibility() || el.closest('svg') && el.tagName !== 'svg') continue;
    const r = el.getBoundingClientRect();
    if (r.width && r.right > vw + 1 && !clips(el)) out.wide.push(el.tagName + '.' + el.className);
  }
  for (const el of document.querySelectorAll('.button,.header-cta,.qc-btn-ghost,summary,h1,h2,h3,.sample-tag,.priority-table td')) {
    if (!el.checkVisibility()) continue;
    const box = el.getBoundingClientRect(), range = document.createRange(); range.selectNodeContents(el);
    const bad = [...range.getClientRects()].some(r => r.width > 1 && (r.right > box.right + 2 || r.left < box.left - 2));
    if (bad) out.clipped.push(el.tagName + ' ' + el.textContent.trim().slice(0, 30));
  }
  const parts = [...document.querySelectorAll('.site-header .logo, .site-header .nav, .site-header .mobile-nav, .site-header .header-cta')]
    .filter(e => e.checkVisibility()).map(e => [e.className, e.getBoundingClientRect()]);
  parts.forEach(([a, x], i) => parts.slice(i + 1).forEach(([b, y]) => {
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) out.overlap.push(a + '/' + b); }));
  return out;
}"""

TEXTS = r"""() => {
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const el = n.parentElement;
    if (!n.data.trim() || !el || el.closest('script,style,svg,[disabled],[aria-hidden=true]')) continue;
    if (!el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    const s = getComputedStyle(el), r = document.createRange(); r.selectNodeContents(n);
    const rects = [...r.getClientRects()].filter(q => q.width > 2 && q.height > 2)
      .map(q => [q.left + scrollX, q.top + scrollY, q.right + scrollX, q.bottom + scrollY]);
    if (rects.length) out.push({text: n.data.trim().slice(0, 48), color: s.color, size: parseFloat(s.fontSize), weight: +s.fontWeight, rects});
  }
  return out;
}"""

HIDE = ("*,*::before,*::after,*::marker{color:transparent!important;-webkit-text-fill-color:transparent!important;"
        "text-decoration-color:transparent!important;text-shadow:none!important;caret-color:transparent!important;transition:none!important}")

TARGETS = r"""() => [...document.querySelectorAll('a,button,summary,input,select')]
  .filter(e => e.checkVisibility() && !e.disabled)
  .map(e => { const target = e.matches('input[type=checkbox]') ? e.closest('label') : e, r = target.getBoundingClientRect(), s = getComputedStyle(e);
    const inline = e.tagName === 'A' && s.display === 'inline' && e.parentElement.textContent.trim().length > e.textContent.trim().length + 3;
    return {t: (e.textContent || e.name || e.id).trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height), inline}; })"""


def lum(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return .2126 * ch(rgb[0]) + .7152 * ch(rgb[1]) + .0722 * ch(rgb[2])


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def parse(color):
    values = [float(v) for v in color[color.index("(") + 1:-1].replace("/", ",").split(",")]
    return values[:3], values[3] if len(values) > 3 else 1.0


def contrast(page, label):
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.mouse.move(0, 0)
    texts = page.evaluate(TEXTS)
    style = page.add_style_tag(content=HIDE)
    page.wait_for_timeout(120)
    image = Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")
    style.evaluate("e => e.remove()")
    bad, worst = [], 99
    for item in texts:
        fg, alpha = parse(item["color"])
        values = []
        for x0, y0, x1, y1 in item["rects"]:
            for y in range(int(y0) + 2, min(int(y1) - 1, image.height), 3):
                for x in range(max(int(x0) + 1, 0), min(int(x1) - 1, image.width), 3):
                    bg = image.getpixel((x, y))
                    mixed = [f * alpha + b * (1 - alpha) for f, b in zip(fg, bg)]
                    values.append(ratio(mixed, bg))
        if not values:
            continue
        values.sort()
        p5 = values[int(len(values) * .05)]
        large = item["size"] >= 24 or (item["size"] >= 18.66 and item["weight"] >= 700)
        need = 3.0 if large else 4.5
        worst = min(worst, p5 / need)
        if p5 < need:
            bad.append(f"'{item['text']}' {p5:.2f}<{need} ({item['size']:.0f}px)")
    H.check(not bad, f"contraste {label}: {len(texts)} textos, margen mínimo x{worst:.2f}", "; ".join(bad[:8]) + (f" (+{len(bad) - 8})" if len(bad) > 8 else ""))


base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)
    for width in WIDTHS:
        _, page = H.new_page(browser, width, reduced_motion="reduce")
        problems = []
        for name, path in H.PAGES:
            H.goto(page, new + path)
            r = page.evaluate(LAYOUT)
            if r["overflow"] > 0 or r["wide"] or r["clipped"] or r["overlap"]:
                problems.append(f"{name}: {r}")
        H.check(not problems, f"@{width}: sin desbordamiento, recortes ni cabecera superpuesta en {len(H.PAGES)} vistas", " | ".join(problems)[:600])

    for width in (1440, 1024, 390, 320):
        _, page = H.new_page(browser, width, reduced_motion="reduce")
        for name, path in H.PAGES:
            H.goto(page, new + path)
            page.evaluate("document.querySelectorAll('main details').forEach(d => d.open = true)")
            contrast(page, f"{name} @{width}")

    for width in (1440, 390):
        _, page = H.new_page(browser, width, reduced_motion="reduce")
        small, under44 = [], 0
        for name, path in H.PAGES:
            H.goto(page, new + path)
            for t in page.evaluate(TARGETS):
                if not t["inline"] and (t["w"] < 24 or t["h"] < 24):
                    small.append(f"{name}: {t}")
                elif not t["inline"] and t["h"] < 44:
                    under44 += 1
        H.check(not small, f"@{width}: objetivos no incrustados de al menos 24x24 px", "; ".join(small[:6]))
        print(f"     @{width}: {under44} objetivos entre 24 y 43 px de alto")
    browser.close()
H.finish()
