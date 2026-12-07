#!/usr/bin/env python3
"""Re-patch deployed bundle HTML in place (no legacy/bundles required)."""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site as bs  # noqa: E402
from patch_helpers import patch_bundler_preserve_seo, sync_shell_seo  # noqa: E402


def seo_inner_block(page: str, lang: str) -> str:
    meta = bs.PAGE_META[page][lang]
    slug = page.replace(".html", "")
    if slug == "index":
        path = "/" if lang == "fr" else "/en/"
    else:
        path = f"/{slug}" if lang == "fr" else f"/en/{slug}"
    canonical = bs.SITE_URL + path
    alt_fr = bs.SITE_URL + (f"/{slug}" if slug != "index" else "/")
    alt_en = bs.SITE_URL + (f"/en/{slug}" if slug != "index" else "/en/")
    if page == "fleur.html":
        og = bs.FLEUR_OG
    elif page == "windows.html":
        og = bs.WINDOWS_OG
    elif page == "cherche-en-corps.html":
        og = bs.CHERCHE_OG
    else:
        og = f"{bs.SITE_URL}/assets/images/og-default.webp"
    og_locale = "fr_FR" if lang == "fr" else "en_US"
    return f"""  {bs.mobile_responsive_style_tag()}
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{meta["title"]}</title>
  <meta name="description" content="{meta["description"]}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="fr" href="{alt_fr}">
  <link rel="alternate" hreflang="en" href="{alt_en}">
  <link rel="alternate" hreflang="x-default" href="{alt_fr}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Compagnie THT">
  <meta property="og:title" content="{meta["title"]}">
  <meta property="og:description" content="{meta["description"]}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og}">
  <meta property="og:locale" content="{og_locale}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{meta["title"]}">
  <meta name="twitter:description" content="{meta["description"]}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{bs.ld_json_script_tag(page, lang)}"""


def collect_uuid_map_from_pages() -> dict[str, str]:
    merged: dict[str, str] = {}
    for page in bs.PAGES:
        path = bs.ROOT / page
        if not path.exists():
            continue
        manifest, _ = bs.parse_bundle(path.read_text(encoding="utf-8"))
        for uid, meta in manifest.items():
            if uid in merged:
                continue
            if isinstance(meta, dict) and meta.get("mime", "").startswith("image/"):
                if uid in bs.uuid_map_global:
                    merged[uid] = bs.uuid_map_global[uid]
    if not merged and bs.uuid_map_global:
        merged = dict(bs.uuid_map_global)
    return merged


def patch_deployed(html: str, page: str, lang: str) -> str:
    html = bs.fix_contact_email(html)
    _manifest, template = bs.parse_bundle(html)
    template = bs.patch_template(template, page, lang)
    if page == "cherche-en-corps.html" and lang == "en":
        template = bs.unwrap_fr_only_gate(template)
    html = bs.set_bundle_template(html, template)
    inner = seo_inner_block(page, lang)
    html = sync_shell_seo(html, inner)
    html = bs.shrink_externalized_manifest(html, bs.uuid_map_global)
    html = patch_bundler_preserve_seo(html)
    lang_attr = "en" if lang == "en" else "fr"
    html = re.sub(r"<html(?:\s+lang=\"[a-z]+\")?>", f'<html lang="{lang_attr}">', html, count=1)
    return html


def write_sitemap_enhanced() -> None:
    today = date.today().isoformat()
    entries: list[str] = []
    for page in bs.PAGES:
        slug = page.replace(".html", "")
        paths = []
        if slug == "index":
            paths = [("/", "/en/")]
        else:
            paths = [(f"/{slug}", f"/en/{slug}")]
        for fr_path, en_path in paths:
            loc_fr = bs.SITE_URL + fr_path
            loc_en = bs.SITE_URL + en_path
            entries.append(
                "  <url>\n"
                f"    <loc>{loc_fr}</loc>\n"
                f"    <lastmod>{today}</lastmod>\n"
                f'    <xhtml:link rel="alternate" hreflang="fr" href="{loc_fr}" />\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{loc_en}" />\n'
                "  </url>"
            )
            entries.append(
                "  <url>\n"
                f"    <loc>{loc_en}</loc>\n"
                f"    <lastmod>{today}</lastmod>\n"
                f'    <xhtml:link rel="alternate" hreflang="fr" href="{loc_fr}" />\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{loc_en}" />\n'
                "  </url>"
            )
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    (bs.OUT / "sitemap.xml").write_text(content, encoding="utf-8")


def main() -> int:
    bs.ensure_cherche_logo_asset()
    if not bs.uuid_map_global:
        try:
            bs.uuid_map_global = bs.collect_assets()
        except Exception:
            pass
    extra = collect_uuid_map_from_pages()
    bs.uuid_map_global.update(extra)

    en_dir = bs.OUT / "en"
    en_dir.mkdir(exist_ok=True)
    for page in bs.PAGES:
        src = bs.OUT / page
        if not src.exists():
            print("missing", page, file=sys.stderr)
            return 1
        raw = src.read_text(encoding="utf-8")
        src.write_text(patch_deployed(raw, page, "fr"), encoding="utf-8")
        en_name = page
        (en_dir / en_name).write_text(patch_deployed(raw, page, "en"), encoding="utf-8")

    write_sitemap_enhanced()
    bs.write_robots()
    bs.write_llms_txt()
    patch_llms_en_section()
    print("Patched deployed bundles.", file=sys.stderr)
    return 0


def patch_llms_en_section() -> None:
    en_path = bs.OUT / "en" / "llms.txt"
    if not en_path.exists():
        return
    block = f"""
## Français

- [Accueil]({bs.SITE_URL}/)
- [Ateliers]({bs.SITE_URL}/ateliers)
- [Contact]({bs.SITE_URL}/contact)
- [FLEUR]({bs.SITE_URL}/fleur)
- [Cherche en Corps]({bs.SITE_URL}/cherche-en-corps)
- [WINDOWS]({bs.SITE_URL}/windows)
"""
    text = en_path.read_text(encoding="utf-8")
    if f"[Ateliers]({bs.SITE_URL}/ateliers)" in text:
        return
    if "## Français" in text:
        text = re.sub(r"## Français.*\Z", block.strip() + "\n", text, flags=re.DOTALL)
    else:
        text = text.rstrip() + "\n" + block
    en_path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())