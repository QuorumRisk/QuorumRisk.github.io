"""Genera las seis páginas del laboratorio a partir de la portada publicada.

Cada página es una copia exacta de /index.html en la que solo cambia el módulo
de la derecha de la primera vista (el bloque <div class="sample">). Así las
propuestas se ven sobre la primera vista real y no sobre una maqueta.

Uso, desde la raíz del repositorio:
    python3 design-lab/hero-dashboard/build.py
"""
import pathlib

LAB = pathlib.Path(__file__).resolve().parent
ROOT = LAB.parents[1]
BASE = "/design-lab/hero-dashboard"

VARIANTS = [
    ("control", "Control"),
    ("a-instrumento", "A. Instrumento"),
    ("b-escala", "B. Escala"),
    ("c-motor", "C. Motor"),
    ("d-agenda", "D. Agenda"),
    ("e-capas", "E. Capas"),
]

SOURCE = (ROOT / "index.html").read_text(encoding="utf-8")
START = SOURCE.index('      <div class="sample"')
END = SOURCE.index("    </div></section>", START)


def lab_bar(current):
    links = "".join(
        f'<a href="{BASE}/{slug}/"' + (' aria-current="page"' if slug == current else "") + f">{name}</a>"
        for slug, name in VARIANTS)
    return f'<nav class="lab-bar" aria-label="Opciones del laboratorio"><a href="{BASE}/">Resumen</a>{links}</nav>\n'


for slug, name in VARIANTS:
    folder = LAB / slug
    module = SOURCE[START:END] if slug == "control" else (folder / "module.html").read_text(encoding="utf-8")
    page = SOURCE[:START] + module + SOURCE[END:]

    head = ('<meta name="robots" content="noindex, nofollow">\n'
            "<script>if (/captura/.test(location.search)) document.documentElement.classList.add('lab-captura');</script>\n"
            f'<link rel="stylesheet" href="{BASE}/lab.css">\n')
    if (folder / "module.css").exists():
        head += f'<link rel="stylesheet" href="{BASE}/{slug}/module.css">\n'
    page = page.replace("</head>", head + "</head>", 1)

    tail = lab_bar(slug)
    if (folder / "module.js").exists():
        tail += f'<script src="{BASE}/{slug}/module.js" defer></script>\n'
    page = page.replace("</body>", tail + "</body>", 1)

    page = page.replace("<title>", f"<title>Laboratorio {name} | ", 1)
    (folder / "index.html").write_text(page, encoding="utf-8")
    print("ok", slug)
