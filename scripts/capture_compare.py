#!/usr/bin/env python3
"""Side-by-side screenshots: production vs local patched bundles."""
from __future__ import annotations

import json
import re
import sys
from difflib import unified_diff
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

PROD = "https://trois-heures-trente.com"
LOCAL = "http://127.0.0.1:8080"
OUT = Path("/opt/cursor/artifacts/compare")
PAGES = [
    ("home-fr", "/"),
    ("home-en", "/en/"),
    ("cherche", "/cherche-en-corps"),
    ("fleur", "/fleur"),
    ("windows", "/windows"),
    ("ateliers", "/ateliers"),
    ("contact", "/contact"),
]
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
PIXEL_DIFF_NOTE_PCT = 0.05  # ignore sub-pixel / compression noise below this


def normalize_text(text: str) -> str:
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def shot(page, url: str, path: Path) -> str:
    page.goto(url, wait_until="load", timeout=120000)
    page.wait_for_selector("[data-screen-label]", timeout=120000)
    page.wait_for_timeout(2000)
    page.screenshot(path=str(path), full_page=True)
    return page.evaluate("() => document.body.innerText")


def stitch(a: Path, b: Path, dest: Path) -> None:
    im1 = Image.open(a).convert("RGB")
    im2 = Image.open(b).convert("RGB")
    w = im1.width + im2.width
    h = max(im1.height, im2.height)
    out = Image.new("RGB", (w, h), (8, 9, 12))
    out.paste(im1, (0, 0))
    if im2.height < h:
        out.paste(im2, (im1.width, 0))
    else:
        out.paste(im2, (im1.width, 0))
    out.save(dest, quality=88)


def pixel_diff_pct(a: Path, b: Path, diff_path: Path) -> float:
    im1 = Image.open(a).convert("RGB")
    im2 = Image.open(b).convert("RGB")
    w = min(im1.width, im2.width)
    h = min(im1.height, im2.height)
    im1 = im1.crop((0, 0, w, h))
    im2 = im2.crop((0, 0, w, h))
    diff = ImageChops.difference(im1, im2)
    # Highlight changed pixels
    mask = diff.convert("L").point(lambda p: 255 if p > 12 else 0)
    highlight = im2.copy()
    red = Image.new("RGB", (w, h), (255, 64, 64))
    highlight = Image.composite(red, highlight, mask)
    highlight.save(diff_path, quality=88)
    stat = ImageStat.Stat(mask)
    changed = stat.sum[0] / 255
    total = w * h
    return 100.0 * changed / total if total else 0.0


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for vp_name, width, height in VIEWPORTS:
            context = browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()
            for slug, path in PAGES:
                prod_p = OUT / f"{slug}-{vp_name}-before.png"
                local_p = OUT / f"{slug}-{vp_name}-after.png"
                side = OUT / f"{slug}-{vp_name}-side-by-side.png"
                diff_p = OUT / f"{slug}-{vp_name}-diff.png"

                prod_text = normalize_text(shot(page, PROD + path, prod_p))
                local_text = normalize_text(shot(page, LOCAL + path, local_p))
                stitch(prod_p, local_p, side)
                pct = pixel_diff_pct(prod_p, local_p, diff_p)

                text_diff = list(
                    unified_diff(
                        prod_text.splitlines(),
                        local_text.splitlines(),
                        fromfile="production",
                        tofile="branch",
                        lineterm="",
                    )
                )
                entry = {
                    "page": slug,
                    "viewport": vp_name,
                    "path": path,
                    "before": str(prod_p),
                    "after": str(local_p),
                    "side_by_side": str(side),
                    "diff_overlay": str(diff_p),
                    "pixel_diff_percent": round(pct, 3),
                    "text_identical": prod_text == local_text,
                    "text_diff_lines": len(text_diff),
                }
                if text_diff and len(text_diff) <= 80:
                    entry["text_diff_sample"] = "\n".join(text_diff[:80])
                elif text_diff:
                    entry["text_diff_sample"] = "\n".join(text_diff[:40]) + "\n... truncated ..."
                report.append(entry)
                print(slug, vp_name, f"pixels={pct:.2f}%", f"text_match={prod_text == local_text}")
            context.close()
        browser.close()

    report_path = OUT / "compare-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_lines = [
        "# Production vs branch visual compare",
        "",
        f"Production: {PROD}",
        f"Branch build: {LOCAL}",
        "",
        "| Page | Viewport | Pixel diff % | Visible text match | Notes |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for e in report:
        note = "none" if e["text_identical"] and e["pixel_diff_percent"] < PIXEL_DIFF_NOTE_PCT else "see diff"
        if not e["text_identical"]:
            note = "text differs"
        elif e["pixel_diff_percent"] >= PIXEL_DIFF_NOTE_PCT:
            note = "pixels differ (layout/images/fonts/timing)"
        md_lines.append(
            f"| {e['page']} | {e['viewport']} | {e['pixel_diff_percent']} | "
            f"{'yes' if e['text_identical'] else 'no'} | {note} |"
        )
    (OUT / "compare-report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())