# design-lab

Borradores de la Fase II (identidad visual). Issue #5. No forman parte del sitio publicado: las páginas llevan `noindex`, no están en `sitemap.xml` y la rama no se publica.

- `concepto-a/`: Informe. Editorial, papel verde salvia y tinta, titulares en el margen izquierdo.
- `concepto-b/`: Tablero. Riel lateral, consola de datos, petróleo y ámbar.
- `fonts/`: familias con licencia SIL OFL 1.1, subconjunto latino, autoalojadas (sin Google Fonts). Licencias incluidas.

Para verlos en local, desde la raíz del repositorio:

    python3 -m http.server 8765 --bind 127.0.0.1
    # http://127.0.0.1:8765/design-lab/concepto-a/  y  /concepto-b/

Pruebas: `python3 -I tools/design_checks.py` (requiere Playwright y el servidor anterior). Resultados en `docs/design/tests/results.md`.
Benchmark y decisiones: `docs/design/benchmark.md`. Sistema provisional: `DESIGN.md`.
