"""Regression #18: measure the entire hero, and actually click the language switch."""
import json, pathlib, http.server, threading, functools, urllib.parse, os
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[3]
BASE=pathlib.Path(os.environ.get("QR_UX_BASELINE","/tmp/qr-ux-base"))
OUT=pathlib.Path("/tmp/qr-ux18");OUT.mkdir(exist_ok=True)
ROUTES=["/","/prediccion-de-mora/","/recuperacion-de-cartera-morosa/","/diagnostico-y-tablero-de-cartera/","/auditoria-de-modelos/","/casos/alerta-temprana/","/casos/recuperacion-de-cartera/","/privacidad/"]
SIZES=[(1920,1080),(1728,864),(1536,864),(1440,900),(1366,768),(1280,720),(1152,648),(1024,768),(820,1180),(768,1024),(390,844),(360,800),(320,568)]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def serve(root):
    s=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=s.serve_forever,daemon=True).start()
    return "http://127.0.0.1:"+str(s.server_address[1])
def intercept(r):
    if urllib.parse.urlparse(r.request.url).hostname in ("127.0.0.1","fonts.googleapis.com","fonts.gstatic.com"):return r.continue_()
    return r.abort()
measure="""() => {const b=s=>{const r=document.querySelector(s).getBoundingClientRect();return {top:r.top,bottom:r.bottom,height:r.height,left:r.left,right:r.right};};
const desc=b('.hero-description'),cta=b('.hero-cta'),act=b('.hero-cta .actions'),note=b('.hero-cta .micro'),hero=b('.hero'),sample=b('.sample'),intro=b('.hero-intro'),pain=b('#problemas'),header=b('.site-header');
return {desc,cta,act,note,hero,sample,intro,pain,header,viewport:innerHeight,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,gap:act.top-desc.bottom,centerDifference:(intro.top+note.bottom-sample.top-sample.bottom)/2};}"""
errors=[];count=0;results=[]
def ck(ok,label):
    global count
    count+=1
    if not ok:errors.append(label);print("FAIL",label,flush=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=["--no-sandbox"])
    origins={"before":serve(BASE),"after":serve(ROOT)}
    for w,h in SIZES:
        ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,reduced_motion="reduce")
        ctx.route("**/*",intercept);page=ctx.new_page()
        for lang in ("es","en"):
            loc="/" if lang=="es" else "/en/"
            for mode,origin in origins.items():
                page.goto(origin+loc,wait_until="load");page.evaluate("document.fonts.ready")
                m=page.evaluate(measure);label=f"{mode} {lang} {w}x{h}"
                results.append({"label":label,**m})
                page.screenshot(path=str(OUT/(label.replace(" ","-")+".png")),animations="disabled")
                if mode=="after":
                    ck(m["scrollWidth"]<=w+1,label+" horizontal overflow")
                    ck(m["note"]["bottom"]<=m["hero"]["bottom"]+1,label+" note clipped by hero")
                    if w>=921:
                        ck(0<=m["gap"]<=40,label+f" CTA distance {m['gap']}")
                        ck(abs(m["centerDifference"])<=42,label+" left group not centered against dashboard")
                        ck(m["pain"]["top"]>=h-1,label+" second chapter visible")
                        if w>=1280 and h>=720:
                            ck(max(m["note"]["bottom"],m["sample"]["bottom"])<=h-12,label+" hero controls below fold")
                    else:ck(m["sample"]["bottom"]<=m["act"]["top"],label+" product before CTA")
                print(label, f"CTA gap {m['gap']:.1f}, note bottom {m['note']['bottom']:.1f}, dashboard bottom {m['sample']['bottom']:.1f}",flush=True)
        ctx.close()
    origin=origins["after"]
    for w,h in [(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(320,568)]:
        ctx=browser.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
        ctx.route("**/*",intercept);page=ctx.new_page()
        for r in ROUTES:
            page.goto(origin+r);page.evaluate("window.__qrProof=12345")
            page.evaluate("document.fonts.ready")
            geometry="""() => [...document.querySelectorAll('.site-header .logo,.site-header .nav > a,.site-header .mobile-nav summary,.site-header .language-switch,.site-header .header-cta')].filter(e=>e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})"""
            before=page.evaluate(geometry)
            page.locator('.language-switch a[hreflang="en"]').click()
            page.wait_for_function("document.documentElement.lang==='en'")
            after=page.evaluate(geometry)
            ck(len(before)==len(after) and all(abs(x-y)<=1 for a,b in zip(before,after) for x,y in zip(a,b)),r+" fixed header geometry ES/EN")
            ck(page.evaluate("window.__qrProof===12345"),r+" no full navigation EN")
            ck(urllib.parse.urlparse(page.url).path=="/en"+r,r+" English URL")
            ck(page.locator('link[rel=canonical]').get_attribute('href')=="https://quorumrisk.co/en"+r,r+" canonical")
            page.locator('.language-switch a[hreflang="es"]').click()
            page.wait_for_function("document.documentElement.lang==='es'")
            ck(page.evaluate("window.__qrProof===12345"),r+" no full navigation ES")
            ck(page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),r+" switched overflow")
        page.goto(origin+"/");page.evaluate("window.__qrProof=54321;document.querySelector('.faq-group').open=true;window.scrollTo({top:document.querySelector('.faq-group').offsetTop,behavior:'instant'})")
        page.locator('.language-switch a[hreflang="en"]').click()
        page.wait_for_function("document.documentElement.lang==='en'")
        ck(page.locator(".faq-group").first.evaluate("e=>e.open"),"FAQ open retained")
        ck(page.evaluate("scrollY>500"),"chapter scroll retained")
        page.go_back();page.wait_for_function("document.documentElement.lang==='es'")
        ck(page.evaluate("window.__qrProof===54321"),"history back no reload")
        page.go_forward();page.wait_for_function("document.documentElement.lang==='en'")
        ck(page.evaluate("window.__qrProof===54321"),"history forward no reload")
        ctx.close()
    ctx=browser.new_context(java_script_enabled=False,viewport={"width":1440,"height":900})
    ctx.route("**/*",intercept);p=ctx.new_page();p.goto(origin+"/");p.locator('.language-switch a[hreflang="en"]').click()
    ck(p.locator("html").get_attribute("lang")=="en","no-JS fallback");ctx.close()
    ctx=browser.new_context();ctx.route("**/*",intercept);p=ctx.new_page();p.goto(origin+"/chequeo/")
    p.locator("#qc-sample").click();p.locator(".qc-score-num").wait_for()
    p.once("dialog",lambda d:d.dismiss());p.locator('.language-switch a[hreflang="en"]').click()
    ck(p.locator("html").get_attribute("lang")=="es" and p.locator(".qc-score-num").is_visible(),"cancel language change preserves analysis")
    p.once("dialog",lambda d:d.accept());p.locator('.language-switch a[hreflang="en"]').click()
    ck(p.locator("html").get_attribute("lang")=="en","confirmed language change");ctx.close()
    browser.close()
(OUT/"measurements.json").write_text(json.dumps({"checks":count,"errors":errors,"measurements":results},indent=2))
print(f"Checks: {count}; failures: {len(errors)}",flush=True)
raise SystemExit(bool(errors))
