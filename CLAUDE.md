# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

This is **not** a software application — it's a documentation/data repository of espresso brew profiles for a **GaggiMate Pro** controller (Gaggia Classic Pro 2025 + DF64V Gen 2 grinder + IMS B682TH24.5M basket + IMS E&B Lab puck diffuser screen (Ø 2.4 mm, 253 holes, DS58.5) + BOOKOO Themis Ultra Bluetooth scale). The "code" is JSON profile files consumed by GaggiMate firmware, a few Python tools (chart rendering, catalog generation, validation), and a static, dependency-free multi-page PWA site (vanilla HTML/JS, no framework, no bundler). Most prose in the repo is in Hungarian.

## Commands

Profile charts are not stored in the repository — every page draws them from the profile JSON (`assets/js/profile-chart.js`). To render a PNG locally anyway (requires `matplotlib`):

```bash
python3 tools/render_gaggimate_profiles.py                                   # all profiles under profiles/**/*.json
python3 tools/render_gaggimate_profiles.py profiles/wangera/wangera-manual-v2.json  # single profile
```

Output is written next to the source JSON as `{json-stem}-profile.png` (overwrites existing); `.gitignore` keeps these out of commits.

Regenerate `profiles/catalog.json` (the data file `index.html` fetches — this is what makes the gallery reflect new/changed profile folders automatically, no `index.html` edits needed):

```bash
python3 tools/build_catalog.py            # scan profiles/*, write profiles/catalog.json
python3 tools/build_catalog.py --check    # exit 1 if catalog.json is stale, without writing
python3 tools/build_catalog.py --dry-run  # print the generated catalog instead of writing
```

It derives variants (manual/scale/general JSON files, recipe, changelog) straight from each `profiles/{coffee-slug}/` folder's contents, and preserves curated fields (title, subtitle, notes, accent colors, featured, variant labels) from the existing `catalog.json`, optionally overridden per-folder via `profiles/{coffee-slug}/catalog.meta.json` (see the script's module docstring for the schema).

This runs automatically on commit via a git pre-commit hook (not tracked by git itself — reinstall after a fresh clone with `cp tools/git-hooks/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit`), which regenerates and re-stages `catalog.json` whenever it's out of sync, then runs `validate_repo.py` (below) and blocks the commit if it fails. Run `build_catalog.py` manually only to preview the result before committing.

Repo-wide validation (the closest thing to a test suite — run it after any change to profiles, site pages, or referenced docs):

```bash
python3 tools/validate_repo.py
```

It checks that every `profiles/**/*.json` only uses keys defined in `schema/profile.json` (key sets are read from the schema at runtime, at root/phase/pump/transition/target level — the firmware rejects unknown root fields), that each profile has non-empty `label`/`type`/`phases`, that `build_catalog.py --check` passes and every catalog entry's recipe/changelog exists, and that every file referenced by the site shell exists: `assets/js/docs-data.js`'s `DOCS`/`KNOWLEDGE` arrays, each page's `<script src>`, `manifest.json` icons, and `sw.js`'s `SHELL_ASSETS`. The same two checks (`build_catalog.py --check` + `validate_repo.py`) run in CI via `.github/workflows/validate.yml` on push to `main` and on PRs. Python tools need only the stdlib, except `render_gaggimate_profiles.py` (matplotlib) and `tools/generate_icons.py` (Pillow; regenerates the PWA icons in `assets/icons/` — only needed after a brand-color change).

After a change to a page or a style, also run the browser check (needs Playwright with Chromium):

```bash
python3 tools/check_ui.py                      # every page at five sizes in both themes, then the behaviour checks
python3 tools/check_ui.py brew shell --shots <dir>   # only these (name prefixes), with screenshots
```

It reports sideways overflow, small touch targets, low contrast, text under 12px, a missing or doubled h1 and unlabelled fields, and blocks every request that leaves its own local server (`gaggimate.local` is a real machine).

View the site locally — it `fetch()`es recipe/changelog `.md` files client-side, so it must be served over HTTP, not opened via `file://`:

```bash
python3 -m http.server 8000   # then open http://localhost:8000/
```

There is no build step, package manager, or linter in this repo.

## Repository structure

- `profiles/{coffee-slug}/` — one directory per coffee. Each contains the GaggiMate JSON profile(s), a human-readable `{dir}-recipe.md`, and a `{dir}-changelog.md`. Even when a coffee has both a V1 and a V2 profile, there is still only **one** `{dir}-recipe.md` and **one** `{dir}-changelog.md` per coffee — V2-specific content goes in a `## V2 – Bluetooth Scale Edition` section within the same file, not a separate file. A coffee doesn't strictly need a V1 profile (e.g. a coffee can ship with only a `-scale.json`), but if a V1 baseline already exists it is never deleted when a V2 version is added.
- `schema/profile.json` — **this is the JSON Schema for the profile format**, not a sample profile. It's the canonical documentation of every field GaggiMate firmware accepts, cross-referenced to firmware source lines (`src/display/models/profile.h`, `src/display/core/process/BrewProcess.h`, etc.). When in doubt about what a field does or what values are valid, read the `description` text in this file rather than inferring from an example profile — per its own `$comment`, if the schema and the real firmware parser ever disagree, the parser wins.
- `tools/render_gaggimate_profiles.py` — optional, local-only: renders a JSON profile's pressure/flow/temperature-over-time into a PNG (not committed; the site draws its own charts).
- `tools/build_catalog.py` — regenerates `profiles/catalog.json` from the `profiles/*` directory tree; this is what `index.html` actually renders (see below).
- `index.html` — single-file static gallery. It has **no hardcoded profile cards** — at load time it `fetch()`es `profiles/catalog.json` and builds every card, variant selector, mini chart, and phase list from that plus the referenced GaggiMate JSON files, and `fetch()`es each coffee's recipe/changelog Markdown on demand for the modal viewer. Adding a new profile means only adding files under `profiles/{coffee-slug}/` — `catalog.json` (and therefore `index.html`) updates itself via `tools/build_catalog.py` (see Commands), which runs automatically on commit through the pre-commit hook.
- Other site pages, all driven by the same `catalog.json` + profile JSON: `profile.html` (single-profile detail), `brew.html` (brew mode), `compare.html` (side-by-side profiles), `finder.html` (recommends an existing profile archetype from processing method), plus `offline.html`. Static pages: `water.html` (brew-water recipes + GH/KH calculator), `documents.html` (Dokumentáció), `knowledge.html` (Tudásbázis), `add-profile.html` (Új profil hozzáadása); `index.html` is the Profilkatalógus (with the Setup reference). Every page's header navigation (desktop links, tablet Menu dialog, phone bottom bar) and the theme choice come from `assets/js/site-shell.js`, included right after `</header>` — add a page to the menu there (`LINKS`). Styling: `assets/css/theme.css` (BenchMate's `--gm-*` tokens and the Figtree / Newsreader fonts; Espresso dark and Porcelain light, `data-theme` on `<html>`) and `assets/css/app.css` (every shared component; a page's own `<style>` holds only what is its own). The theme is stored as `gm-theme` (absent = follow the system); each page's `<head>` carries a small snippet that sets it before the first paint — keep it the same everywhere. Breakpoints: phone ≤760px, tablet ≤1100px; no sideways scrolling, 44px touch targets. The documents and knowledge-base lists live in `assets/js/docs-data.js` (`DOCS`, `KNOWLEDGE`), and `assets/js/md-modal.js` is the in-page Markdown reader. Shared logic lives in `assets/js/`: `profile-common.js` (catalog path resolution, mini SVG chart, markdown rendering — note `index.html` still carries its own **inline copy** of these helpers, so a fix there may need mirroring), `finder-rules.js` (deterministic, non-AI rule engine; its `PROCESS_TABLE` encodes temp/pressure/yield ranges and archetype slugs from `docs/profiles/profile-creation-guide.md`, so keep them in sync), and `pwa-register.js`.
- PWA: `manifest.json` + `sw.js`. When adding/renaming a shell page or `assets/js` file, add it to `sw.js`'s `SHELL_ASSETS` and bump `SHELL_CACHE`/`DATA_CACHE` version names so clients drop stale caches. The same number is the `?v=` of every shared stylesheet and script URL (in the pages and in `SHELL_ASSETS`): after a change to any of them raise it everywhere, or a returning visitor gets old files beside new pages on the first visit (`check_ui.py asset-versions`) (`validate_repo.py` fails on missing `SHELL_ASSETS` entries).
- `knowledge/` — English espresso knowledge-base articles, with Hungarian translations under `knowledge/hu/` (same filenames) and longer source/reference versions under `knowledge/reference/`. They're surfaced in `assets/js/docs-data.js`'s `KNOWLEDGE` array (rendered by `knowledge.html`), where each entry has `file` (English), `fileHu` (Hungarian) and optionally `ref`/`refDescription` (its `knowledge/reference/` deep reference, a third button on the same card) — adding or renaming an article means updating both files and that array.
- `schema/shot_history.json`, `schema/shot_notes.json` — schemas for GaggiMate shot-log data; `shot-logs/gaggimate_shots_to_json.py` (stdlib-only) downloads `.slog` shot logs from the machine's HTTP API and converts them to JSON, viewable in `shot-logs/shot-viewer.html`. `schema/websocket-api.yaml` documents the machine's WebSocket API.
- `development/` — the phased web-roadmap prompts and specs that the site pages and `validate_repo.py` were built from (planning docs, not runtime).
- `templates/` — starter Markdown templates (`recipe-template.md`, `changelog-template.md`, `shot-log-template.md`) for documenting a new coffee. `recipe-template.md` follows `profiles/burundi-mubuga/burundi-mubuga-recipe.md`, the model recipe: header table, taste goal, current baseline with an in-shot checkpoint, dated shot tests, phases + what changed, compatibility profiles, dial-in table, short recipe.
- Repository root holds only the site pages, `manifest.json`, `sw.js`, `README.md`, `CHANGELOG.md` and this file. The guides live in `docs/`, grouped by topic with lowercase-hyphen file names; an English version sits next to the Hungarian one as `<name>.en.md`: `docs/profiles/` (`summary.md`, `profile-gallery.md`, `profile-creation-guide.md`, `file-naming.md`), `docs/brewing/` (`brew-guidelines.md`, `grinder-guidelines.md`, `kaveviz-5l-epsom-bikarbonat.md`), `docs/equipment/` (`setup.md`, `bluetooth-scale-workflow.md`), `docs/coffee/` (`speciality-kave-feldolgozasok.md`, `profilok-kave-tipusok-porkoles.md`). Together with `README.md` and `CHANGELOG.md` they are all human documentation; several are effectively views over the same profile data (index, gallery, naming rules, dial-in guidance, scale workflow) and must be kept in sync manually when profiles change. `docs/brewing/kaveviz-5l-epsom-bikarbonat.md` is a standalone brew-water recipe guide (Epsom salt + sodium bicarbonate GH/KH profiles for 5 L distilled water), not tied to any single coffee profile — it's linked from `README.md`'s Dokumentumok table and `assets/js/docs-data.js`'s `DOCS` array like the other top-level guides.

## Profile format essentials (from `schema/profile.json`)

A profile is `{ label, type, description, temperature, utility, phases[] }`. Root object has `additionalProperties: false` — do not add ad-hoc fields; use an underscore-prefixed key (e.g. `_notes`) if you need to stash metadata, since the schema reserves `^_` patterns as firmware-ignored. Never set `id` in hand-authored profiles — it's firmware/UI-managed and generated on import.

- **`type: "pro"`** (every real profile in this repo) — `duration` on each phase is always a **hard cap**; a `targets[]` stop condition can only end a phase *early*, never extend it past `duration`. (`type: "standard"` behaves oppositely — a volumetric target blocks the duration timeout — but this repo doesn't use standard profiles.)
- **Phases** run in order; each has `pump` (pressure- or flow-controlled, with the non-selected field acting as a soft limit — `0` means "no limit", `-1` means "hold whatever was measured at phase entry"), an optional `transition` (ramp easing from the previous setpoint), and optional `targets[]`.
- **`targets[]`** are OR-combined and evaluated every 100 ms; the first one to fire ends the phase. `operator` must be lowercase `"gte"` or `"lte"` — any other string (including `"gt"` or `"GTE"`) silently falls back to `lte` in the firmware parser, a common source of profiles that behave backwards. For `type: "volumetric"`, `value: 0` means "no target, run full duration."
- **V1 vs V2 naming convention** used throughout this repo (not a firmware concept): "V1" profiles are pure time-based (no `targets`, yield is only checked by weighing the cup separately). "V2" / `-scale.json` profiles add a `volumetric` target (BOOKOO Themis Ultra beverage-weight stop) to the extraction phase, with a longer `duration` acting as a safety-timeout fallback if the Bluetooth scale disconnects or isn't in brew-by-weight mode.

## File naming convention (see `docs/profiles/file-naming.md` for full detail)

```
profiles/{coffee-slug}/{coffee-slug}-manual.json   # V1, time-based (e.g. kirinyaga-manual.json)
profiles/{coffee-slug}/{coffee-slug}-scale.json    # V2, BOOKOO scale-based (e.g. kirinyaga-scale.json)
profiles/{coffee-slug}/{coffee-slug}-recipe.md
profiles/{coffee-slug}/{coffee-slug}-changelog.md
```

`profiles/kirinyaga/` is the reference example: exactly one `-manual.json` and one `-scale.json`. If a coffee has multiple variants of the same type (e.g. two temperature options), append `-v1`, `-v2`, ... to both the manual and scale filenames, keeping the same number for the same variant (see `profiles/wangera/`: `wangera-manual-v1.json`/`wangera-scale-v1.json` are the 94.0°C pair, `-v2` is the 94.5°C pair). A coffee doesn't need both types — e.g. `honduras-las-calaveras-scale.json` has no manual counterpart.

All names: lowercase, hyphen-separated, no accents/spaces/punctuation (except the file extension). An existing manual profile is never deleted when a scale version is added — the one documented exception is `kirinyaga/`, where an old separately-kept baseline pair was explicitly removed at the user's request.

## Recipe.md content conventions

- The header metadata block (Kávé, Feldolgozás, Ízjegyek, Setup, etc.) must be a markdown table (`| Mező | Érték |`), not a run of `**Label:** value` lines. `index.html`'s hand-rolled `renderMarkdown()`/`inlineMarkdown()` joins consecutive non-blank lines into a single paragraph with a plain space (no `<br>` support, trailing double-space line breaks are ignored) — a table is the only block type it renders row-by-row.
- Don't embed a profile chart image in a recipe.md body: chart PNGs aren't kept in the repository, and the chart is already drawn on the coffee's card and on `profile.html`.

## Adding a new coffee profile

Follow the step-by-step process in `docs/profiles/profile-creation-guide.md` (setup reference, JSON templates for V1 and V2, recipe/changelog content requirements). In short: pick the closest existing profile as a starting point based on processing method (washed/natural/honey/anaerobic — see the guide's mapping table), create the profile directory, JSON, recipe, and changelog following the naming convention above, and add a corresponding entry to `README.md`. `index.html`/`catalog.json` need no manual edit — the pre-commit hook (or a manual `tools/build_catalog.py` run) picks up the new folder automatically; use a `catalog.meta.json` in the new folder if you need to curate title/notes/accent/featured beyond what's inferred from the recipe.
