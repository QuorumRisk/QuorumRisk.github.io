"""Regresión del chequeo y del registro: original vs rediseño, mismos datos sintéticos.

El servicio de registro está simulado: ninguna petición llega a Apps Script.
"""
import json
import pathlib
import re
import tempfile

from playwright.sync_api import sync_playwright

import harness as H

TMP = pathlib.Path(tempfile.mkdtemp(prefix="qr-chequeo-"))
CSV = TMP / "cartera-sintetica.csv"
CSV.write_text(
    "Factura;Código cliente;Fecha emisión;Fecha vencimiento;Saldo;Correo\n"
    + "".join(f"FV-{i};CLI-{i % 7:04d};01/0{1 + i % 9}/2026;01/1{i % 3}/2026;{(i * 37) % 900 + 100}.000;x{i}@prueba.example\n" for i in range(60))
    + "FV-1;CLI-0001;31/02/2026;01/01/2025;-5.000;\n",
    encoding="utf-8")
EMPTY = TMP / "vacio.csv"
EMPTY.write_text("", encoding="utf-8")
XLSX = TMP / "sintetico.xlsx"
XLSX.write_bytes(b"PK\x03\x04no-es-un-libro-real")
SYNTHETIC = {"email": "prueba-sintetica@example.com", "name": "Registro de prueba", "company": "Empresa Ficticia"}


def run(browser, root, label):
    context, page = H.new_page(browser, 1280, accept_downloads=True)
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    mode = {"value": "ok"}
    sent, seen = [], []
    page.on("request", lambda r: seen.append((r.method, r.url)))

    def endpoint(route):
        sent.append({"method": route.request.method, "url": route.request.url, "body": route.request.post_data,
                     "content_type": route.request.headers.get("content-type")})
        if mode["value"] == "abort":
            return route.abort()
        route.fulfill(status=500 if mode["value"] == "500" else 200, content_type="application/json",
                      headers={"Access-Control-Allow-Origin": "*"},
                      body=json.dumps({"ok": mode["value"] == "ok"}))

    page.route("https://script.google.com/**", endpoint)
    out = {}
    H.goto(page, root + "/chequeo/")
    out["inicio: resultados ocultos"] = page.is_hidden("#qc-results") and page.is_hidden("#qc-cta")

    page.set_input_files("#qc-file", str(EMPTY))
    page.wait_for_selector("#qc-status.is-error")
    out["archivo vacío"] = page.inner_text("#qc-status")

    page.set_input_files("#qc-file", str(XLSX))
    page.wait_for_function("document.querySelector('#qc-status').className.includes('is-error') && /Excel/.test(document.querySelector('#qc-status').textContent)")
    out["Excel sin librería disponible"] = page.inner_text("#qc-status")

    page.set_input_files("#qc-file", str(CSV))
    page.wait_for_selector("#qc-report .qc-metrics")
    page.wait_for_selector("#qc-status.is-ok")
    out["estado CSV"] = page.inner_text("#qc-status")
    out["informe CSV"] = page.text_content("#qc-report")

    page.click("#qc-sample")
    page.wait_for_function("/1\\.218/.test(document.querySelector('#qc-status').textContent)")
    out["informe ejemplo"] = page.text_content("#qc-report")
    out["variables"] = page.locator(".qc-var").count()
    page.locator(".qc-var summary").first.click()
    out["detalle de variable abre"] = page.locator(".qc-var").first.evaluate("e => e.open")
    out["mailto"] = page.get_attribute("#qc-mail", "href")
    out["botones bloqueados antes del registro"] = page.is_disabled("#qc-download") and page.is_disabled("#qc-copy")

    submit = "#qc-lead button[type=submit]"
    page.click(submit)
    out["vacío: sin petición"] = len(sent) == 0
    page.fill("input[name=email]", "correo-mal")
    page.check("input[name=privacy]")
    page.click(submit)
    out["correo inválido: sin petición"] = len(sent) == 0
    page.fill("input[name=email]", SYNTHETIC["email"])
    page.fill("input[name=name]", SYNTHETIC["name"])
    page.fill("input[name=company]", SYNTHETIC["company"])
    page.uncheck("input[name=privacy]")
    page.click(submit)
    out["sin aceptar privacidad: sin petición"] = len(sent) == 0
    page.check("input[name=privacy]")

    for failing in ("rechazo", "500", "abort"):
        mode["value"] = failing
        before = len(sent)
        page.click(submit)
        page.wait_for_function("/No pudimos confirmar/.test(document.querySelector('#qc-lead-status').textContent)")
        out[f"fallo {failing}"] = (len(sent) == before + 1, page.inner_text("#qc-lead-status"),
                                   page.is_disabled("#qc-download"), page.is_disabled("#qc-copy"), page.is_enabled(submit))
        page.evaluate("document.querySelector('#qc-lead-status').textContent = ''")

    mode["value"] = "ok"
    page.click(submit)
    page.wait_for_selector("#qc-lead-ok:not([hidden])")
    out["éxito: formulario oculto"] = page.is_hidden("#qc-lead")
    out["éxito: botones habilitados"] = page.is_enabled("#qc-download") and page.is_enabled("#qc-copy")
    out["éxito: foco en descargar"] = page.evaluate("document.activeElement.id")
    payload = json.loads(sent[-1]["body"])
    out["petición"] = (sent[-1]["method"], sent[-1]["url"], sent[-1]["content_type"], payload)

    page.click("#qc-copy")
    page.wait_for_function("document.querySelector('#qc-status').textContent === 'Resumen copiado.'")
    out["resumen copiado"] = page.evaluate("navigator.clipboard.readText()")
    with page.expect_download() as info:
        page.click("#qc-download")
    target = TMP / f"{label}.html"
    info.value.save_as(target)
    out["informe descargado"] = target.read_text(encoding="utf-8")

    out["arrastre"] = page.evaluate("""() => { const d = document.getElementById('qc-drop');
        d.dispatchEvent(new DragEvent('dragover', {bubbles: true, cancelable: true}));
        const on = d.classList.contains('is-over');
        d.dispatchEvent(new DragEvent('dragleave', {bubbles: true, cancelable: true}));
        return [on, d.classList.contains('is-over')]; }""")
    out["errores JS"] = list(page.errors)
    external = [(m, u) for m, u in seen if not re.match(r"(http://127\.0\.0\.1|blob:|data:)", u)]
    leaked = [r for r in sent if re.search(r"CLI-|FV-|cartera-sintetica|prueba\.example|Saldo", r["body"] or "")]
    out["destinos externos"] = sorted({re.sub(r"^https://([^/]+).*", r"\1", u) for _, u in external})
    out["datos del archivo en peticiones"] = len(leaked)
    context.close()
    return out


base, new = H.servers()
with sync_playwright() as p:
    browser = H.launch(p)
    a, b = run(browser, base, "antes"), run(browser, new, "despues")
    browser.close()

for key in a:
    H.check(a[key] == b[key], f"igual al original: {key}", "" if a[key] == b[key] else f"{str(a[key])[:140]} != {str(b[key])[:140]}")

H.check(b["inicio: resultados ocultos"], "resultados ocultos antes de cargar")
H.check(b["botones bloqueados antes del registro"], "descargar y copiar bloqueados antes de confirmar el registro")
H.check(all(b[k] for k in ("vacío: sin petición", "correo inválido: sin petición", "sin aceptar privacidad: sin petición")),
        "registro inválido o sin consentimiento no envía nada")
for failing in ("rechazo", "500", "abort"):
    sent_once, _, d, c, retry = b[f"fallo {failing}"]
    H.check(sent_once and d and c and retry, f"fallo del servicio ({failing}): sigue bloqueado y permite reintentar")
payload = b["petición"][3]
H.check(sorted(payload) == ["company", "email", "marketing", "name", "privacy", "website"], "el registro envía solo los 6 campos del formulario", str(sorted(payload)))
H.check(payload["privacy"] is True and payload["marketing"] is False and payload["website"] == "", "privacidad aceptada, marketing separado y no marcado")
H.check(b["datos del archivo en peticiones"] == 0, "ningún dato del archivo en las peticiones")
H.check(not b["errores JS"], "sin errores de JavaScript", str(b["errores JS"]))
print("     destinos externos pedidos (todos interceptados):", b["destinos externos"])
print("     informe descargado:", len(b["informe descargado"]), "caracteres; resumen:", len(b["resumen copiado"]))
H.finish()
