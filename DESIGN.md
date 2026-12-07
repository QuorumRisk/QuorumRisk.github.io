# Quórum Risk: design system 0.4.0 (implemented, pending audit)

Status: implemented on `feat/9-premium-visual-redesign` (issue #9). The founder approved the visual direction. Final review of colour and type, the independent audit and the release decision are still open. Nothing here is published until the founder merges. Replaces the 0.3.0 implementation candidate and the aesthetic explorations #5/#6 and #7/#8, whose history stays on record. Governance: AGENTS.md from PR #4 until merged.

## 1. Brand

Boutique financial and data-science consultancy, not a SaaS product or a shop. Institutional authority, careful craft, analytical clarity, restrained depth.

- Mark: angular Q around three rising data bars. Use the SVG files in `assets/brand/`; do not redraw it.
  - `q-yellow-light.svg` (dark Q, amber bars): header on light backgrounds.
  - `q-yellow-dark.svg` (light Q, amber bars): footers and dark surfaces.
  - `favicon.svg`: white Q and amber bars on a navy rounded square.
  - `assets/quorum-icon.svg` is the previous icon, kept but no longer referenced.
- The mark stays small in navigation. It is never a hero object.
- Wordmark: live text "Quórum Risk" in Manrope.

## 2. Visual language

- Two-column hero: original copy on the left, original illustrative priority table on the right.
- Pearl and cool grey canvas with overlapping sets (large intersecting ellipses), localized warm light at some intersections and soft atmospheric colour.
- Deep navy analytics module with an optical rim, contact shadow and ambient shadow.
- Sections hand over with gradients, not hard rules. Dense reading areas use quiet surfaces.
- Not used: industrial mesh, marble, mountains, 3D charts, particle circuits, giant logos, stock icon strips.

## 3. Tokens

Defined once in `assets/system.css`. Pages never redefine them.

| Group | Values |
|---|---|
| Ink and text | `--ink #0c2037`, `--text #13283b`, `--text-soft #2c3f55`, `--muted #46566a` |
| Navy | `--navy #102b42`, `--navy-deep #091b2d` |
| Canvas | `--paper #f5f3f2`, `--pearl` / `--surface #fdfcfb`, `--mist #e9ebf0`, `--line` navy at 12% |
| Accent (provisional) | `--accent #ffb800`, `--accent-hi #ffe29a`, `--accent-lo #e89a00` |
| Accent on light | `--accent-text #995600` (small text), `--accent-display #b36b00` (large headline only) |
| On dark | `--on-dark #fff`, `--on-dark-muted #c3d2e0`, `--on-dark-accent #ffd36b`, `--line-dark` |
| Materials | `--fill-navy`, `--rim-navy`, `--fill-glass`, `--fill-gold`, `--fill-pearl` |
| Shadows | `--shadow-soft`, `--shadow-raised`, `--shadow-exhibit`, `--shadow-gold(-hover)`, `--shadow-pearl(-hover)` |
| Shape | `--r-pill 999px`, `--r-panel 26px`, `--r-card 20px`, `--r-field 12px` |
| Rhythm | `--wrap 1240px`; `--gutter` 40 / 28 / 20; `--section` 96 / 76 / 60 (desktop, 920 and below, 580 and below) |
| Motion | `--t 200ms`, `--ease cubic-bezier(.2,.7,.2,1)` |

The amber is the reference value and stays provisional until the founder approves it. Copper is rejected; yellow is preferred over orange. Dark labels go on amber buttons. Risk is never encoded by colour alone.

## 4. Typography

- Manrope, variable weight 400 to 800, loaded from Google Fonts with `display=swap`. Fallback: system UI stack.
- Headlines 800 with negative tracking; body 400, 16px, line height 1.65.
- Why not self-hosted: the privacy page states that fonts are loaded from Google Fonts, and legal text was out of scope for this change.
- DM Sans and Fraunces are no longer requested.

## 5. Components

- Buttons (`.button`, `.header-cta`, `.qc-btn-ghost`): pill, glossy amber or pearl fill, localized specular layer, contact plus diffuse shadow. Hover lifts 2px, deepens the shadow and moves the highlight; active presses back; disabled is flat at 50%. Glass variant on dark surfaces. Minimum height 44px or more.
- Hover rules live inside `@media (hover: hover)` so touch devices do not keep a stuck state.
- Focus: 3px outline, ink on light and `--accent-hi` on dark.
- Header: translucent with backdrop blur. It is the only blur on the site. Its geometry does not depend on the language: every label (navigation links, "Menú", meeting button) carries its translation in `data-alt`, and an invisible copy reserves the width of the longer one, so logo, links, selector and button keep the same coordinates in ES and EN. Navigation collapses into the "Menú" disclosure at 1180px and below on every page. At 1100px and below the header tightens its spacing. On portrait phones (460px and below) it uses two rows: brand, menu and language, then the meeting button at full width.
- Language selector: segmented ES/EN control, both options always visible, navy indicator that slides between them (`assets/language.css`). `assets/language.js` switches informational pages in the same document (URL, history, metadata, reading position and open FAQ groups preserved); the data check navigates normally and asks before discarding an analysis. Without JavaScript the options are ordinary links.
- Analytics module: navy gradient, optical rim, thin row separators, amber bars, original simulated data and label. On small screens each row becomes a grid and keeps its column label.
- Cards and panels: glass or pearl with soft shadow. Dark panels for team, confidentiality, contact and closing calls to action.
- Chequeo: navy upload module, light result cards. On-screen overrides are scoped to `#qc-report`.

## 6. Files

| File | Scope |
|---|---|
| `assets/system.css` | Tokens, base, header, menu, buttons, footer, shared media queries |
| `assets/home.css` | Home composition |
| `assets/secondary.css` | Services, cases, privacy |
| `assets/chequeo.css` | Data check page |
| `assets/ui/sets-light.svg`, `sets-dark.svg`, `sets-soft.svg` | Backgrounds, static, no filters, about 10 KB each |
| `docs/design/tools/make_sets.py` | Generates the three backgrounds (run from the repository root) |

Breakpoints: 1180 (navigation), 1100, 920, 580, 460 (two-row header), 360. Reduced motion is handled in the stylesheets and in `language.js`; there is no decorative JavaScript.

## 7. Documented exceptions

- The downloaded quality report keeps its previous look. It is built from `<style id="qc-css">` and the report markup by the functional script, and both stayed untouched.
- `collections-intelligence/` has a strict content security policy, so its styles are inline and it uses the system font. The policy did not change.
- `reference-style.svg` guides style only. The original HTML is the source of truth for copy, order and data.

## 8. Assets and licences

- Manrope: Copyright 2018 The Manrope Project Authors (https://github.com/googlefonts/manrope), SIL Open Font License 1.1. No font files are stored in this repository.
- Background artwork: original, generated by `make_sets.py`.
- Q mark and variants: `assets/brand/`, prepared for this redesign and approved by the founder.
- No stock images, icon libraries or third-party CSS.

## 9. Content and functional invariants

Source of truth: `main` at `ff20288be576dc51b0af0ce5904f8a716a41ae6c`. Keep all commercial copy, headings, section order, lists, FAQ structure, prices, navigation, calls to action, URLs, datasets and case claims. The technical demo is not a client result. Values or text from image mock-ups are not approved. Keep the existing scripts, data handling, Apps Script endpoint, consent and registration logic. Never send file names, rows, financial results or unsent fields.

## 10. Validation

Tests live in `docs/design/tests/` and compare against the source commit; results are in `docs/design/evidence/results/` and before/after captures in `docs/design/evidence/`. Run them again after any visual change. They use Chromium only, local copies of the fonts, synthetic data and a simulated registration service. They are not a WCAG conformance claim.
