# UX #14 — capítulos visuales

Base: cf9d9f09b6943ada1e5955c6eb8aa2b93d6445b6. No changes to HTML, scripts, design tokens, dashboard data, visual assets, or interior pages. Production scope: only assets/home.css.

Desktop: hero min-height = stable viewport minus 81px sticky header, grid centering, responsive vertical padding. The next section begins after the fold; content can grow, particularly at low heights or zoom. No scroll snapping or fixed section height. Mobile/tablet: natural vertical flow, reduced hero spacing, explicit gap before chapter two, consistent section spacing for how/contact. No hidden text, altered font sizes or new controls. Long chapters (services, FAQ, etc.) remain natural-height.

Acceptance: compare actual Chromium before/after at the required dimensions and extra narrow/short screens, inspect full scroll and chapter transitions, verify content and links, no clipping/overflow, mobile menu/FAQ keyboard, anchor offsets. Test runner: docs/design/tests/test_chapters.py. No lead submission or outside requests except original font origins. Local server only. Evidence pending real browser execution; not an independent audit. No publish/merge authorized yet.