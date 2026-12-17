# Quórum Risk: sitio web

Antes de cambiar algo, lee la gobernanza del repositorio en AGENTS.md (mientras no se fusione, está en el PR #4, rama `alexa/dev-protocol`) y revisa los issues y pull requests abiertos.

## Revisión con ECC antes de cada pull request

Agentes en `.claude/agents`, copiados de affaan-m/ECC (MIT, ver `.claude/ECC-NOTICE.md`):

- `seo-specialist`: títulos de 60 caracteres o menos, descripciones de 155 o menos, canonical, hreflang es, en y x-default, JSON-LD válido y Open Graph completo.
- `a11y-architect`: contraste, foco visible, textos alternativos y un solo h1 por página.
- `security-reviewer` y la skill `web-perimeter-owasp-2025-audit`: los archivos del chequeo nunca salen del navegador, nada de secretos en el repositorio, security.txt vigente. Las pruebas activas de esa skill solo se corren contra quorumrisk.co.
- `code-reviewer`: solo hallazgos con archivo, línea y escenario de falla concretos.

Verifica con la skill `verification-loop`: las pruebas de `docs/design/tests` que apliquen al cambio, con evidencia antes y después.

## Publicación

- `_config.yml` deja fuera del sitio publicado `docs/`, `DESIGN.md`, `README.md`, `CLAUDE.md` e `integracion-google/`. Si agregas documentación interna, súmala a esa lista.
- `.well-known/security.txt` vence el 2027-12-01: renuévalo antes.
