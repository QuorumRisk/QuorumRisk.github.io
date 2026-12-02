# Validation record — 2026-12-02

Locally rendered prototype using Python Playwright with system Chromium, page.set_content, device scale 1. Six runs: A/B/C x 1440×900 and 390×844. All passed no horizontal overflow, single h1, four simulated rows, zero page errors and zero external HTTP requests on initial load. Tab reaches skip link; mobile menu opens with Enter. Full document height: 944px desktop, 873px mobile for each color; screenshots are full prototype (slightly taller than viewport). No live clicks or lead writes. Color contrast calculation and broader browser/assistive technology tests are separate; no full WCAG conformance claim. Full production regression is excluded until rollout. Local screenshots not committed as binaries; use capture.py to reproduce. No production page modified.

## Contrast — numeric sRGB calculation
Button label #141414 against A/B/C: 7.55:1 / 6.47:1 / 4.90:1. Accent against dark exhibit #192A36: 6.04:1 / 5.17:1 / 3.91:1. Against bar track #495A65: 2.93:1 / 2.51:1 / 1.90:1. Bars duplicate visible numeric values; not sole indicator. Improve bar-track contrast if selected for rollout; no full WCAG conformance claim.
