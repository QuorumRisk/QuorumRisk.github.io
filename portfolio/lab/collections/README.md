# Quórum Risk — Collections portfolio lab v0.1

Original interactive HTML proof of concept, **not a native Power BI file** and not the hero on production. No customer data or model results. The first four IDs/probabilities/actions reuse the existing homepage's illustrative example; all amounts, ages, sectors and remaining rows are fabricated for this standalone lab. Weighted balance is balance × illustrative probability; it is not a validated cash collection forecast.

## Open
From repository root, `python -m http.server 8080`, then `http://localhost:8080/portfolio/lab/collections/`. Filters, row detail, sorting and CSV export run locally. No external libraries, lead submission, or network calls. CSS uses local/system font fallback. Theme JSON and DAX are starters for later native Power BI conversion; no PBIP/PBIT/PBIX produced or Power BI Desktop validation claimed.

## Design provenance
- Bas Dohmen, [Build THIS! Report DESIGN in Power BI](https://www.youtube.com/watch?v=cYwioeHu_OU): general concepts described in public tutorial metadata (app-like report, KPI panels, navigation). Full video frames and downloadable source not inspected; no reproduction of his file or exact visual design.
- [Microsoft Skills for Fabric](https://github.com/microsoft/skills-for-fabric): public report design guidance; data-first purpose, hierarchy, chart encoding and layout contract. Consulted design/authoring documentation, not installed or executed CLI.
- Data Training terms https://datatraining.io/terms restrict reuse without permission or specific authorization. No third-party template, image, code or copyrighted asset copied. All implementation original; corporate Q SVG reused from repository.

## Native report next gate
Import CSV; define measures and theme; use PBIP/PBIR, validate with Microsoft report author CLI and capture actual Power BI Desktop render. Do not label a web demo as a Power BI report. Native validation pending Windows/Desktop or authorized service host. No paid service.

## Data model
One row per synthetic account; saldo_cop numeric, probabilidad_pct integer 0–100; segment and days late. Filters apply to every KPI and distribution; table sort and row selection; CSV exports the filtered rows. Baseline totals from the synthetic data: {"count":12,"balance":187700000,"expected":96757000,"high":3}. Static code review and metric calculation only, browser validation pending. No production rollout. Issue #11.