# BenchMate look, responsive redesign: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans (or superpowers:subagent-driven-development) to work through this task by task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** every page of the site looks like BenchMate and works well from 440 px to desktop.

**Architecture:** the static site stays as it is (no build, no framework). `theme.css` holds the copied BenchMate tokens and fonts, one new `app.css` replaces the three shared stylesheets, one new `site-shell.js` renders navigation and theme; page-only layout stays in each page.

**Tech stack:** HTML, CSS, vanilla JS; Python stdlib tools; Playwright (developer check only, not CI).

**Spec:** [benchmate-look-design.md](benchmate-look-design.md)

## Global constraints

- Source of the look, read only: `../benchmate/benchmate-1.5/web/theme.css` and `web/fonts/`. Nothing in `benchmate/` is changed. Copied parts carry a comment naming the source.
- Breakpoints: phone `max-width:760px`, tablet up to `1100px`, desktop above.
- Touch targets at least 44 px under `@media (pointer:coarse)`; text contrast at least 4.5:1 (3:1 for large text); no text under 12 px; no sideways scroll anywhere.
- One `h1` per page. Sentence-case labels. Decimal comma.
- No font or script is loaded from another host. Browser checks block every host but the local server (`gaggimate.local` is the real machine).
- Content, `catalog.json` logic and sending to the machine do not change.
- Work on the branch `redesign-benchmate-look`; never on `main` (the live site). Commit only if the owner allows it, never push unasked, no co-author trailer.
- The untracked `development/tools-*` files are left alone.

## Review focus

1. A returning visitor with `gaggimate-theme=dark` stored keeps the dark theme (task 3).
2. `localStorage` throws (private mode): every page still renders in the system theme (task 3).
3. A returning visitor with the old service worker gets the new shell, not a mix (task 10: cache names `v23`).
4. The coffee with the most variants and the longest names, at 440 px: wraps, no sideways scroll (tasks 5, 6).
5. A profile JSON that fails to load: the card and the profile page say so inside the layout (tasks 5, 6).

---

### Task 1: the browser check

**Files:** create `tools/check_ui.py`.

**Produces:** `python tools/check_ui.py [name ...] [--shots DIR]`; a name selects pages; exit 0 only with no failure; each failure is one line `page device theme: what`.

- [ ] Serve the repository with `http.server` on a free local port; Playwright Chromium with `service_workers='block'`; abort every request not to that port.
- [ ] Pages: `index`, `profile?id=burundi-mubuga`, `profile?id=<the entry with most variants in catalog.json>`, `profile` (no id), `brew?id=burundi-mubuga`, `compare`, `finder`, `water`, `documents`, `knowledge`, `add-profile`, `offline`, `shot-logs/shot-viewer`.
- [ ] Sizes 1280x800, 440x956, 956x440, 820x1180, 1180x820 (all but the first with touch); themes light and dark.
- [ ] Fail on: page wider than the viewport; any element with a horizontal scroll bar; page error or console error; on touch, a link, button, select, input or summary under 44 px high (inline links in `p`, `li`, `td` are exempt; a radio or checkbox is measured by its `label`); text contrast under the limits; text under 12 px (SVG text exempt); not exactly one `h1`; a visible field without a label or `aria-label`.
- [ ] Run it. Expected: FAIL, including the profile table scroll on 440 px and the light-theme error message contrast.

### Task 2: tokens, fonts, shared stylesheet

**Files:** replace `assets/css/theme.css`; create `assets/css/app.css`; delete `assets/css/catalog.css`, `site.css`, `site-nav.css` (their rules move into `app.css`); add `assets/fonts/{Figtree,Newsreader}-{latin,latin-ext}.woff2` and the two `LICENSE-*.txt`; delete the Barlow files and `OFL.txt`; update every page's `<link>`s, `manifest.json` colours (`#17110d`), `sw.js` `SHELL_ASSETS`.

**Produces:** the `--gm-*` tokens with BenchMate's values for `:root` (dark) and `:root[data-theme="light"]`; the old alias names (`--bg`, `--surface`, `--accent`, ...) defined once in `app.css`; classes `.topbar`, `.btn(.primary)`, `.icon-btn`, `.filter`, `.card`, `.pill`, `.status(.error|.ok)`, `.field`, `dialog`, `.md-body`.

- [ ] Copy tokens and `@font-face` blocks (paths `../fonts/`); radius 8 / 6; labels without uppercase.
- [ ] Build `app.css` from the three old files, dropping duplicates; `.btn`, `.icon-btn`, `.filter`, `select`, `input` get `min-height:44px` under `(pointer:coarse)`; nothing under 12 px.
- [ ] In `profile.html`, `brew.html`, `compare.html`, `finder.html`, `water.html` delete the inline rules that `app.css` now covers (buttons, topbar, status, pill, skip link).
- [ ] Run `python tools/validate_repo.py` (expected: exit 0) and `python tools/check_ui.py index documents` (expected: no contrast or font failures).

### Task 3: shell, navigation, theme

**Files:** create `assets/js/site-shell.js`; delete `assets/js/site-nav.js`; modify every page, `sw.js`, `tools/check_ui.py`.

**Produces:** `window.gmTheme = { get(): "system"|"light"|"dark", set(mode) }`; event `gm-theme-changed` on `document`; storage key `gm-theme`. Every page's `<head>` has the same small first-paint snippet that sets `data-theme` before the stylesheets apply.

- [ ] Add to the check: with `gaggimate-theme=dark` stored and a light system, the page is dark and `gm-theme` is `dark`; with `localStorage` throwing, no page error; at 440x956 a bottom bar holds Katalógus, Kereső, Összehasonlítás, Tudásbázis, Menü and covers no content at the page end; above 1100 px the seven links are in the top bar. Run: FAIL.
- [ ] Write `site-shell.js`: top links above 1100, Menü button below; phone bottom bar with `env(safe-area-inset-bottom)` and matching body padding; menu `<dialog>`; a header button opening a Világos / Sötét / Rendszer dialog. Existing header extras (water's language button, brew's back link) stay.
- [ ] Remove each page's `setTheme` / `preferredTheme` / `#themeBtn` code; redraw charts on `gm-theme-changed` where a page draws with resolved colours. The phone bar must not sit inside an element with `backdrop-filter`.
- [ ] Run `python tools/check_ui.py` for the new assertions (PASS) and `python tools/validate_repo.py`.

### Task 4: Markdown reader as a dialog

**Files:** modify `assets/js/md-modal.js`, `assets/css/app.css`, `tools/check_ui.py`.

**Consumes / produces:** `openMarkdown(file,title)` and `closeModal()` keep their signatures.

- [ ] Add to the check (documents page): opening a document puts focus inside an open `<dialog>`; Tab stays inside; Escape closes it; focus returns to the button that opened it. Run: FAIL.
- [ ] Use one `<dialog>` with `showModal()`; keep the opener and focus it on `close`; a nested link does not replace the stored opener. Full screen on phones, with the close button always visible.
- [ ] Run: PASS.

### Task 5: catalogue

**Files:** modify `index.html`, `assets/css/app.css`.

- [ ] Grid `repeat(auto-fill,minmax(min(100%,360px),1fr))`.
- [ ] Card order: process and kind, title, subtitle, origin, tags, variant select, four values, mini chart (always visible), phases in `details`, actions. Remove the row-syncing `toggle` listener if the cards no longer need it.
- [ ] Phone: search stays visible, a "Szűrők" button (`aria-expanded`) shows selects and chips; it shows the number of active filters; the URL parameters keep working.
- [ ] Label the search field. The coffee's `accent` colour is used only for the side stripe.
- [ ] Run `python tools/check_ui.py index`. Expected: PASS. Look at the screenshots in both themes.

### Task 6: profile page

**Files:** modify `profile.html`.

- [ ] Above 1100 px two columns: chart, phases, recipe, history on the left; brew values and actions in a sticky right column.
- [ ] Up to 760 px, by CSS on the existing table: the head's variant buttons wrap as chips (all reachable), and only the `.is-active` value column shows beside the row labels.
- [ ] Headings inside the recipe and changelog Markdown are lowered two levels so the page keeps one `h1`.
- [ ] No or unknown `?id=`: the error message has a heading and a button back to the catalogue.
- [ ] The send dialog uses the shared dialog and field styles; its logic is not touched.
- [ ] Run `python tools/check_ui.py profile`. Expected: PASS.

### Task 7: compare and brew mode

**Files:** modify `compare.html`, `brew.html`, `assets/js/profile-common.js`, `tools/check_ui.py`.

**Produces:** `formatRatio(ratio: number): string` in `profile-common.js`, returning `"1:" + formatNumber(ratio,2)`.

- [ ] Add to the check: neither page's ratio text matches `/1:\d+\.\d/`. Run: FAIL.
- [ ] Use `formatRatio` in both pages.
- [ ] Compare: the two pickers side by side from 761 px; on phones each table row shows its label on its own line above the two values.
- [ ] Brew: the coffee name is the `h1`; large figures in `--gm-font-display`; a visible back button; at 956x440 two columns (figures and checklist).
- [ ] Brew without a valid `?id=`: a heading, the message and a button back to the catalogue.
- [ ] Run `python tools/check_ui.py compare brew`. Expected: PASS.

### Task 8: the remaining pages

**Files:** modify `finder.html`, `water.html`, `documents.html`, `knowledge.html`, `add-profile.html`, `offline.html`.

- [ ] Shared components only; forms in one column on phones; radio and checkbox labels 44 px high on touch.
- [ ] Label `#altitude`, `#variety` and the knowledge search.
- [ ] Run `python tools/check_ui.py finder water documents knowledge add-profile offline`. Expected: PASS.

### Task 9: shot viewer

**Files:** modify `shot-logs/shot-viewer.html`.

- [ ] Link `../assets/css/theme.css` and `app.css` and `../assets/js/site-shell.js`; replace its own palette by aliases onto `--gm-*` (`--teal` → `--gm-flow`, `--danger` → `--gm-crit`); remove the background gradient. The script is not changed.
- [ ] `site-shell.js` resolves its links from its own script URL, so they work from the subfolder.
- [ ] Run `python tools/check_ui.py shot`. Expected: PASS. Load one shot JSON by hand-made file input in the check and confirm no page error.

### Task 10: PWA, documents, the whole run

**Files:** modify `tools/generate_icons.py`, `assets/icons/*`, `sw.js`, `CLAUDE.md`, `README.md`, `CHANGELOG.md`.

- [ ] Icons: cup in `#5fbf93` on `#17110d`; run `python tools/generate_icons.py`.
- [ ] `SHELL_CACHE="gm-shell-v23"`, `DATA_CACHE="gm-data-v23"`; the asset list matches the files.
- [ ] Update the style, navigation, theme and font-licence descriptions; mention `tools/check_ui.py`.
- [ ] Run `python tools/validate_repo.py`, `python tools/build_catalog.py --check`, `python tools/check_ui.py --shots <scratchpad>`. Expected: all exit 0.
- [ ] By hand in the browser: keyboard walk (navigation, menu, theme, send dialog); load once with the service worker, go offline, open every page.
