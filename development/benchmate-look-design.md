# Modern responsive redesign in the BenchMate look: design

Status: **waiting for approval** (2026-12-04). Replaces `tools-13-look-spec.md` / `tools-13-look-plan.md` and `tools-ui-migration-plan.md`.

## Intent

The public site should look and behave like one family with BenchMate, and work well on a phone, an iPad and a desktop. Content and features stay as they are.

**Not in scope:** profile, recipe and knowledge content; `catalog.json` logic; sending to the machine; a framework or build step; new features.

## Approaches considered

| Approach | Trade-off |
|---|---|
| A. Swap the colour and font tokens only | Smallest, but the layout problems stay. |
| **B. BenchMate tokens + one shared component stylesheet, page layouts reworked (chosen)** | Medium work; every page gets the same buttons, fields, panels and dialogs, and the per-page inline styles shrink. |
| C. Rebuild as a single-page app | Breaks the static, dependency-free site for no gain. |

The look (BenchMate) was chosen by the owner. B is the builder's call.

## Look

- Source (read only): `benchmate/benchmate-1.5/web/theme.css` and `web/fonts/`. Only the tokens and rules this site uses are copied, with a header comment naming the source.
- Espresso (dark) and Porcelain (light) themes, green accent for actions and selection only, data colours for pressure / flow / temperature / weight.
- Figtree for text, Newsreader for headings and figures; the four woff2 files and their OFL licences are copied. The Barlow files are deleted.
- Radius 8 px (panel) / 6 px (item, control); sentence-case labels.
- Theme default follows the system; storage key `gm-theme`, the old `gaggimate-theme` value is taken over once. A header button opens Light / Dark / System.

## Layout

Breakpoints: phone up to 760 px, tablet up to 1100 px, desktop above.

| Where | Design |
|---|---|
| Navigation | Desktop: the seven text links in the top bar. Tablet: top bar with Menu. Phone: bottom bar with Katalógus, Kereső, Összehasonlítás, Tudásbázis and Menu (the rest). |
| Catalogue | Fluid card grid (1 / 2 / 3 columns). Card: name, process and tags, dose → yield, temperature, time, mini chart, actions. On a phone the filters fold behind a "Szűrők" button. |
| Profile | Desktop: chart and phases on the left, brew values and actions in a side panel. Phone: variants are a row of wrapping chips and one value list is shown, so there is no sideways scroll. |
| Compare | Two selectors, the chart, then tables that fit the width (label above the two values on a phone). |
| Brew mode | Large figures, a heading, a clear way back; landscape phone uses two columns. |
| Finder, water, documents, knowledge, add profile, offline | Same components; forms in one column on a phone. |
| Shot viewer | Colours, fonts and header only; no change to how it works. Done last. |

## Fixes carried by the redesign

- Touch targets at least 44 px on touch devices.
- Text contrast at least 4.5:1 in both themes, nothing under 12 px.
- The Markdown reader becomes a `<dialog>`: focus moves in, stays in and returns.
- Every field has a label.
- Decimal comma everywhere (brew ratio, compare ratio).
- One `h1` per page; a profile or brew page without a valid `?id=` links back to the catalogue.

## Also changes

PWA colours and icons (`tools/generate_icons.py`), `sw.js` asset list and cache version, `site-nav.js` / `site-nav.css` (replaced by one shell script and stylesheet), `CLAUDE.md`, `README.md`, `CHANGELOG.md`. `index.html` has its own inline copy of the `profile-common.js` helpers: both are kept in step.

## Constraints

- `main` is the live GitHub Pages site: work on a branch, merge only when the owner has seen it. Commit and push only on request.
- No request leaves the site for fonts or scripts.
- Tests and screenshots block every host but the local server (`gaggimate.local` is the real machine).

## Verification

- `python tools/validate_repo.py`, `python tools/build_catalog.py --check`.
- A browser check at 1280x800, 440x956, 956x440, 820x1180 and 1180x820 in both themes: no sideways scroll, no console errors, 44 px targets on touch, contrast.
- Keyboard walk through navigation, dialogs and the theme choice; offline load after one visit.
- The per-coffee accent colours of `catalog.json` are looked at on both backgrounds.
- Real iOS Safari can only be confirmed on the device.

## Left to the builder

Spacing, the exact card arrangement, icons (inline SVG), the order of the work.
