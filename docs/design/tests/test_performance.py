"""Coste de los efectos visuales: peso propio, animaciones, estabilidad y fluidez al desplazar.

Mide en Chromium sin GPU, sobre un servidor local: sirve para comparar antes y
después, no como cifra de producción. No sustituye a Lighthouse.
"""
import statistics

from playwright.sync_api import sync_playwright

import harness as H

OBSERVE = """window.__cls = 0; window.__lcp = 0;
new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__cls += e.value; })).observe({type: 'layout-shift', buffered: true});
new PerformanceObserver(l => l.getEntries().forEach(e => window.__lcp = e.startTime)).observe({type: 'largest-contentful-paint', buffered: true});"""

SCROLL = """() => new Promise(done => { const frames = []; let last = performance.now(); const end = document.documentElement.scrollHeight - innerHeight; let y = 0;
  const step = () => { const now = performance.now(); frames.push(now - last); last = now; y += 60; window.scrollTo({top: y, behavior: 'instant'});
    if (y < end) requestAnimationFrame(step); else done(frames.slice(1)); };
  requestAnimationFrame(step); })"""


def measure(browser, root, path, width, height, repeat=3):
    """Mediana de CLS y LCP sobre varias cargas; el resto, de la última."""
    runs = [measure_once(browser, root, path, width, height) for _ in range(repeat)]
    result = runs[-1]
    for key in ("cls", "lcp"):
        result[key] = statistics.median(r[key] for r in runs)
    result["errors"] = [e for r in runs for e in r["errors"]]
    return result


def measure_once(browser, root, path, width, height):
    context, page = H.new_page(browser, width, height)
    page.add_init_script(OBSERVE)
    messages, own = [], {}
    page.on("console", lambda m: messages.append(m.text) if m.type in ("error", "warning") else None)

    def record(response):
        if response.url.startswith(root):
            try:
                own[response.url[len(root):]] = len(response.body())
            except Exception:
                pass

    page.on("response", record)
    H.goto(page, root + path)
    page.wait_for_timeout(500)
    result = page.evaluate("""() => ({cls: window.__cls, lcp: window.__lcp, animations: document.getAnimations().filter(a => a.playState === 'running').length,
        blur: [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).backdropFilter !== 'none').length,
        filter: [...document.querySelectorAll('*')].filter(e => /blur/.test(getComputedStyle(e).filter)).length,
        nodes: document.querySelectorAll('*').length})""")
    frames = []
    for _ in range(2):
        page.evaluate("() => window.scrollTo({top: 0, behavior: 'instant'})")
        frames += page.evaluate(SCROLL)
    frames.sort()
    assert frames, "no se midieron cuadros"
    result.update(kb=sum(own.values()) / 1024, requests=len(own), errors=messages + page.errors,
                  median=statistics.median(frames), p95=frames[int(len(frames) * .95)])
    context.close()
    return result


base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)
    for width, height in ((1440, 900), (390, 844)):
        for name, path in [("home", "/"), ("chequeo-ejemplo", "/chequeo/?ejemplo=1"), ("prediccion-de-mora", "/prediccion-de-mora/")]:
            a, b = measure(browser, base, path, width, height), measure(browser, new, path, width, height)
            for label, r in (("antes  ", a), ("después", b)):
                print(f"     {name} @{width} {label}: propios {r['kb']:.0f} KB en {r['requests']} peticiones, LCP {r['lcp']:.0f} ms, CLS {r['cls']:.3f}, "
                      f"animaciones {r['animations']}, backdrop {r['blur']}, cuadro mediana {r['median']:.1f} ms p95 {r['p95']:.1f} ms")
            H.check(b["animations"] == 0, f"{name} @{width}: ninguna animación en marcha")
            H.check(b["cls"] <= max(a["cls"] + .02, .1), f"{name} @{width}: sin saltos de maquetación relevantes", f"{b['cls']:.3f} (antes {a['cls']:.3f})")
            H.check(b["blur"] <= 1 and b["filter"] == 0, f"{name} @{width}: desenfoque solo en la cabecera", f"backdrop={b['blur']} filter={b['filter']}")
            H.check(b["median"] <= max(a["median"] * 1.25, 20), f"{name} @{width}: desplazamiento sin degradación apreciable", f"{b['median']:.1f} ms (antes {a['median']:.1f})")
            H.check(not b["errors"], f"{name} @{width}: sin errores ni avisos en consola", "; ".join(b["errors"][:3]))
    browser.close()
H.finish()
