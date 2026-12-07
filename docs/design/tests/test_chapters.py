"""Issue #14: real browser viewport/section regression; no lead writes.
Run with Python Playwright and Chromium from repo root:
  git worktree add --detach /tmp/qr-ux-base cf9d9f09b6943ada1e5955c6eb8aa2b93d6445b6
  QR_UX_BASELINE=/tmp/qr-ux-base python docs/design/tests/test_chapters.py
Optional QR_UX_OUTPUT (default /tmp/quorum-ux-evidence).
"""
import json, os, pathlib, functools, http.server, threading, urllib.parse
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASE = pathlib.Path(os.environ.get("QR_UX_BASELINE", "/tmp/qr-ux-base"))
OUT = pathlib.Path(os.environ.get("QR_UX_OUTPUT", "/tmp/quorum-ux-evidence"))
OUT.mkdir(parents=True, exist_ok=True)
SIZES = [(1920,1080),(1536,864),(1440,900),(1366,768),(1280,720),
         (1280,600),(1024,768),(820,1180),(768,1024),(430,932),
         (390,844),(360,800),(320,568)]
assert (BASE / "index.html").is_file()
# The only permitted markup change is relocation of the original hero CTA
# and a class on the intro wrapper, plus three exact founder-approved copy removals.
import re
before_html=(BASE/"index.html").read_text()
after_html=(ROOT/"index.html").read_text()
def split_hero(s):
    a=s.index('<section class="hero"')
    b=s.index('</section>',a)+len('</section>')
    return s[:a],s[a:b],s[b:]
bh,ah=split_hero(before_html),split_hero(after_html)
APPROVED_REMOVALS = ["<p>Los ejemplos son ilustrativos y no representan resultados de clientes.</p>","<p class=\"micro\">Sin costo ni compromiso. No necesitamos datos sensibles.</p>","<div class=\"team-toolset\"><span>Herramientas que utilizamos</span><p>Machine Learning, Python, SQL, Azure, MLOps, Power BI.</p></div>"]
expected_after=bh[2]
for snippet in APPROVED_REMOVALS:
    assert expected_after.count(snippet)==1, "approved snippet not unique"
    expected_after=expected_after.replace(snippet,"")
assert bh[0]==ah[0] and expected_after==ah[2], "unapproved HTML outside hero changed"
def original_cta(s):
    return re.search(r'<div class="actions">.*?</div>\s*<p class="micro">.*?</p>',s,re.S).group()
assert original_cta(bh[1])==original_cta(ah[1]), "CTA content changed"
def dashboard(s):
    return s[s.index('<div class="sample"'):s.index('</div>\n      </div>',s.index('<div class="sample"'))+len('</div>\n      </div>')]
assert dashboard(bh[1])==dashboard(ah[1]), "dashboard changed"
assert (BASE / "assets/system.css").read_bytes() == (ROOT / "assets/system.css").read_bytes()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def serve(root):
    server = http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return "http://127.0.0.1:"+str(server.server_address[1])
def route(r):
    host = urllib.parse.urlparse(r.request.url).hostname
    if host in ("127.0.0.1","fonts.googleapis.com","fonts.gstatic.com") or r.request.url.startswith(("data:","blob:")):
        return r.continue_()
    return r.abort()
MEASURE = """() => {
  const box = s => {const e=document.querySelector(s); if(!e) return null;
    const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,width:r.width,height:r.height};};
  const h=document.querySelector('.hero');
  const nodes=[...document.querySelectorAll('main > section')];
  return {viewport:innerHeight, viewportWidth:innerWidth, scrollWidth:document.documentElement.scrollWidth,
    header:box('.site-header'),hero:box('.hero'),grid:box('.hero-grid'),title:box('.hero h1'),
    buttons:box('.hero .actions'),dashboard:box('.sample'),pain:box('#problemas'),painHeading:box('#problemas h2'),
    font:document.fonts.check('400 16px Manrope'),fontFace:[...document.fonts].map(f=>({family:f.family,status:f.status})),
    sections:nodes.map(n=>({id:n.id||n.className,top:n.getBoundingClientRect().top,bottom:n.getBoundingClientRect().bottom,
      heading:n.querySelector('h2')?.innerText||'',height:n.getBoundingClientRect().height})),
    heroText:h.innerText,heroTextNodes:[...h.querySelectorAll('h1,p,strong,h2,span,th,td,a')].map(e=>e.textContent.trim()).filter(Boolean).sort(),links:[...document.querySelectorAll('a')].map(a=>[a.getAttribute('href'),a.innerText])};
}"""
results=[]
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(args=["--no-sandbox"])
    urls={"antes":serve(BASE),"despues":serve(ROOT)}
    for w,h in SIZES:
        pair={}
        for label,url in urls.items():
            context=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,
              is_mobile=w<=430,has_touch=w<=430, reduced_motion="reduce")
            context.route("**/*",route)
            page=context.new_page()
            page_errors=[]
            page.on("pageerror",lambda e:page_errors.append(str(e)))
            page.goto(url,wait_until="load")
            page.evaluate("document.fonts.ready")
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(150)
            m=page.evaluate(MEASURE)
            m["pageErrors"]=page_errors
            pair[label]=m
            page.screenshot(path=str(OUT/f"{w}x{h}-{label}.png"),animations="disabled")
            if (w,h) in [(1440,900),(390,844),(768,1024)]:
                page.screenshot(path=str(OUT/f"{w}x{h}-{label}-completa.png"),full_page=True,animations="disabled")
                for sel,name in [(".sample","dashboard"),("#problemas","capitulo-2"),(".team-layout","equipo"),(".contact-grid","contacto"),(".footer","pie")]:
                    page.locator(sel).scroll_into_view_if_needed()
                    page.evaluate("(sel)=>window.scrollTo(0,document.querySelector(sel).getBoundingClientRect().top+scrollY-document.querySelector('.site-header').getBoundingClientRect().height-16)",sel)
                    page.screenshot(path=str(OUT/f"{w}x{h}-{label}-{name}.png"),animations="disabled")
            if label=="despues":
                def check(cond,msg):
                    if not cond: errors.append(f"{w}x{h}: {msg}")
                check(m["scrollWidth"]<=m["viewportWidth"]+1,"horizontal overflow")
                check(not page_errors,"page errors "+str(page_errors))
                check(page.locator(".team-toolset").count()==0,"obsolete tools block still present")
                check(page.locator(".contact-panel .micro").count()==0,"obsolete contact copy still present")
                check("Los ejemplos son ilustrativos" not in page.locator(".footer").inner_text(),"obsolete footer copy still present")
                check("Son demostraciones, no resultados de clientes." in page.locator("#casos").inner_text(),"case disclaimer lost")
                for selector in (".team-layout",".contact-grid",".footer .wrap"):
                    check(page.locator(selector).evaluate("e=>e.scrollWidth<=e.clientWidth+1"),"section overflow "+selector)
                check(m["pain"]["top"]>=m["hero"]["bottom"]-1,"chapters overlap")
                check(m["dashboard"]["bottom"]<=m["hero"]["bottom"]+1,"dashboard clipped")
                check(m["buttons"]["bottom"]<=m["hero"]["bottom"]+1,"CTA clipped")
                if w<=920:
                    check(m["dashboard"]["bottom"]<=m["buttons"]["top"]+1,"mobile CTA appears before dashboard")
                    check(m["title"]["bottom"]<=m["dashboard"]["top"]+1,"mobile title appears after dashboard")
                    check(page.locator(".hero-grid > .sample").evaluate("e=>e.nextElementSibling.classList.contains('hero-cta')"),"DOM order is not product before CTA")
                if w>=921:
                    check(m["pain"]["top"]>=m["viewport"]-1,"second chapter enters first viewport")
                    if h>=720 and w>=1280:
                        check(m["dashboard"]["bottom"]<=m["viewport"]+1,"dashboard not fully visible on standard desktop")
                        check(m["buttons"]["bottom"]<=m["viewport"]+1,"CTA not fully visible on standard desktop")
                # Existing interactive navigation and FAQ; no external click or form submission.
                page.evaluate("window.scrollTo(0,0)")
                if w<=820:
                    menu=page.locator(".mobile-nav summary")
                    if menu.is_visible():
                        menu.focus()
                        page.keyboard.press("Enter")
                        check(page.locator(".mobile-nav").evaluate("e=>e.open"),"mobile menu did not open")
                        page.keyboard.press("Enter")
                        check(not page.locator(".mobile-nav").evaluate("e=>e.open"),"mobile menu did not close")
                faq=page.locator(".faq-group").first
                faq.locator("summary").focus()
                page.keyboard.press("Enter")
                check(faq.evaluate("e=>e.open"),"FAQ keyboard did not open")
                page.keyboard.press("Enter")
                check(not faq.evaluate("e=>e.open"),"FAQ keyboard did not close")
                # Real anchor position (scroll-padding must clear sticky header).
                page.evaluate("location.hash='#soluciones'")
                page.wait_for_timeout(150)
                check(page.locator("#soluciones").evaluate("e=>e.getBoundingClientRect().top")>=page.locator(".site-header").evaluate("e=>e.getBoundingClientRect().bottom")-2,"anchor hidden behind header")
            context.close()
        if pair["antes"]["heroTextNodes"]!=pair["despues"]["heroTextNodes"] or sorted(pair["antes"]["links"])!=sorted(pair["despues"]["links"]):
            errors.append(f"{w}x{h}: content or link changed")
        results.append({"size":f"{w}x{h}",**pair})
        before,after=pair["antes"],pair["despues"]
        print(f"{w}x{h} | second chapter top: {before['pain']['top']:.0f} -> {after['pain']['top']:.0f} | dashboard bottom: {after['dashboard']['bottom']:.0f} | viewport: {after['viewport']} | CTA top: {after['buttons']['top']:.0f} | overflow: {after['scrollWidth']-after['viewportWidth']}",flush=True)
    browser.close()
(OUT/"measurements.json").write_text(json.dumps({"results":results,"errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Viewport pairs: {len(results)}; failures: {len(errors)}")
for e in errors: print("FAIL",e)
raise SystemExit(bool(errors))
