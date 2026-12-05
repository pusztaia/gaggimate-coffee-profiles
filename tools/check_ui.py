"""Developer check of the site in a real browser (needs Playwright with Chromium; not run by CI).

    python tools/check_ui.py [name ...] [--shots DIR]

A name selects the pages (and behaviour checks) whose key starts with it. Every request that does not
go to the local server this script starts is blocked, so `gaggimate.local` (the real machine) is never
reached. Exit code 0 only with no failure; each failure is one line: `page device theme: what`.
"""
from __future__ import annotations

import argparse
import functools
import json
import re
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SIZES = {  # name: (width, height, touch)
    "desktop": (1280, 800, False),
    "phone": (440, 956, True),
    "phone-land": (956, 440, True),
    "ipad": (820, 1180, True),
    "ipad-land": (1180, 820, True),
}
THEMES = ("dark", "light")

METRICS = r"""touch => {
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 1 && r.height > 1 && r.bottom + scrollY > 0 && s.visibility !== 'hidden'; };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const out = [];
  const over = document.documentElement.scrollWidth - document.documentElement.clientWidth;
  if (over > 0) out.push(`page is ${over}px wider than the screen`);
  for (const e of document.querySelectorAll('body *'))
    if (vis(e) && e.scrollWidth > e.clientWidth + 2 && /(auto|scroll)/.test(getComputedStyle(e).overflowX))
      out.push(`sideways scroll in ${name(e)} (${e.scrollWidth}>${e.clientWidth})`);
  if (touch) for (const e of document.querySelectorAll('a[href],button,select,input,summary,label.btn,[role=button]')) {
    if (e.tagName === 'A' && e.closest('p,li,td') && getComputedStyle(e).display === 'inline') continue;
    const box = /^(radio|checkbox)$/.test(e.type || '') ? e.closest('label') || e : e;
    if (!vis(box)) continue;
    const r = box.getBoundingClientRect();
    if (r.height < 43.5 || r.width < 43.5) out.push(`touch target ${name(e)} is ${Math.round(r.width)}x${Math.round(r.height)}`);
  }
  const rgb = c => { const m = c.match(/-?[\d.]+(e-?\d+)?/g); if (!m) return null; const v = m.map(Number);
    if (c.startsWith('color(srgb')) { v[0] *= 255; v[1] *= 255; v[2] *= 255; }
    if (v.length < 4) v.push(1); return v; };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; };
    return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const background = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor);
      if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; } }
    let base = [255, 255, 255];
    for (const c of layers.reverse()) base = base.map((v, i) => v * (1 - c[3]) + c[i] * c[3]);
    return base; };
  const seen = new Set();
  for (const e of document.querySelectorAll('body *')) {
    if (!vis(e) || e.closest('svg,option') || e.disabled) continue;
    if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const s = getComputedStyle(e), size = parseFloat(s.fontSize), a = lum(rgb(s.color)), b = lum(background(e));
    const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    const large = size >= 24 || (size >= 18.66 && +s.fontWeight >= 700);
    const key = name(e);
    if (seen.has(key)) continue;
    if (ratio < (large ? 3 : 4.5)) { seen.add(key); out.push(`contrast ${ratio.toFixed(2)} on ${key} "${e.textContent.trim().slice(0, 25)}"`); }
    if (size < 11.95) { seen.add(key); out.push(`text ${size.toFixed(1)}px on ${key}`); }
  }
  const h1 = [...document.querySelectorAll('h1')].filter(vis).length;
  if (h1 !== 1) out.push(`${h1} visible h1 headings`);
  for (const e of document.querySelectorAll('input,select,textarea'))
    if (vis(e) && !e.labels?.length && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby'))
      out.push(`field without a label: ${name(e)}`);
  return out;
}"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def pages() -> dict[str, str]:
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    most = max(catalog["profiles"], key=lambda p: len(p["variants"]))["id"]
    return {
        "index": "index.html",
        "profile": "profile.html?id=burundi-mubuga",
        "profile-many": f"profile.html?id={most}",
        "profile-missing": "profile.html",
        "brew": "brew.html?id=burundi-mubuga",
        "brew-missing": "brew.html",
        "compare": "compare.html",
        "finder": "finder.html",
        "water": "water.html",
        "documents": "documents.html",
        "knowledge": "knowledge.html",
        "add-profile": "add-profile.html",
        "offline": "offline.html",
        "shot-viewer": "shot-logs/shot-viewer.html",
    }


def new_page(browser, base, size="desktop", theme="dark", init=None):
    """A fresh context that can reach only the local server. Returns (context, page, errors)."""
    width, height, touch = SIZES[size]
    context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=touch, has_touch=touch,
                                  color_scheme=theme, service_workers="block")
    context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    if init:
        context.add_init_script(init)
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(f"page error: {error}"))
    page.on("console", lambda message: errors.append(f"console: {message.text}") if message.type == "error" else None)
    return context, page, errors


def open_page(page, url):
    page.goto(url, wait_until="networkidle")
    page.wait_for_timeout(250)


# name -> function(browser, base) -> list of failures
BEHAVIOURS: dict = {}


def behaviour(name):
    def register(function):
        BEHAVIOURS[name] = function
        return function
    return register


@behaviour("shell")
def check_shell(browser, base):
    failures = []
    theme = "document.documentElement.dataset.theme"

    context, page, errors = new_page(browser, base, theme="light",
                                     init="if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('gaggimate-theme','dark')}")
    open_page(page, base + "index.html")
    got = page.evaluate(f"[{theme}, localStorage.getItem('gm-theme')]")
    if got != ["dark", "dark"]:
        failures.append(f"old stored theme not taken over: {got}")
    context.close()

    blocked = "Object.defineProperty(window,'localStorage',{get(){throw new Error('storage blocked')}})"
    context, page, errors = new_page(browser, base, theme="light", init=blocked)
    for key, path in pages().items():
        if key == "shot-viewer":
            continue
        errors.clear()
        open_page(page, base + path)
        if errors:
            failures.append(f"{key} with blocked storage: {errors[0]}")
        if page.evaluate(theme) != "light":
            failures.append(f"{key} with blocked storage does not follow the system theme")
    context.close()

    context, page, errors = new_page(browser, base, "phone")
    for key in ("index", "water", "brew"):
        open_page(page, base + pages()[key])
        if page.is_visible(".site-menu-btn"):
            failures.append(f"{key} phone: the header repeats the Menu button of the bottom bar")
        labels = page.evaluate("[...document.querySelectorAll('.site-tabs a, .site-tabs button')].filter(e=>e.offsetHeight).map(e=>e.textContent.trim())")
        if labels != ["Katalógus", "Kereső", "Összehasonlítás", "Tudásbázis", "Menü"]:
            failures.append(f"{key} phone bottom bar: {labels}")
        covered = page.evaluate("""()=>{scrollTo({top:document.body.scrollHeight,behavior:'instant'});
          const bar=document.querySelector('.site-tabs'), main=document.querySelector('main');
          return bar ? main.getBoundingClientRect().bottom - bar.getBoundingClientRect().top : null}""")
        if covered is None or covered > 1:
            failures.append(f"{key} phone: the bottom bar covers the page end by {covered}")
    context.close()

    for size, want_links, want_menu in (("desktop", 7, False), ("ipad", 0, True)):
        context, page, errors = new_page(browser, base, size)
        open_page(page, base + "index.html")
        links = page.evaluate("[...document.querySelectorAll('.site-nav a')].filter(e=>e.offsetHeight).length")
        menu = page.is_visible(".site-menu-btn")
        if (links, menu) != (want_links, want_menu):
            failures.append(f"{size}: {links} top links, menu button {menu}")
        context.close()

    context, page, errors = new_page(browser, base, theme="dark")
    open_page(page, base + "index.html")
    try:
        for label, want in (("Világos", ["light", "light"]), ("Rendszer", ["dark", None])):
            page.click("#themeBtn", timeout=3000)
            page.click(f".theme-menu button:has-text('{label}')", timeout=3000)
            got = page.evaluate(f"[{theme}, localStorage.getItem('gm-theme')]")
            if got != want:
                failures.append(f"theme choice {label}: {got}")
    except Exception as error:  # a missing control is a failure, not a crash of the check
        failures.append(f"theme dialog: {str(error).splitlines()[0]}")
    context.close()
    return failures


@behaviour("dialog")
def check_markdown_dialog(browser, base):
    failures = []
    context, page, errors = new_page(browser, base, "phone")
    open_page(page, base + "documents.html")
    opener = page.locator(".doc-open").first
    opener.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(400)
    inside = "!!document.activeElement.closest('dialog[open]')"
    if not page.evaluate(inside):
        failures.append("focus does not move into an open <dialog>")
    outside = 0
    for _ in range(40):
        page.keyboard.press("Tab")
        outside += not page.evaluate(inside + " || document.activeElement === document.body")
    if outside:
        failures.append("Tab leaves the open document")
    close = page.locator("#modalClose")
    box = close.bounding_box() if close.is_visible() else None
    if not box or box["y"] < 0 or box["y"] + box["height"] > 956:
        failures.append("the close button is not on the screen")
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    if page.evaluate("!!document.querySelector('dialog[open]') || !!document.querySelector('.modal-backdrop.open')"):
        failures.append("Escape does not close the document")
    if not page.evaluate("document.activeElement && document.activeElement.classList.contains('doc-open')"):
        failures.append("the focus does not return to the button that opened it")
    if page.evaluate("document.body.style.overflow"):
        failures.append("the page stays unscrollable after closing")
    context.close()
    return failures


@behaviour("index-cards")
def check_catalogue(browser, base):
    failures = []
    context, page, errors = new_page(browser, base, "phone")
    page.route("**/profiles/burundi-mubuga/*.json", lambda route: route.fulfill(status=404, body="no"))
    open_page(page, base + "index.html")
    if not page.is_visible(".profile-card .mini-chart"):
        failures.append("the mini chart is not visible on a card")
    broken = page.locator('.profile-card[data-id="burundi-mubuga"] .chart-fallback')
    if not (broken.count() and "nem tölthető be" in broken.inner_text()):
        failures.append("a profile that fails to load does not say so on its card")
    if page.is_visible("#sortSelect") or page.is_visible(".filter[data-filter=scale]"):
        failures.append("phone: the filters are not folded")
    toggle = page.locator("#filtersToggle")
    if not toggle.is_visible():
        failures.append("phone: no Szűrők button")
    else:
        toggle.click()
        if not page.is_visible("#sortSelect") or toggle.get_attribute("aria-expanded") != "true":
            failures.append("phone: the Szűrők button does not open the filters")
        page.click(".filter[data-filter=scale]")
        if "(1)" not in toggle.inner_text():
            failures.append(f"phone: no active filter count: {toggle.inner_text()!r}")
        open_page(page, page.url)
        if "type=scale" not in page.url or "(1)" not in page.locator("#filtersToggle").inner_text():
            failures.append("phone: a filter in the URL is not shown after reload")
    context.close()
    context, page, errors = new_page(browser, base)
    open_page(page, base + "index.html")
    if not page.is_visible("#sortSelect") or page.is_visible("#filtersToggle"):
        failures.append("desktop: the filters must be open, without the button")
    columns = page.evaluate("new Set([...document.querySelectorAll('.profile-card')].map(c=>c.offsetLeft)).size")
    if columns != 3:
        failures.append(f"desktop 1280: {columns} card columns, want 3")
    wrapped = page.evaluate("[...document.querySelectorAll('.card-stat strong')].filter(e=>e.offsetHeight>34).map(e=>e.textContent)")
    if wrapped:
        failures.append(f"desktop: a card value breaks into two lines: {wrapped[:3]}")
    context.close()
    return failures


@behaviour("profile-layout")
def check_profile(browser, base):
    failures = []
    context, page, errors = new_page(browser, base, "phone")
    open_page(page, base + pages()["profile-many"])
    visible = "[...document.querySelectorAll('#variantTable tbody tr:first-child td')].filter(e=>e.offsetWidth).map(e=>e.textContent)"
    if len(page.evaluate(visible)) != 1:
        failures.append(f"phone: {len(page.evaluate(visible))} value columns shown, want 1")
    picks = page.locator("#variantTable .variant-pick")
    if not all(picks.nth(i).is_visible() for i in range(picks.count())):
        failures.append("phone: not every variant button is shown")
    picks.nth(picks.count() - 1).click()
    page.wait_for_timeout(300)
    if picks.nth(picks.count() - 1).get_attribute("aria-pressed") != "true" or len(page.evaluate(visible)) != 1:
        failures.append("phone: choosing a variant does not move the shown values")
    context.close()

    context, page, errors = new_page(browser, base)
    open_page(page, base + pages()["profile"])
    brew = page.locator("#brew-section").bounding_box()
    chart = page.locator("#chart-section").bounding_box()
    if not (brew["x"] >= chart["x"] + chart["width"] and abs(brew["y"] - chart["y"]) < 60):
        failures.append("desktop: the brew values are not in a side column beside the chart")
    gap = chart["y"] - page.evaluate("(()=>{const r=document.querySelector('.profile-head').getBoundingClientRect();"
                                     "return Math.max(...[...document.querySelectorAll('.profile-head *')].map(e=>e.getBoundingClientRect().bottom))})()")
    if gap < 16:
        failures.append(f"desktop: {gap:.0f}px between the profile head and the chart section, want 16 or more")
    context.close()

    context, page, errors = new_page(browser, base)
    page.route("**/profiles/burundi-mubuga/*.json", lambda route: route.fulfill(status=404, body="no"))
    open_page(page, base + pages()["profile"])
    if "Nem sikerült betölteni" not in page.inner_text("main"):
        failures.append("a profile JSON that fails to load is not said on the page")
    errors[:] = [e for e in errors if "404" not in e]
    failures += errors
    context.close()

    context, page, errors = new_page(browser, base)
    for query in ("", "?id=nincs-ilyen"):
        open_page(page, base + "profile.html" + query)
        if not (page.locator("main h1:visible").count() == 1 and page.locator("main a.btn[href='index.html']:visible").count()):
            failures.append(f"profile.html{query}: no heading with a way back to the catalogue")
    context.close()
    return failures


@behaviour("compare-brew")
def check_compare_brew(browser, base):
    failures = []
    box = lambda page, selector: page.locator(selector).first.bounding_box()
    for size in ("ipad", "phone"):
        context, page, errors = new_page(browser, base, size)
        open_page(page, base + pages()["compare"])
        ratio = page.evaluate("[...document.querySelectorAll('#paramsBody tr')].find(r=>r.cells[0].textContent==='Arány')"
                              ".innerText")
        if re.search(r"1:\d+\.\d", ratio) or "1:" not in ratio:
            failures.append(f"compare: ratio written as {ratio!r}, want a decimal comma")
        a, b = box(page, ".picker:nth-child(1)"), box(page, ".picker:nth-child(2)")
        if (abs(a["y"] - b["y"]) < 2) != (size == "ipad"):
            failures.append(f"compare {size}: pickers {'not ' if size == 'ipad' else ''}side by side")
        if size == "phone":
            label, va, vb = (box(page, f"#paramsBody tr:first-child td:nth-child({n})") for n in (1, 2, 3))
            if not (label["y"] + label["height"] <= va["y"] + 1 and abs(va["y"] - vb["y"]) < 2):
                failures.append("compare phone: the row label is not on its own line above the two values")
        failures += errors
        context.close()

    for size in ("phone", "phone-land"):
        context, page, errors = new_page(browser, base, size)
        open_page(page, base + pages()["brew"])
        ratio = page.inner_text("#ratioVal")
        if not re.fullmatch(r"1:\d+(,\d+)?", ratio):
            failures.append(f"brew: ratio written as {ratio!r}, want a decimal comma")
        if page.locator("h1#coffeeName:visible").count() != 1:
            failures.append("brew: the coffee name is not the page heading")
        back = page.locator("#backLink")
        if not back.is_visible() or back.evaluate("e=>getComputedStyle(e).borderTopWidth") == "0px":
            failures.append(f"brew {size}: no visible framed back button")
        if size == "phone-land":
            figures, checklist = box(page, ".dose-flow"), box(page, "#checklistCard")
            if checklist["x"] < figures["x"] + figures["width"]:
                failures.append("brew phone-land: figures and checklist are not in two columns")
        failures += errors
        context.close()

    context, page, errors = new_page(browser, base, "phone")
    for query in ("", "?id=nincs-ilyen"):
        open_page(page, base + "brew.html" + query)
        if not (page.locator("main h1:visible").count() == 1 and page.locator("main a.btn[href='index.html']:visible").count()):
            failures.append(f"brew.html{query}: no heading with a way back to the catalogue")
    context.close()
    return failures


@behaviour("header-widths")
def check_header_widths(browser, base):
    failures = []
    for key in ("index", "water"):  # water has the most buttons in its header
        context, page, errors = new_page(browser, base)
        open_page(page, base + pages()[key])
        for width in (320, 360, 761, 1101, 1180, 1280):
            page.set_viewport_size({"width": width, "height": 800})
            page.wait_for_timeout(150)
            over = page.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
            if over > 0:
                failures.append(f"{key} at {width}px: {over}px wider than the screen")
        context.close()
    return failures


def sample_shot() -> dict:
    """A small made-up shot in the shape gaggimate_shots_to_json.py writes."""
    samples = [{"sample_index": i, "time_s": i / 2, "pressure_bar": min(9.0, i / 3), "target_pressure_bar": 9.0,
                "pump_flow_ml_s": 2.0, "target_flow_ml_s": 2.5, "puck_flow_ml_s": 1.6, "scale_flow_ml_s": 1.5,
                "scale_weight_g": i * 0.6, "estimated_weight_g": i * 0.5, "temperature_c": 93.2,
                "target_temperature_c": 94.0, "system_info": {"currently_volumetric": i > 30,
                "bluetooth_scale_connected": True}} for i in range(60)]
    return {"shot": {"id": 7, "profile_name": "Impresso Burundi Mubuga Scale V4 Fruity", "profile_id": "abc123def456",
                     "duration_s": 29.5, "final_weight_g": 36.4, "brew_delay_ms": 800, "sample_count_parsed": 60,
                     "final_exit_reason_name": "volumetric", "timestamp_iso_utc": "2026-12-01T07:00:00Z"},
            "index_entry": {"rating": 4}, "format": {"sample_interval_ms": 500}, "samples": samples,
            "phase_transitions": [{"time_s": 0, "phase_name": "Fruit Wetting", "transition_reason_name": "none"},
                                  {"time_s": 8, "phase_name": "Juicy Extraction", "transition_reason_name": "time"}]}


@behaviour("shot-load")
def check_shot_load(browser, base):
    failures = []
    shot = {"name": "shot-7.json", "mimeType": "application/json", "buffer": json.dumps(sample_shot()).encode()}
    for size in SIZES:
        for theme in ("dark", "light"):
            context, page, errors = new_page(browser, base, size, theme)
            open_page(page, base + pages()["shot-viewer"])
            page.set_input_files("#fileInput", [shot])
            page.wait_for_selector("table.stats-table")
            for view in ("standard", "system"):
                page.select_option("#tableViewSelect", view)
                page.wait_for_timeout(500)
                failures += [f"{size} {theme} {view}: {what}" for what in page.evaluate(METRICS, SIZES[size][2])]
            failures += errors
            context.close()
    return failures


@behaviour("asset-versions")
def check_asset_versions(browser, base):
    """An older service worker serves its cached copy of an unchanged URL beside the new pages, so every
    shared stylesheet and script is asked for as ?v=<the cache version of sw.js>."""
    sw = (ROOT / "sw.js").read_text(encoding="utf-8")
    version = re.search(r'gm-shell-v(\d+)', sw).group(1)
    failures = []
    for path in [*ROOT.glob("*.html"), ROOT / "shot-logs/shot-viewer.html", ROOT / "sw.js"]:
        for url in re.findall(r'"((?:\.\./)?assets/[^"]+\.(?:css|js)(?:\?[^"]*)?)"', path.read_text(encoding="utf-8")):
            if not url.endswith(f"?v={version}"):
                failures.append(f"{path.name}: {url} has no ?v={version}")
    if 'cache: "reload"' not in sw:
        failures.append("sw.js: the precache may take old files from the browser's HTTP cache")
    return failures


@behaviour("update-banner")
def check_update_banner(browser, base):
    failures = []
    context, page, errors = new_page(browser, base, "phone")
    open_page(page, base + pages()["index"])
    page.evaluate("showUpdateBanner({})")
    banner, tabs = page.locator("#swUpdateBanner").bounding_box(), page.locator(".site-tabs").bounding_box()
    if banner["y"] + banner["height"] > tabs["y"] + 1:
        failures.append("phone: the update banner covers the bottom bar")
    failures += [f"phone: {what}" for what in page.evaluate(METRICS, True)]
    failures += errors
    context.close()
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("names", nargs="*")
    parser.add_argument("--shots", type=Path)
    args = parser.parse_args()
    wanted = lambda key: not args.names or any(key.startswith(n) for n in args.names)
    selected = {key: path for key, path in pages().items() if wanted(key)}
    behaviours = {key: f for key, f in BEHAVIOURS.items() if wanted(key)}
    if not selected and not behaviours:
        print(f"nothing matches {args.names}")
        return 2
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    failures: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for size in SIZES:
            for theme in THEMES:
                for key, path in selected.items():
                    # a context per page: a full-page screenshot ends the touch emulation of its context
                    context, page, errors = new_page(browser, base, size, theme)
                    open_page(page, base + path)
                    found = page.evaluate(METRICS, SIZES[size][2]) + errors
                    failures += [f"{key} {size} {theme}: {what}" for what in found]
                    if args.shots:
                        page.screenshot(path=str(args.shots / f"{key}-{size}-{theme}.png"), full_page=True)
                    context.close()
        for key, function in behaviours.items():
            failures += [f"{key}: {what}" for what in function(browser, base)]
        browser.close()
    server.shutdown()
    for line in failures:
        print(line)
    print(f"{len(failures)} failure(s) in {len(selected)} page(s), {len(behaviours)} behaviour check(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
