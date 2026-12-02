#!/usr/bin/env python3
"""Pruebas de los borradores de diseno (Fase II, Paso A).
Uso: python3 -I tools/design_checks.py  (con un servidor local en 127.0.0.1:8765 sirviendo la raiz del repo)
Genera docs/design/tests/results.md. Solo datos sinteticos; no se envia nada a servicios externos."""
import re, sys, json
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765"
PAGES = {"original": "/index.html", "A": "/design-lab/concepto-a/index.html", "B": "/design-lab/concepto-b/index.html"}
out = []
def log(s): out.append(s); print(s)

class TextGrab(HTMLParser):
    def __init__(s): super().__init__(); s.skip=0; s.t=[]; s.links=[]
    def handle_starttag(s,tag,a):
        if tag in("script","style","title"): s.skip+=1
        if tag=="a":
            d=dict(a); s.links.append((d.get("href"), d.get("target"), d.get("rel")))
    def handle_endtag(s,tag):
        if tag in("script","style","title") and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip: s.t.append(d)
def grab(path):
    h=open("."+path,encoding="utf-8").read()
    # solo <body>
    h=h[h.index("<body"):]
    g=TextGrab(); g.feed(h)
    txt=re.sub(r"\s+"," "," ".join(g.t)).strip()
    return txt, g.links

# ---- 1. Integridad de contenido ----
orig_txt, orig_links = grab(PAGES["original"])
# Fragmentos de texto de la original (por nodo), normalizados
def nodes(path):
    h=open("."+path,encoding="utf-8").read(); h=h[h.index("<body"):]
    g=TextGrab(); g.feed(h)
    return [re.sub(r"\s+"," ",x).strip() for x in g.t if re.sub(r"\s+"," ",x).strip()]
orig_nodes = nodes(PAGES["original"])
log("## 1. Integridad de contenido (texto aprobado)")
for k in ("A","B"):
    txt,links = grab(PAGES[k])
    missing=[n for n in orig_nodes if n not in txt]
    # en B las cifras del grafico se dividen; se acepta si el nodo existe tal cual
    log(f"- Concepto {k}: nodos de texto de la original = {len(orig_nodes)}; ausentes en el borrador = {len(missing)}")
    for m in missing: log(f"  - AUSENTE: {m!r}")
    # texto anadido
    added=[n for n in nodes(PAGES[k]) if n not in orig_txt]
    log(f"  - nodos de texto nuevos (no presentes en la original): {len(added)} -> {added[:40]}")
log("")
# ---- 2. Enlaces ----
log("## 2. Enlaces (href, target, rel) frente a la original")
oset=set(orig_links)
for k in ("A","B"):
    _,links=grab(PAGES[k]); s=set(links)
    log(f"- Concepto {k}: enlaces unicos original={len(oset)}, borrador={len(s)}; faltan={sorted(map(str,oset-s))}; nuevos={sorted(map(str,s-oset))}")
log("")

# ---- 3. Navegador ----
log("## 3. Pruebas en navegador (Chromium headless, Playwright)")
def lum(c):
    c=c.lstrip('#'); r,g,b=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda x: x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb=lum(a),lum(b); hi,lo=max(la,lb),min(la,lb); return (hi+0.05)/(lo+0.05)
with sync_playwright() as p:
    br=p.chromium.launch()
    for k in ("A","B"):
        for (w,h) in ((1440,900),(1024,768),(768,1024),(390,844),(360,740)):
            pg=br.new_page(viewport={"width":w,"height":h})
            errs=[]; ext=[]
            pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("request",lambda r: ext.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") else None)
            pg.goto(BASE+PAGES[k],wait_until="load"); pg.wait_for_timeout(300)
            ov=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            wide=pg.evaluate("""[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>innerWidth+1&&getComputedStyle(e).position!=='fixed'&&!e.closest('.table-scroll')&&!e.closest('nav')}).slice(0,5).map(e=>e.tagName+'.'+e.className)""")
            log(f"- {k} {w}x{h}: desbordamiento horizontal={ov}px; elementos fuera de vista={wide}; errores de consola={len(errs)}; peticiones externas={ext}")
            pg.close()
        # fuentes realmente cargadas desde el repo
        pg=br.new_page(viewport={"width":1440,"height":900}); pg.goto(BASE+PAGES[k]); pg.wait_for_timeout(400)
        fonts=pg.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight+' '+f.style)")
        log(f"- {k} fuentes autoalojadas cargadas: {fonts}")
        # teclado
        stops=[]; 
        for i in range(60):
            pg.keyboard.press("Tab")
            d=pg.evaluate("(()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e);const r=e.getBoundingClientRect();return {t:e.tagName,txt:(e.innerText||e.getAttribute('aria-label')||'').slice(0,28),outline:s.outlineStyle+' '+s.outlineWidth,shadow:s.boxShadow!=='none',vis:r.width>0&&r.height>0}})()")
            if d: stops.append(d)
        bad=[s for s in stops if (s['outline'].startswith('none') and not s['shadow'])]
        log(f"- {k} teclado: {len(stops)} paradas con Tab en 60 pulsaciones; sin indicador de foco visible={len(bad)} {bad[:3]}")
        pg.close()
        # menu movil por teclado
        pg=br.new_page(viewport={"width":390,"height":844}); pg.goto(BASE+PAGES[k])
        pg.focus("details.mobile-nav summary"); pg.keyboard.press("Enter")
        op=pg.evaluate("document.querySelector('details.mobile-nav').open"); vis=pg.evaluate("[...document.querySelectorAll('details.mobile-nav nav a')].every(a=>a.getBoundingClientRect().width>0)")
        log(f"- {k} menu movil abre con teclado={op}; enlaces visibles={vis}")
        # FAQ
        pg.goto(BASE+PAGES[k]); pg.focus("details.faq-group summary"); pg.keyboard.press("Enter")
        log(f"- {k} FAQ abre con teclado={pg.evaluate('document.querySelector(\"details.faq-group\").open')}")
        # anclas
        miss=pg.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a=>a.getAttribute('href')).filter(h=>!document.querySelector(h))")
        log(f"- {k} anclas internas rotas={miss}")
        # estructura de encabezados
        hs=pg.evaluate("[...document.querySelectorAll('h1,h2,h3,h4')].map(h=>+h.tagName[1])")
        jumps=[(a,b) for a,b in zip(hs,hs[1:]) if b-a>1]
        log(f"- {k} h1 count={hs.count(1)}; saltos de nivel de encabezado={jumps}")
        pg.close()
    br.close()
log("")
log("## 4. Contraste WCAG 2.2 (calculado sobre los tokens declarados)")
pairs={"A":[("texto/papel","#12201a","#e8ece4"),("muted/papel","#45564d","#e8ece4"),("acento/papel","#1e3a8a","#e8ece4"),("acento/superficie","#1e3a8a","#f2f5ee"),("claro/tinta","#eef2ec","#12201a"),("on-ink-muted/tinta","#bfcbc4","#12201a"),("ambar logo/tinta","#f2bc69","#12201a"),("risk-high/papel","#9a2b1e","#e8ece4"),("risk-mid/papel","#7d5200","#e8ece4"),("risk-low/papel","#2b6a4a","#e8ece4"),("info/papel","#1e3a8a","#e8ece4")],
"B":[("tinta/fondo","#0f1a21","#f3f6f6"),("muted/fondo","#41525a","#f3f6f6"),("deep/fondo (titular)","#0b4652","#f3f6f6"),("tinta/ambar","#0f1a21","#f2bc69"),("ambar/deep","#f2bc69","#0b4652"),("on-dark/deep","#eaf2f3","#0b4652"),("on-dark-muted/deep","#a9c3c8","#0b4652"),("muted/blanco","#41525a","#ffffff"),("risk-high/fondo","#b3261e","#f3f6f6"),("risk-mid/fondo","#7d5200","#f3f6f6"),("risk-low/fondo","#1f7a4d","#f3f6f6"),("info/fondo","#1f5f99","#f3f6f6"),("ambar/fondo (solo decorativo)","#f2bc69","#f3f6f6")]}
for k,pp in pairs.items():
    for n,a,b in pp:
        r=cr(a,b); log(f"- {k} {n}: {r:.2f}:1 {'AA texto normal' if r>=4.5 else ('solo texto grande/UI (>=3)' if r>=3 else 'NO CUMPLE')}")
open("docs/design/tests/results.md","w",encoding="utf-8").write("# Resultados de pruebas automaticas (Paso A)\n\nGenerado por `tools/design_checks.py`. Entorno: Chromium headless via Playwright, servidor local, sin red externa. Datos sinteticos.\n\n"+"\n".join(out)+"\n")
