#!/usr/bin/env python3
"""Screenshots for piece-logo / repertoire-card click affordance PR."""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/opt/cursor/artifacts/tht-piece-affordance")
OUT.mkdir(parents=True, exist_ok=True)


def wait_ready(page, path: str, mobile: bool = False) -> None:
    page.goto(BASE + path, wait_until="load", timeout=120_000)
    page.wait_for_selector("[data-screen-label]", timeout=90_000)
    if mobile:
        page.wait_for_selector(".tht-menu-btn", timeout=30_000)
    page.wait_for_timeout(700)


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        desktop = browser.new_page(viewport={"width": 1440, "height": 900})
        mobile = browser.new_page(viewport={"width": 390, "height": 844})

        wait_ready(desktop, "/")
        desktop.screenshot(path=str(OUT / "desktop-home-default.png"))
        desktop.locator("a.tht-rep-card").first.hover()
        page_wait = 400
        desktop.wait_for_timeout(page_wait)
        desktop.screenshot(path=str(OUT / "desktop-home-card-hover.png"))
        desktop.locator("a.tht-nav-piece--fleur").hover()
        desktop.wait_for_timeout(page_wait)
        desktop.screenshot(path=str(OUT / "desktop-home-nav-fleur-hover.png"))

        wait_ready(mobile, "/", mobile=True)
        mobile.locator("text=voir la pièce").first.scroll_into_view_if_needed()
        mobile.wait_for_timeout(300)
        mobile.screenshot(path=str(OUT / "mobile-home-rep-cards-cta.png"), full_page=True)

        mobile.locator(".tht-menu-btn").click()
        mobile.wait_for_selector(".tht-nav-drawer.tht-nav-drawer-is-open", timeout=10_000)
        mobile.wait_for_timeout(400)
        mobile.screenshot(path=str(OUT / "mobile-nav-drawer-piece-links.png"))

        browser.close()
    for f in sorted(OUT.glob("*.png")):
        print(f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())