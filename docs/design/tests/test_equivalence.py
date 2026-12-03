"""Compara contenido, enlaces, formularios y scripts contra el commit original."""
import hashlib
import subprocess

from playwright.sync_api import sync_playwright

import harness as H

SNAPSHOT = r"""() => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();
  const clone = document.body.cloneNode(true);
  clone.querySelectorAll('script,style').forEach(n => n.remove());
  const walker = document.createTreeWalker(clone, NodeFilter.SHOW_TEXT);
  const text = []; let n; while ((n = walker.nextNode())) { const t = norm(n.data); if (t) text.push(t); }
  const attr = (el, names) => names.map(a => a + '=' + el.getAttribute(a)).join('|');
  const meta = [...document.head.querySelectorAll('title,meta[name=description],meta[property],link[rel=canonical],meta[name=robots],meta[http-equiv]')]
    .map(e => e.outerHTML);
  return {
    text,
    links: [...document.querySelectorAll('a')].map(a => attr(a, ['href', 'target', 'rel', 'aria-label']) + '|' + norm(a.textContent)),
    headings: [...document.querySelectorAll('h1,h2,h3,h4')].map(h => h.tagName + ' ' + norm(h.textContent)),
    sections: [...document.querySelectorAll('main section, main > *')].map(s => s.tagName + '#' + s.id),
    ids: [...document.querySelectorAll('[id]')].map(e => e.id),
    fields: [...document.querySelectorAll('form,input,select,textarea,button')]
      .map(e => e.tagName + ' ' + attr(e, ['id', 'name', 'type', 'required', 'pattern', 'maxlength', 'accept', 'autocomplete', 'disabled', 'hidden'])),
    table: [...document.querySelectorAll('.priority-table tr')].map(r => norm(r.textContent) + ' ' + [...r.querySelectorAll('.bar-track span')].map(s => s.style.width).join()),
    meta,
    scripts: [...document.querySelectorAll('script')].map(s => (s.src || '') + '::' + s.textContent),
    qccss: (document.getElementById('qc-css') || {}).textContent || '',
  };
}"""

VISIBLE = r"""() => {
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = n.data.replace(/\s+/g, ' ').trim(); const el = n.parentElement;
    if (!t || !el || el.closest('script,style')) continue;
    if (!el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    if (r.getClientRects().length) out.push(t);
  }
  return out;
}"""

base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)
    _, before = H.new_page(browser, 1440, java_script_enabled=True)
    _, after = H.new_page(browser, 1440)
    for name, path in H.PAGES:
        if "ejemplo" in name:
            continue
        H.goto(before, base + path)
        H.goto(after, new + path)
        a, b = before.evaluate(SNAPSHOT), after.evaluate(SNAPSHOT)
        for key in a:
            same = a[key] == b[key]
            detail = ""
            if not same:
                detail = f"solo antes={[x for x in a[key] if x not in b[key]][:3]} solo después={[x for x in b[key] if x not in a[key]][:3]}"
            if key == "meta":
                detail = detail or f"{len(a[key])} etiquetas"
            H.check(same, f"{name}: {key} igual", detail[:300])
        digest = hashlib.sha256("".join(b["scripts"]).encode()).hexdigest()[:16]
        print(f"     {name}: {len(b['text'])} textos, {len(b['links'])} enlaces, {len(b['scripts'])} scripts sha256={digest}")

    for width in (1440, 1024, 951, 821, 768, 390, 360, 351, 350, 320):
        _, before = H.new_page(browser, width)
        _, after = H.new_page(browser, width)
        for name, path in H.PAGES:
            H.goto(before, base + path)
            H.goto(after, new + path)
            a, b = before.evaluate(VISIBLE), after.evaluate(VISIBLE)
            H.check(a == b, f"{name} @{width}: mismo texto visible y mismo orden",
                    "" if a == b else f"antes={[x for x in a if x not in b][:4]} después={[x for x in b if x not in a][:4]} n={len(a)}/{len(b)}")
    browser.close()

changed = subprocess.run(["git", "-C", str(H.NEW_DIR), "diff", "--name-only", "ff20288", "--"],
                         capture_output=True, text=True, check=True).stdout.split()
untouchable = [f for f in changed if f.startswith("integracion-google/") or f in ("CNAME", "robots.txt", "sitemap.xml", "README.md")]
H.check(not untouchable, "Apps Script, CNAME, robots, sitemap y README sin cambios", ",".join(untouchable))
H.finish()
