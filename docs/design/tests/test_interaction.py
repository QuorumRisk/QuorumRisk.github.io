"""Teclado, foco visible, menú, acordeones, hover, active, reduced motion, anclas y enlaces."""
import urllib.parse
import urllib.request

from playwright.sync_api import sync_playwright

import harness as H

FOCUS = r"""() => { const e = document.activeElement; if (!e || e === document.body) return null;
  const s = getComputedStyle(e), r = e.getBoundingClientRect(), h = document.querySelector('.site-header,header');
  const bottom = h && /sticky|fixed/.test(getComputedStyle(h).position) && !h.contains(e) ? h.getBoundingClientRect().bottom : 0;
  const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2) || s.boxShadow !== 'none';
  return {key: e.tagName + ' ' + (e.getAttribute('href') || e.id || e.name || '') + ' ' + e.textContent.replace(/\s+/g, ' ').trim().slice(0, 30),
          ring, hidden: r.bottom <= bottom + 1 || r.top >= innerHeight}; }"""

NAMES = r"""() => ({
  noAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
  broken: [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src),
  unnamed: [...document.querySelectorAll('a,button,summary,input:not([type=hidden]),select')]
    .filter(e => e.checkVisibility() && !(e.textContent.trim() || e.getAttribute('aria-label') || (e.labels && e.labels.length) || e.title)).map(e => e.outerHTML.slice(0, 80)),
  lang: document.documentElement.lang, h1: document.querySelectorAll('h1').length,
})"""

STYLE = r"""e => { const s = getComputedStyle(e); return [s.transform, s.boxShadow, s.backgroundImage + s.backgroundColor, s.borderTopColor].join(' | '); }"""


def tab_order(page, url):
    H.goto(page, url)
    seen = []
    for _ in range(140):
        page.keyboard.press("Tab")
        info = page.evaluate(FOCUS)
        if info is None or (seen and info["key"] == seen[0]["key"] and len(seen) > 3):
            break
        seen.append(info)
    return seen


base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)

    for width in (1440, 390):
        _, before = H.new_page(browser, width, reduced_motion="reduce")
        _, after = H.new_page(browser, width, reduced_motion="reduce")
        for name, path in H.PAGES:
            a, b = tab_order(before, base + path), tab_order(after, new + path)
            ka, kb = [x["key"] for x in a], [x["key"] for x in b]
            extra = [k for k in ka if k not in kb] + [k for k in kb if k not in ka]
            same = ka == kb
            H.check(same, f"{name} @{width}: mismo orden de tabulación ({len(kb)} paradas)", "" if same else f"difieren: {extra[:4]}")
            no_ring = [x["key"] for x in b if not x["ring"]]
            covered = [x["key"] for x in b if x["hidden"]]
            H.check(not no_ring, f"{name} @{width}: foco visible en todas las paradas", "; ".join(no_ring[:4]))
            H.check(not covered, f"{name} @{width}: foco nunca oculto bajo la cabecera", "; ".join(covered[:4]))

    _, page = H.new_page(browser, 390, 844, reduced_motion="reduce")
    for name, path in [("home", "/"), ("chequeo", "/chequeo/"), ("privacidad", "/privacidad/")]:
        H.goto(page, new + path)
        summary = page.locator(".mobile-nav summary")
        if not summary.count():
            continue
        summary.focus()
        page.keyboard.press("Enter")
        opened = page.locator(".mobile-nav").evaluate("e => e.open") and page.locator(".mobile-nav a").first.is_visible()
        box = page.locator(".mobile-nav a").last.bounding_box()
        page.keyboard.press("Space")
        closed = not page.locator(".mobile-nav").evaluate("e => e.open")
        H.check(opened and closed, f"{name}: menú móvil abre con Enter y cierra con Espacio")
        H.check(box and box["x"] >= 0 and box["x"] + box["width"] <= 390 and box["y"] + box["height"] <= 844, f"{name}: menú móvil cabe en pantalla", str(box))

    H.goto(page, new + "/")
    faq = page.locator(".faq summary").first
    faq.focus()
    page.keyboard.press("Enter")
    opened = faq.evaluate("e => e.parentElement.open")
    page.keyboard.press("Space")
    H.check(opened and not faq.evaluate("e => e.parentElement.open"), "home: preguntas frecuentes con teclado")

    _, page = H.new_page(browser, 1440, reduced_motion="reduce")
    internal = set()
    for name, path in H.PAGES:
        H.goto(page, new + path)
        for img in page.locator("img").all():
            img.scroll_into_view_if_needed()
        page.wait_for_timeout(100)
        n = page.evaluate(NAMES)
        H.check(not n["noAlt"] and not n["broken"] and not n["unnamed"] and n["lang"].startswith("es") and n["h1"] == 1,
                f"{name}: imágenes con alt y cargadas, controles con nombre, lang y un solo h1", str(n))
        for href in page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)"):
            if href.startswith(new):
                internal.add(href)
    missing = []
    for href in sorted(internal):
        url, fragment = urllib.parse.urldefrag(href)
        try:
            body = urllib.request.urlopen(url).read().decode("utf-8")
        except Exception as error:
            missing.append(f"{href}: {error}")
            continue
        if fragment and f'id="{fragment}"' not in body:
            missing.append(href)
    H.check(not missing, f"{len(internal)} enlaces y anclas internos resuelven", "; ".join(missing[:5]))

    H.goto(page, new + "/")
    anchors = page.eval_on_selector_all(".site-header .nav a[href^='#'], .site-header .nav a[href^='/#']", "els => els.map(e => e.getAttribute('href'))")
    bad = []
    for href in anchors:
        page.locator(f".site-header .nav a[href='{href}']").click()
        page.wait_for_timeout(150)
        top = page.evaluate("id => document.getElementById(id).getBoundingClientRect().top", href.split("#")[1])
        header = page.evaluate("document.querySelector('.site-header').getBoundingClientRect().bottom")
        if not -2 <= top <= 400:
            bad.append(f"{href}: top={top:.0f} cabecera={header:.0f}")
    H.check(not bad, f"home: {len(anchors)} anclas del menú llevan a su sección", "; ".join(bad))

    _, page = H.new_page(browser, 1440)
    hover_targets = [("/", ".hero .button"), ("/", ".hero .button >> nth=1"), ("/", ".header-cta"), ("/", ".site-header .nav a >> nth=0"),
                     ("/", ".faq-group >> nth=0"), ("/", "#agenda .button >> nth=0"), ("/chequeo/", "#qc-sample"),
                     ("/prediccion-de-mora/", ".hero .button >> nth=0")]
    for path, selector in hover_targets:
        H.goto(page, new + path)
        element = page.locator(selector).first
        if not element.count():
            H.check(False, f"hover {path} {selector}: no existe")
            continue
        element.scroll_into_view_if_needed()
        page.mouse.move(0, 0)
        page.wait_for_timeout(400)
        rest = element.evaluate(STYLE)
        element.hover()
        page.wait_for_timeout(500)
        over = element.evaluate(STYLE)
        changed = [n for n, a, b in zip(("transform", "sombra", "fondo", "borde"), rest.split(" | "), over.split(" | ")) if a != b]
        H.check(bool(changed), f"hover {path} {selector}: responde", ", ".join(changed))
        if selector == ".hero .button":
            page.mouse.down()
            page.wait_for_timeout(300)
            H.check(element.evaluate(STYLE) != over, f"active {path} {selector}: responde")
            page.mouse.move(0, 0)
            page.mouse.up()

    _, reduced = H.new_page(browser, 1440, reduced_motion="reduce")
    _, touch = H.new_page(browser, 390, 844, has_touch=True, is_mobile=True)
    for name, path in H.PAGES:
        H.goto(reduced, new + path)
        moving = reduced.evaluate("""() => { const out = []; for (const e of document.querySelectorAll('*')) for (const pseudo of [null, '::before', '::after']) {
              const s = getComputedStyle(e, pseudo);
              const long = v => v.split(',').some(x => parseFloat(x) > 0.02);
              if (long(s.transitionDuration) || (s.animationName !== 'none' && long(s.animationDuration))) out.push(e.tagName + '.' + e.className + (pseudo || '')); }
              if (getComputedStyle(document.documentElement).scrollBehavior !== 'auto') out.push('scroll-behavior');
              return out; }""")
        H.check(not moving, f"{name}: sin transiciones ni scroll suave con reduced motion", "; ".join(moving[:4]))
        button = reduced.locator("main .button:visible").first
        if button.count():
            button.hover()
            H.check(button.evaluate("e => getComputedStyle(e).transform") == "none", f"{name}: hover sin desplazamiento con reduced motion")
    H.goto(touch, new + "/")
    button = touch.locator(".hero .button").first
    button.hover()
    touch.wait_for_timeout(400)
    H.check(button.evaluate("e => getComputedStyle(e).transform") == "none", "táctil: sin hover pegado")
    browser.close()
H.finish()
