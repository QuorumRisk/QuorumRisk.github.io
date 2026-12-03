# Fase II.3 — execution handoff (issue #9)

Founder approved the aesthetic of the final vertical mockup: luminous overlapping sets, bright pale atmospheric page, deep navy data module, soft optical rims and shadows, yellow pill CTA, strong sans typography, coherent transitions between sections. The reference is a STYLE approval, not a content approval. Preserve all current copy and original structure. Earlier A/B layouts, giant logo, mini service icons under CTAs, mountain-style 3D charts and decorative numbers rejected. Original screenshot generated in chat is not available to this connector as transferable binary; reference-style.svg is a manually reconstructed visual guide, not original pixels. Read DESIGN.md and the approved decision history in #7, #8. All implementation decisions and handoff are here so no private chats or files need to be exchanged.

## Git state
- Baseline and recovery: ff20288be576dc51b0af0ce5904f8a716a41ae6c / baseline/pre-redesign-20261202.
- Working branch: feat/9-premium-visual-redesign.
- Open draft PR for this branch; do not create overlapping branch or duplicate PR.
- AGENTS.md currently lives in PR #4, branch alexa/dev-protocol. Read it. Do not merge it as part of this task.
- Prior drafts #6 and #8 are archived exploration, not production changes. Use only approved Q assets copied here.
- Claim #9 before writing. Refresh branch/head. No other developer should modify this branch while implementation is active.

## Execution
1. Inspect all actual main pages, CSS and scripts; inventory baseline copy, links and behavior. 
2. Implement the single approved visual direction using shared tokens and assets. No more design alternatives. Reference-style.svg is illustrative; original HTML is source of truth for text and layout sections. Use full original hero paragraph and the original table.
3. Apply consistent style across home, services, cases, privacy, chequeo (CSS-only changes to functional tools wherever possible). No new content, no changes to service/pricing/nav/FAQ structure.
4. Run Playwright or equivalent real-browser regression with local synthetic fixtures and mock registration. Preserve private data and production systems.
5. Store screenshots, tests, license records and updated DESIGN.md in the branch; record before/after, exact head, unresolved issues in existing PR. Release ownership for independent GPT review.

No paid resources. Do not deploy, merge, rewrite history, or make administrative changes. If an issue outside scope arises, document it. Source of truth is GitHub.
