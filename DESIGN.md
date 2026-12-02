# Quórum Risk — Design system 0.2.0 (provisional)

Issue #7 / Phase II.1. Approved decision: concept 3 angular Q embracing three ascending bars. Reject atom. The concept shape is approved; the SVG is a manually redrawn scalable interpretation of the approved raster, pending final visual sign-off. No original raster committed in this pass. Wordmark typography, color and first view are provisional. No production rollout. Prior draft #6 is not the approved direction. Governance: AGENTS.md in PR #4 until merged.

## Identity
Consulting firm, not an AI tool or an app. Premium, direct, recognizable. Keep the Q open and internal bars distinct. No shields, atom, gradient inside the mark, stock imagery or invented credentials. Primary symbols in design-lab/phase2-1/brand/ (light/dark/monochrome, 3 accents, provisional horizontal lockup and favicon). SVG scales at any resolution. Do not alter geometry. At small sizes check internal spacing; use monochrome if needed. Maintain clear space about one bar width on all sides. The wordmark currently uses live system-font text, not a finalized outlined typeface. No personal metadata.

## Palette — evaluation only
| Token | HEX | Use |
|---|---|---|
| Ink | #15191D | primary type / Q |
| Night | #192A36 | data exhibit |
| White | #FFFFFF | header / light text |
| Paper | #F5F6F7 | canvas |
| Muted | #505B64 | supporting copy |
| Line | #DFE3E5 | dividers |
| A amber | #D99A2B | accent |
| B orange | #E67E22 | accent, preferred |
| C copper | #C96A2B | accent |

B recommended: more legible at a glance, warmer and more contemporary, without fluorescent neon. A is conservative and closer to old gold; C is heavier and risks earthy/industrial associations. Accent is a small signal (button, Q bars, data bars), not entire background. Button text dark #141414. Darker accent focus tokens: A #875A04, B #9A440B, C #943D13. Never encode risk by color alone. Data exhibit uses numeric values and explicit actions.

## Typography and spatial rules
System Arial/Helvetica/sans-serif for this test, no network font. Wordmark 24px bold (22 mobile), headline 84px max / 39–44 mobile, body 19 desktop / 15–16 mobile, table 14/12. No editorial serif in this prototype. Max width 1280, desktop side margins 56+, mobile 16. Spacing 4/8/12/16/24/32/40/56. Buttons pill (999px) and 44–50px min height. Data exhibit radius 24px desktop/19px mobile. One strong dark data module; not a wall of cards. Refined white-to-paper background only; no decorative gradients or glass effects. Clear top navigation, keyboard focus and accessible mobile disclosure.

## Implementation
Single isolated HTML prototype: design-lab/phase2-1/index.html. One composition, query accent=a/b/c; default B. Original hero copy, priority values and link destinations kept. Internal destinations normalized to absolute corporate URLs for isolated preview. Do not change index.html, production assets, checkout/chequeo, APIs, lead capture, services, prices, SEO, or deployment in this phase. No new dependencies in the prototype. Any later rollout requires approved palette and owner sign-off; synchronize token CSS and this document. Do not promote to 1.0.0 until approved.

## Visual reference
Design decision recorded on #7. This phase uses the requested Apple-style hierarchy, space, rounded controls and enterprise consulting restraint, without copying third-party brand assets. The previous PR #6 studied market references; the proposed full-site A/B layouts were rejected. No additional competitive benchmark or external skills execution claimed in this pass.

## Archived approved concept
`design-lab/phase2-1/brand/reference-concept3-outlined.svg` is a contour trace of the original third concept primary lockup, including the original serif wordmark as vector outlines. It is an archived visual reference (flat colors, simplified contour geometry), not the original raster pixels, and not the proposed sans-serif website lockup. It preserves the founder's source direction for all developers.
