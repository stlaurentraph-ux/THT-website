"""Regression tests for live-site UX audit fixes (container, nav, mobile header, gallery)."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site as bs  # noqa: E402
from mobile_text_gutter_audit import (  # noqa: E402
    ALL_EIGHTEEN_MOBILE_PATHS,
    MOBILE_TEXT_GUTTER_AUDIT_JS,
)

MAIN_PAGES = [
    "index.html",
    "cherche-en-corps.html",
    "fleur.html",
    "windows.html",
    "ateliers.html",
    "contact.html",
]

LOCALES: list[tuple[str, Path | None]] = [
    ("fr", None),
    ("en", ROOT / "en"),
    ("no", ROOT / "no"),
]

MOBILE_W = 390
LOCAL = os.environ.get("THT_TEST_BASE_URL", "http://127.0.0.1:8080")


def _page_path(page: str, lang: str) -> Path:
    if lang == "fr":
        return ROOT / page
    assert LOCALES[1][1] is not None
    base = ROOT / "en" if lang == "en" else ROOT / "no"
    return base / page


def test_site_ux_assets_in_every_bundle_template():
    for page in MAIN_PAGES:
        for lang, _ in LOCALES:
            html = _page_path(page, lang).read_text(encoding="utf-8")
            _, template = bs.parse_bundle(html)
            assert bs.SITE_UX_CSS_HREF in template, f"{page} {lang}: missing site-ux.css"
            assert bs.SITE_UX_JS_SRC in template, f"{page} {lang}: missing mobile nav script"


def test_fr_cherche_nav_has_no_en_prefixed_links():
    _, template = bs.parse_bundle((ROOT / "cherche-en-corps.html").read_text(encoding="utf-8"))
    bad = re.findall(r'href="/en/[^"]*"', template)
    assert not bad, f"FR cherche still has EN links: {bad[:8]}"


def test_hardcoded_en_links_rewritten_for_no_cherche():
    _, template = bs.parse_bundle((ROOT / "no" / "cherche-en-corps.html").read_text(encoding="utf-8"))
    assert 'href="/no/contact"' in template or 'href="/no/ateliers"' in template
    assert not re.search(r'href="/en/contact"', template)


def test_responsive_css_caps_desktop_and_excludes_fleur_car():
    css = bs.mobile_responsive_css()
    assert "position: sticky" in css and "max-height: 72px" in css
    assert ":not(.fleur-car)" in css
    assert "justify-content:space-between" in css and "position:sticky" in css


def test_site_ux_css_declares_1400_cap():
    css = (ROOT / "assets" / "css" / "site-ux.css").read_text(encoding="utf-8")
    assert "max-width: 1400px" in css
    assert "72ch" in css
    assert ".fleur-car" in css


def test_site_ux_css_piece_click_affordances():
    css = (ROOT / "assets" / "css" / "site-ux.css").read_text(encoding="utf-8")
    assert ".tht-rep-card__cta" in css
    assert ".tht-nav-piece" in css
    assert "prefers-reduced-motion" in css
    assert ".tht-nav-drawer a.tht-nav-piece::after" in css
    assert "cubic-bezier(0.22, 1, 0.36, 1)" in css
    assert "scaleX(0)" in css
    assert ".tht-rep-card::after" in css


def test_homepage_repertoire_cards_micro_cta_all_locales():
    expectations = {
        "fr": "voir la pièce",
        "en": "see the piece",
        "no": "se forestillingen",
    }
    for lang, phrase in expectations.items():
        html = _page_path("index.html", lang).read_text(encoding="utf-8")
        _, template = bs.parse_bundle(html)
        assert "tht-rep-card__cta" in template
        assert phrase in template, f"{lang} missing micro-CTA"


def test_piece_nav_links_accessible_and_active_on_piece_pages():
    for page, slug in bs.PAGE_ACTIVE_PIECE.items():
        for lang, _ in LOCALES:
            html = _page_path(page, lang).read_text(encoding="utf-8")
            _, template = bs.parse_bundle(html)
            assert "tht-nav-piece" in template
            assert f'tht-nav-piece--{slug.replace("-", "_")}--active' not in template
            assert "tht-nav-piece--active" in template
            assert 'aria-label="' in template and "title=" in template


def test_normalize_site_ux_asset_urls_avoids_v10_corruption():
    botched = '<link href="/assets/css/site-ux.css?v=100">'
    fixed = bs.normalize_site_ux_asset_urls(botched)
    assert "v=100" not in fixed
    assert bs.SITE_UX_CSS_HREF in fixed


def test_patch_template_fr_cherche_nav():
    _, raw = bs.parse_bundle((ROOT / "cherche-en-corps.html").read_text(encoding="utf-8"))
    patched = bs.patch_template(raw, "cherche-en-corps.html", "fr")
    assert '/en/contact' not in patched
    assert 'href="/contact"' in patched
    assert 'href="/ateliers"' in patched


def _server_reachable() -> bool:
    try:
        subprocess.run(
            ["curl", "-sf", "-o", "/dev/null", f"{LOCAL}/"],
            timeout=5,
            check=True,
        )
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return False


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_desktop_root_max_width_1400_centered():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    paths = ["/", "/cherche-en-corps", "/windows", "/fleur", "/ateliers", "/contact"]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for path in paths:
            page.goto(LOCAL + path, wait_until="load", timeout=120_000)
            page.wait_for_selector("[data-screen-label]", timeout=90_000)
            metrics = page.evaluate(
                """() => {
                  const el = document.querySelector('[data-screen-label]');
                  const r = el.getBoundingClientRect();
                  const cs = getComputedStyle(el);
                  return {
                    width: r.width,
                    left: r.left,
                    maxWidth: cs.maxWidth,
                  };
                }"""
            )
            assert metrics["maxWidth"] == "1400px", f"{path}: maxWidth={metrics['maxWidth']}"
            assert 750 <= metrics["width"] <= 1405, f"{path}: width={metrics['width']}"
            assert 200 <= metrics["left"] <= 400, f"{path}: not centred left={metrics['left']}"
        browser.close()


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_cherche_distribution_heading_contrast():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(f"{LOCAL}/cherche-en-corps", wait_until="load", timeout=120_000)
        page.wait_for_selector("[data-screen-label]", timeout=90_000)
        rgb = page.evaluate(
            """() => {
              const el = [...document.querySelectorAll('[data-screen-label] *')]
                .find(e => e.textContent && e.textContent.trim() === 'Distribution');
              return el ? getComputedStyle(el).color : null;
            }"""
        )
        browser.close()
    assert rgb == "rgb(140, 180, 236)", f"Distribution color {rgb}"


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_mobile_header_nav_hidden_until_drawer():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    pages = [
        "/",
        "/en/",
        "/no/",
        "/cherche-en-corps",
        "/en/cherche-en-corps",
        "/no/cherche-en-corps",
        "/windows",
        "/en/windows",
        "/no/windows",
        "/fleur",
        "/en/fleur",
        "/no/fleur",
        "/ateliers",
        "/en/ateliers",
        "/no/ateliers",
        "/contact",
        "/en/contact",
        "/no/contact",
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        from guardrails.server import wait_for_page_ready

        for path in pages:
            wait_for_page_ready(page, path, need_menu=True)
            visible = page.evaluate(
                """() => {
                  const header = document.querySelector(
                    'div[style*="position:sticky"][style*="top: 0"], div[style*="position: sticky"][style*="top: 0"]'
                  );
                  if (!header) return { err: 'no header' };
                  const nav = header.querySelector(':scope > div');
                  const booking = [...header.querySelectorAll('a, span')]
                    .find(e => (e.textContent || '').includes('booking'));
                  const navShown = nav && getComputedStyle(nav).display !== 'none';
                  const bookingShown = booking && booking.offsetParent !== null;
                  const btn = header.querySelector('.tht-menu-btn');
                  const btnBox = btn ? btn.getBoundingClientRect() : null;
                  const headerBox = header.getBoundingClientRect();
                  return {
                    navShown,
                    bookingShown,
                    headerH: headerBox.height,
                    btnTop: btnBox ? btnBox.top : null,
                    btnBottom: btnBox ? btnBox.bottom : null,
                  };
                }"""
            )
            assert not visible.get("navShown"), f"{path}: nav still visible"
            assert not visible.get("bookingShown"), f"{path}: booking link visible in header"
            assert visible.get("headerH", 999) <= 80, f"{path}: header {visible.get('headerH')}px"
            if visible.get("btnTop") is not None:
                assert visible["btnTop"] >= 0, f"{path}: menu button clipped top"
                assert visible["btnBottom"] <= 85, f"{path}: menu button clipped bottom"
        browser.close()


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_mobile_header_height_compact():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": MOBILE_W, "height": 844})
        for path in ("/", "/fleur", "/cherche-en-corps"):
            page.goto(LOCAL + path, wait_until="load", timeout=120_000)
            page.wait_for_selector("[data-screen-label]", timeout=90_000)
            page.wait_for_timeout(500)
            h = page.evaluate(
                """() => {
                  const root = document.querySelector('[data-screen-label]');
                  const header = root.querySelector('div[style*="position:sticky"], div[style*="position: sticky"]');
                  return header ? header.getBoundingClientRect().height : 9999;
                }"""
            )
            assert h <= 88, f"{path}: sticky header height {h}px (expected <=88)"
        browser.close()


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_fleur_car_horizontal_on_mobile():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": MOBILE_W, "height": 844})
        page.goto(f"{LOCAL}/fleur", wait_until="load", timeout=120_000)
        page.wait_for_selector(".fleur-car", timeout=90_000)
        layout = page.evaluate(
            """() => {
              const car = document.querySelector('.fleur-car');
              const cs = getComputedStyle(car);
              const r = car.getBoundingClientRect();
              return { flexDirection: cs.flexDirection, height: r.height };
            }"""
        )
        assert layout["flexDirection"] == "row"
        assert layout["height"] < 500, f"fleur-car too tall: {layout['height']}"
        browser.close()


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_fleur_hero_metadata_mobile_gutter():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    paths = ["/fleur", "/en/fleur", "/no/fleur"]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": MOBILE_W, "height": 844})
        from guardrails.server import wait_for_page_ready

        for path in paths:
            wait_for_page_ready(page, path, need_menu=True)
            inset = page.evaluate(
                """() => {
                  function contentLeft(el) {
                    if (!el) return null;
                    const range = document.createRange();
                    range.selectNodeContents(el);
                    return range.getBoundingClientRect().left;
                  }
                  const root = document.querySelector('[data-screen-label]');
                  const hero = root.querySelector('div[style*="aspect-ratio"][style*="overflow"]');
                  if (!hero) return { err: 'no hero' };
                  const meta = [...hero.children].find(
                    (el) => el.tagName === 'DIV' && (el.textContent || '').includes('·')
                  );
                  const h1 = hero.querySelector('h1');
                  const metaPad = meta ? parseFloat(getComputedStyle(meta).paddingLeft) : 0;
                  return {
                    metaTextL: contentLeft(meta),
                    h1TextL: contentLeft(h1),
                    metaPad,
                  };
                }"""
            )
            assert inset.get("metaTextL") is not None, f"{path}: missing metadata block"
            assert inset["metaTextL"] >= 14, f"{path}: metadata text flush left={inset['metaTextL']}"
            assert inset.get("h1TextL") is not None and inset["h1TextL"] >= 14, f"{path}: title flush {inset}"
            assert inset.get("metaPad", 0) >= 14, f"{path}: metadata padding {inset['metaPad']}"
        browser.close()


@pytest.mark.skipif(not _server_reachable(), reason="local Caddy on :8080 required")
def test_mobile_text_gutters_all_eighteen_pages():
    """Every visible text rect on 390px routes stays inside ~14px side gutters."""
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    failures: list[str] = []
    exceptions_logged: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": MOBILE_W, "height": 844})
        from guardrails.server import wait_for_page_ready

        for path in ALL_EIGHTEEN_MOBILE_PATHS:
            wait_for_page_ready(page, path, need_menu=False)
            result = page.evaluate(MOBILE_TEXT_GUTTER_AUDIT_JS)
            for row in result.get("allowed", []):
                exceptions_logged.append(
                    f"{path} ({row['reason']}): \"{row['snippet'][:48]}\" "
                    f"left={row['left']} right={row['right']}"
                )
            for row in result.get("violations", []):
                sides = []
                if row["badLeft"]:
                    sides.append(f"left={row['left']}px")
                if row["badRight"]:
                    sides.append(f"right={row['right']}px")
                failures.append(
                    f"{path}: [{', '.join(sides)}] <{row['tag']}> \"{row['snippet']}\""
                )
        browser.close()

    if exceptions_logged:
        print("Mobile gutter allowed exceptions:\\n" + "\\n".join(exceptions_logged))
    assert not failures, "Text flush to viewport edge:\\n" + "\\n".join(failures)