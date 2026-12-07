# UX #14 — capítulos visuales

Base: cf9d9f09b6943ada1e5955c6eb8aa2b93d6445b6. Production scope: index.html and assets/home.css only; no scripts, tokens, dashboard data, visual assets or interior pages changed.

Desktop: hero min-height = stable viewport minus 81px sticky header, grid centering, responsive vertical padding. The next section begins after the fold; content can grow, particularly at low heights or zoom. No scroll snapping or fixed section height. Mobile/tablet: natural vertical flow, reduced hero spacing, explicit gap before chapter two, consistent section spacing for how/contact. No hidden text, altered font sizes or new controls. Long chapters (services, FAQ, etc.) remain natural-height.

Acceptance: compare actual Chromium before/after at the required dimensions and extra narrow/short screens, inspect full scroll and chapter transitions, verify content and links, no clipping/overflow, mobile menu/FAQ keyboard, anchor offsets. Test runner: docs/design/tests/test_chapters.py. No lead submission or outside requests except original font origins. Local server only. Evidence pending real browser execution; not an independent audit. No publish/merge authorized yet.

## Follow-up: mobile product-first reading order
The founder found the repeated meeting CTA before the product distracting on mobile. Preserve the header CTA; move the original hero action group and microcopy intact to a sibling immediately after the dashboard in the DOM. On desktop, CSS grid keeps the existing two-column composition (intro + actions on the left, sample on the right). On tablet/mobile, reading order is intro, dashboard, actions, chapter two. No link, text, table, background, font, script or color changes. The first CSS-only run succeeded (13 viewport pairs, zero failures); the mobile-order revision also passed run 47911167384.

## Founder-approved copy reductions
Remove exactly the homepage footer illustrative-results sentence, the closing contact card microcopy, and the entire team tools label/list. Keep the case-local demonstration disclaimer and confidentiality section unchanged. Keep the location line, all links and original CTA text. Remove unused team-toolset/contact micro styles; align footer columns, tighten mobile team and contact rhythm, and preserve email spacing. Tests compare the exact permitted deletions against baseline and capture team/contact/footer at desktop/tablet/mobile widths. No other content changes. Publication remains subject to review.
