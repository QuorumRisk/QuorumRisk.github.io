"""Utilidades comunes de las pruebas del rediseño (issue #9).

Uso de cualquier prueba, desde la raíz del repositorio:

    git worktree add --detach /tmp/qr-base ff20288be576dc51b0af0ce5904f8a716a41ae6c
    export QR_BASELINE=/tmp/qr-base
    export QR_FONTS=/ruta/a/google-fonts/ofl   # opcional: manrope/, dmsans/, fraunces/
    python3 docs/design/tests/test_equivalence.py

Requiere Playwright para Python y Chromium. Ninguna petición sale a Internet:
las tipografías se sirven desde QR_FONTS y todo otro destino externo se bloquea
y queda anotado en EXTERNAL.
"""
import functools
import glob
import http.server
import os
import pathlib
import sys
import threading
import urllib.parse

NEW_DIR = pathlib.Path(__file__).resolve().parents[3]
BASE_DIR = pathlib.Path(os.environ.get("QR_BASELINE", "/tmp/qr-base"))
FONTS_DIR = os.environ.get("QR_FONTS", "")
FAMILIES = {"Manrope": ("manrope", "200 800"), "DM Sans": ("dmsans", "100 1000"), "Fraunces": ("fraunces", "100 900")}

PAGES = [
    ("home", "/"),
    ("chequeo", "/chequeo/"),
    ("chequeo-ejemplo", "/chequeo/?ejemplo=1"),
    ("prediccion-de-mora", "/prediccion-de-mora/"),
    ("recuperacion-morosa", "/recuperacion-de-cartera-morosa/"),
    ("diagnostico-tablero", "/diagnostico-y-tablero-de-cartera/"),
    ("auditoria", "/auditoria-de-modelos/"),
    ("caso-alerta", "/casos/alerta-temprana/"),
    ("caso-recuperacion", "/casos/recuperacion-de-cartera/"),
    ("privacidad", "/privacidad/"),
    ("collections", "/collections-intelligence/"),
]

EXTERNAL = []
FAILURES = []


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILURES.append(label)
    return ok


def finish():
    print(f"\n{len(FAILURES)} fallo(s)")
    sys.exit(1 if FAILURES else 0)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    handler = functools.partial(_Quiet, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


def servers():
    assert (BASE_DIR / "index.html").exists(), f"Falta la línea base en {BASE_DIR} (ver cabecera de harness.py)"
    return serve(BASE_DIR), serve(NEW_DIR)


def _font_file(folder):
    """Primer archivo redondo (nunca cursivo) de la familia."""
    for root in (FONTS_DIR, "/usr/share/fonts/truetype/google-fonts/ofl"):
        files = sorted(f for f in glob.glob(os.path.join(root, folder, "*.ttf")) if "Italic" not in os.path.basename(f))
        if root and files:
            return files[0]
    return None


def route(r):
    url = r.request.url
    host = urllib.parse.urlparse(url).hostname or ""
    cors = {"Access-Control-Allow-Origin": "*"}
    if host in ("127.0.0.1", "localhost") or url.startswith(("blob:", "data:")):
        return r.continue_()
    if host == "fonts.googleapis.com":
        query = urllib.parse.unquote_plus(url)
        css = "".join(
            "@font-face{font-family:'%s';font-weight:%s;font-display:swap;src:url(https://fonts.gstatic.com/qr/%s.ttf)}"
            % (name, weights, folder)
            for name, (folder, weights) in FAMILIES.items()
            if "family=" + name in query and _font_file(folder))
        return r.fulfill(status=200, content_type="text/css", body=css, headers=cors)
    if host == "fonts.gstatic.com":
        return r.fulfill(status=200, content_type="font/ttf", path=_font_file(url.rsplit("/", 1)[1][:-4]), headers=cors)
    EXTERNAL.append((r.request.method, url))
    return r.abort()


def launch(p):
    return p.chromium.launch(args=["--no-sandbox"])


def new_page(browser, width, height=900, **kwargs):
    context = browser.new_context(viewport={"width": width, "height": height}, **kwargs)
    context.route("**/*", route)
    page = context.new_page()
    page.errors = []
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    return context, page


def goto(page, url):
    page.goto(url, wait_until="load")
    page.evaluate("document.fonts.ready.then(() => true)")
    if "ejemplo=1" in url:
        page.wait_for_selector("#qc-report .qc-metrics")
        page.wait_for_timeout(700)
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.wait_for_timeout(250)
