"""Business English: bilingual route, UX and data-check parity; mocked registration."""
import json, pathlib, re, http.server, threading, functools, urllib.parse, os
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(os.environ.get("QR_I18N_OUTPUT","/tmp/qr-i18n-evidence"))
OUT.mkdir(parents=True,exist_ok=True)
ROUTES=["/","/prediccion-de-mora/","/recuperacion-de-cartera-morosa/","/diagnostico-y-tablero-de-cartera/","/auditoria-de-modelos/","/casos/alerta-temprana/","/casos/recuperacion-de-cartera/","/privacidad/","/chequeo/","/collections-intelligence/"]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin="http://127.0.0.1:"+str(server.server_address[1])
errors=[]; counts=0
def check(ok,msg):
    global counts
    counts+=1
    if not ok: errors.append(msg);print("FAIL",msg,flush=True)
def intercept(route):
    host=urllib.parse.urlparse(route.request.url).hostname
    if host in ("127.0.0.1","fonts.googleapis.com","fonts.gstatic.com"): return route.continue_()
    return route.abort()
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=["--no-sandbox"])
    for w,h in [(1920,1080),(1440,900),(1024,768),(768,1024),(390,844),(320,568)]:
        context=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,reduced_motion="reduce")
        context.route("**/*",intercept)
        page=context.new_page()
        exceptions=[]
        page.on("pageerror",lambda e:exceptions.append(str(e)))
        for path in ROUTES:
            for lng in ("es","en"):
                loc=path if lng=="es" else "/en"+path
                other="/en"+path if lng=="es" else path
                exceptions.clear()
                res=page.goto(origin+loc,wait_until="load")
                page.evaluate("document.fonts.ready")
                label=f"{lng} {loc} {w}x{h}"
                check(res is not None and res.ok,label+" HTTP")
                check(page.locator("html").get_attribute("lang")==lng,label+" lang")
                check(page.locator('link[rel=canonical]').get_attribute("href")=="https://quorumrisk.co"+loc,label+" canonical")
                check(page.locator('.language-switch a[aria-current="page"]').get_attribute("hreflang")==lng,label+" selected language")
                switch=page.locator('.language-switch a:not([aria-current="page"])')
                check(switch.get_attribute("href")==other and switch.is_visible(),label+" switch")
                check(page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),label+" overflow")
                check(not exceptions,label+" JS error "+str(exceptions))
                for href in page.locator("a[href]").evaluate_all("els=>els.map(e=>e.getAttribute('href'))"):
                    if href.startswith("/"):
                        f=href.split("#")[0].split("?")[0]
                        target=ROOT/f.lstrip("/")
                        check((target/"index.html").is_file() if f.endswith("/") else target.is_file(),label+" broken "+href)
                if path=="/" and w>=921:
                    check(page.locator("#problemas").evaluate("e=>e.getBoundingClientRect().top>=innerHeight-1"),label+" chapter boundary")
                    if w>=1280: check(page.locator(".sample").evaluate("e=>e.getBoundingClientRect().bottom<=innerHeight+1"),label+" dashboard fits")
                if path=="/" and w<=920:
                    check(page.locator(".sample").evaluate("e=>e.getBoundingClientRect().bottom<=document.querySelector('.hero-cta').getBoundingClientRect().top"),label+" product before CTA")
                if (w,h) in [(1440,900),(390,844),(320,568)]:
                    page.screenshot(path=str(OUT/(lng+"-"+(path.strip("/").replace("/","-") or "home")+f"-{w}.png")),animations="disabled")
        context.close()
    # Test same synthetic CSV and local example in both languages.
    c=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True,permissions=["clipboard-read","clipboard-write"])
    sent=[]
    def route(r):
        if urllib.parse.urlparse(r.request.url).hostname=="script.google.com":
            sent.append(json.loads(r.request.post_data))
            return r.fulfill(status=200,content_type="application/json",headers={"Access-Control-Allow-Origin":"*"},body='{"ok":true}')
        return intercept(r)
    c.route("**/*",route)
    results={}
    for lng in ("es","en"):
        page=c.new_page()
        page.goto(origin+("/chequeo/" if lng=="es" else "/en/chequeo/"))
        page.locator("#qc-file").set_input_files({"name":"test.csv","mimeType":"text/csv","buffer":b"invoice,amount,status\nA1,100,open\nA2,200,closed\nA3,300,open\nA3,300,open\n"})
        page.locator(".qc-score-num").wait_for()
        score=page.locator(".qc-score-num").inner_text()
        metrics=page.locator(".qc-metric strong").all_inner_texts()
        check(page.locator("#qc-download").is_disabled() and page.locator("#qc-copy").is_disabled(),lng+" report gate")
        page.locator("#qc-sample").click()
        page.wait_for_function("document.querySelector('#qc-status').classList.contains('is-ok') && document.querySelectorAll('.qc-var').length===12")
        sample_score=page.locator(".qc-score-num").inner_text()
        # Compare raw analytical values, not localized formats.
        raw=page.evaluate("""() => {const r=QRCore.analyze(QRCore.toTable(QRCore.parseCSV('a,b\\n1,20\\n2,30\\n3,30',','),300000),{today:Date.UTC(2026,11,7)});return [r.score,r.rows,r.cols,r.dupRows,r.parts.map(p=>p.value),r.columns.map(c=>[c.type,c.distinct,c.missing])];}""")
        results[lng]=[score,metrics,sample_score,raw]
        page.locator('input[name=email]').fill('qa@example.invalid')
        page.locator('input[name=privacy]').check()
        page.locator('#qc-lead button[type=submit]').click()
        page.locator('#qc-lead-ok').wait_for()
        check(page.locator("#qc-download").is_enabled(),lng+" simulated registration")
        with page.expect_download() as dl: page.locator("#qc-download").click()
        output=dl.value
        file=OUT/(lng+"-report.html")
        output.save_as(file)
        txt=file.read_text()
        check(('<html lang="'+lng+'">') in txt,lng+" report lang")
        check(("Data quality report" if lng=="en" else "Informe de calidad de datos") in txt,lng+" report title")
        page.locator("#qc-copy").click()
        copied=page.evaluate("navigator.clipboard.readText()")
        check(("Data quality check" if lng=="en" else "Chequeo de calidad de datos") in copied,lng+" summary language")
        page.screenshot(path=str(OUT/(lng+"-check-results.png")),full_page=True)
        page.close()
    check(results["es"][0]==results["en"][0],"CSV score parity")
    check(results["es"][2:]==results["en"][2:],"sample score and raw calculation parity")
    check(len(sent)==2 and sent[0]==sent[1] and set(sent[0])=={"email","name","company","privacy","marketing","website"} and sent[0]["marketing"] is False,"registration payload parity; no data fields")
    c.close()
    browser.close()
print(f"Checks: {counts}; failures: {len(errors)}")
(OUT/"results.json").write_text(json.dumps({"checks":counts,"errors":errors,"results":results},indent=2),encoding="utf-8")
raise SystemExit(bool(errors))
