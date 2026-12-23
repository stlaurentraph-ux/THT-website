#!/usr/bin/env python3
"""Patch production Claude bundles (legacy/bundles/) → deployable HTML + /assets."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
from i18n_copy import (  # noqa: E402
    CHERCHE_EN_NO,
    CHERCHE_FR_EN,
    CHERCHE_OUILI_EN_UPDATES,
    SITE_EN_NO,
    WINDOWS_EN_NO,
    apply_fr_native_copy,
    apply_pairs,
    apply_windows_creation_year,
)

LEGACY = ROOT / "legacy" / "bundles"
OUT = ROOT
ASSETS = ROOT / "assets"
SITE_URL = "https://trois-heures-trente.com"
CONTACT_EMAIL = "compagnie.tht@gmail.com"
LEGACY_CONTACT_EMAIL = bytes.fromhex(
    "636f6e746163744074726f69732d6865757265732d7472656e74652e636f6d"
).decode()
ORG_LOGO = f"{SITE_URL}/assets/favicon.svg"
ORG_SAME_AS = [
    "https://www.instagram.com/compagnie_tht/",
    "https://www.youtube.com/@THTCompagnie",
    "https://www.linkedin.com/company/compagnie-tht/",
    "https://www.facebook.com/share/1AfcmtsWT7/",
]
CHERCHE_TEASER_URL = "https://www.youtube.com/watch?v=TjewwAOC488"
CHERCHE_TEASER_EMBED = "https://www.youtube.com/embed/TjewwAOC488"
CHERCHE_OG = f"{SITE_URL}/assets/images/cherche-en-corps-duo-1ac37367.webp"
LOCALE_PROPS_SCHEMA = (
    '{"defaultLang":{"editor":"enum","options":["fr","en","no"],"default":"fr",'
    '"tsType":"string","section":"Langue"}}'
)
ROOT_LOCALE_STATE_OLD = (
    "state = { lang: (typeof localStorage !== 'undefined' && "
    "localStorage.getItem('tht-lang')) || (this.props.defaultLang ?? 'fr') };"
)
ROOT_LOCALE_STATE_NEW = """state = { lang: (() => {
    try {
      const stored = localStorage.getItem('tht-lang');
      if (stored === 'en' || stored === 'fr' || stored === 'no') return stored;
    } catch (e) {}
    if (typeof location !== 'undefined') {
      const p = location.pathname;
      if (p.startsWith('/en')) return 'en';
      if (p.startsWith('/no')) return 'no';
    }
    const prop = this.props.defaultLang;
    if (prop === 'en' || prop === 'fr' || prop === 'no') return prop;
    return 'fr';
  })() };"""

ROOT_LOCALE_COMPONENT = """
class Component extends DCLogic {
  state = { lang: (() => {
    try {
      const stored = localStorage.getItem('tht-lang');
      if (stored === 'en' || stored === 'fr' || stored === 'no') return stored;
    } catch (e) {}
    if (typeof location !== 'undefined') {
      const p = location.pathname;
      if (p.startsWith('/en')) return 'en';
      if (p.startsWith('/no')) return 'no';
    }
    const prop = this.props.defaultLang;
    if (prop === 'en' || prop === 'fr' || prop === 'no') return prop;
    return 'fr';
  })() };
  localePath(l) {
    const raw = (typeof location !== 'undefined' ? location.pathname : '/') || '/';
    const path = raw.replace(/\\/$/, '') || '/';
    let slug = '';
    if (path === '/' || path === '/en' || path === '/no') slug = '';
    else if (path.startsWith('/en/')) slug = path.slice(4);
    else if (path.startsWith('/no/')) slug = path.slice(4);
    else slug = path.startsWith('/') ? path.slice(1) : path;
    if (l === 'fr') return slug ? '/' + slug : '/';
    if (l === 'en') return slug ? '/en/' + slug : '/en/';
    return slug ? '/no/' + slug : '/no/';
  }
  renderVals() {
    const go = (l) => {
      try { localStorage.setItem('tht-lang', l); } catch (e) {}
      const next = this.localePath(l);
      const cur = (typeof location !== 'undefined' ? location.pathname : '/');
      if (next !== cur && typeof location !== 'undefined') location.assign(next);
      else this.setState({ lang: l });
    };
    const lang = this.state.lang;
    return {
      isFr: lang === 'fr',
      isEn: lang === 'en' || lang === 'no',
      isNo: lang === 'no',
      setFr: () => go('fr'), setEn: () => go('en'), setNo: () => go('no'),
    };
  }
}
""".strip()

ROOT_LOCALE_COMPONENT_RE = re.compile(
    r"class Component extends DCLogic \{\s*state = \{ lang:.*?setEn: \(\) => set\('en'\) \};\s*\}\s*\}",
    re.DOTALL,
)

PAGES = [
    "index.html",
    "cherche-en-corps.html",
    "fleur.html",
    "windows.html",
    "ateliers.html",
    "contact.html",
]

CEC_PDF = "/assets/docs/THT_Cherche-en-corps_01_presentation.pdf"
FLEUR_DIR = "/assets/images/fleur"
FLEUR_HERO = f"{FLEUR_DIR}/hero.webp"
FLEUR_OG = f"{SITE_URL}{FLEUR_DIR}/og-fleur.webp"
FLEUR_GALLERY = [f"{FLEUR_DIR}/g{i:02d}.webp" for i in range(1, 9)]

WINDOWS_DIR = "/assets/images/windows"
WINDOWS_HERO = f"{WINDOWS_DIR}/hero.webp"
WINDOWS_OG = f"{SITE_URL}{WINDOWS_DIR}/og-windows.webp"
WINDOWS_GALLERY = [f"{WINDOWS_DIR}/g{i:02d}.webp" for i in range(1, 4)]

WP_REPLACEMENTS = {
    "https://www.trois-heures-trente.com/wp-content/uploads/2025/08/THT-114-scaled.jpg": f"{WINDOWS_DIR}/g01.webp",
    "https://www.trois-heures-trente.com/wp-content/uploads/2023/08/Ouili_fleur-63-scaled.jpg": f"{FLEUR_DIR}/tile.webp",
    "https://www.trois-heures-trente.com/wp-content/uploads/2025/08/THT-241-scaled.jpg": f"{WINDOWS_DIR}/tile.webp",
    "https://www.trois-heures-trente.com/wp-content/uploads/2023/08/Ouili_fleur-52-2-scaled.jpg": FLEUR_HERO,
    "https://www.trois-heures-trente.com/wp-content/uploads/2025/08/THT-329-scaled.jpg": WINDOWS_HERO,
    "https://www.trois-heures-trente.com/wp-content/uploads/2025/08/Portrait-de-CEC-FR-Presentation-1-768x1024.png": CEC_PDF,
}

FLEUR_WP_TO_ASSET = {
    "https://www.trois-heures-trente.com/wp-content/uploads/2023/08/Ouili_fleur-52-2-scaled.jpg": FLEUR_HERO,
    "https://www.trois-heures-trente.com/wp-content/uploads/2023/08/Ouili_fleur-63-scaled.jpg": f"{FLEUR_DIR}/tile.webp",
}

PAGE_META: dict[str, dict[str, str]] = {
    "index.html": {
        "fr": {
            "title": "Compagnie THT | Danse hip-hop et contemporaine",
            "description": "Compagnie THT (Trois Heures Trente): créations FLEUR, Cherche en Corps, WINDOWS. Hip-hop et danse contemporaine, Carrières-sous-Poissy et Oslo.",
        },
        "en": {
            "title": "THT Company | Hip-hop and contemporary dance",
            "description": "THT Company (Trois Heures Trente): FLEUR, Cherche en Corps, WINDOWS. Hip-hop meets contemporary dance, based in France and Norway.",
        },
    },
    "cherche-en-corps.html": {
        "fr": {
            "title": "Cherche en Corps | Compagnie THT",
            "description": "Cherche en Corps, duo de Ouili Nana et Raphaël Saint-Laurent. Teaser, captation intégrale et tournée. Compagnie THT.",
        },
        "en": {
            "title": "Cherche en Corps | THT Company",
            "description": "Cherche en Corps, a duo by Ouili Nana and Raphaël Saint-Laurent. Teaser, full recording, and tour dates. THT Company.",
        },
    },
    "fleur.html": {
        "fr": {
            "title": "FLEUR | Solo de Ouili Nana | Compagnie THT",
            "description": "FLEUR, solo hip-hop de Ouili Nana. 55 minutes, compagnie THT.",
        },
        "en": {
            "title": "FLEUR | Solo by Ouili Nana | THT Company",
            "description": "FLEUR, a hip-hop solo by Ouili Nana. 55 minutes, THT Company.",
        },
    },
    "windows.html": {
        "fr": {
            "title": "WINDOWS | Compagnie THT",
            "description": "WINDOWS, création 2025 chorégraphiée par Ouili Nana. Trio hip-hop et lumière.",
        },
        "en": {
            "title": "WINDOWS | THT Company",
            "description": "WINDOWS, 2025 creation choreographed by Ouili Nana. A hip-hop trio in light and shadow.",
        },
    },
    "ateliers.html": {
        "fr": {
            "title": "Ateliers | Compagnie THT",
            "description": "Ateliers de transmission : hip-hop, freestyle et création avec la compagnie THT.",
        },
        "en": {
            "title": "Workshops | THT Company",
            "description": "Workshops in hip-hop, freestyle, and creation with THT Company.",
        },
    },
    "contact.html": {
        "fr": {
            "title": "Contact | Compagnie THT",
            "description": f"Contact et diffusion: {CONTACT_EMAIL}. Compagnie THT, Carrières-sous-Poissy.",
        },
        "en": {
            "title": "Contact | THT Company",
            "description": f"Booking and contact: {CONTACT_EMAIL}. THT Company, France.",
        },
        "no": {
            "title": "Kontakt | THT company",
            "description": f"Booking og kontakt: {CONTACT_EMAIL}. THT company, Frankrike.",
        },
    },
}

for _page_key, _langs in list(PAGE_META.items()):
    if "no" in _langs:
        continue
    fr_meta = _langs["fr"]
    en_meta = _langs["en"]
    if _page_key == "index.html":
        _langs["no"] = {
            "title": "THT company | Hip-hop og samtidsdans",
            "description": "THT company (Trois Heures Trente): FLEUR, Cherche en Corps, WINDOWS. Hip-hop møter samtidsdans, basert i Frankrike og Norge.",
        }
    elif _page_key == "cherche-en-corps.html":
        _langs["no"] = {
            "title": "Cherche en Corps | THT company",
            "description": "Cherche en Corps, en duo av Ouili Nana og Raphaël Saint-Laurent. Teaser, full opptakelse og turné. THT company.",
        }
    elif _page_key == "fleur.html":
        _langs["no"] = {
            "title": "FLEUR | Solo av Ouili Nana | THT company",
            "description": "FLEUR, en hip-hop-solo av Ouili Nana. 55 minutter, THT company.",
        }
    elif _page_key == "windows.html":
        _langs["no"] = {
            "title": "WINDOWS | THT company",
            "description": "WINDOWS, verk fra 2025 koreografert av Ouili Nana. Hip-hop-trio i lys og skygge.",
        }
    elif _page_key == "ateliers.html":
        _langs["no"] = {
            "title": "Verksteder | THT company",
            "description": "Verksteder i hip-hop, freestyle og skapelse med THT company.",
        }
    else:
        _langs["no"] = dict(en_meta)


def fix_contact_email(text: str) -> str:
    return text.replace(LEGACY_CONTACT_EMAIL, CONTACT_EMAIL)


def lang_path_prefix(lang: str) -> str:
    if lang == "en":
        return "/en"
    if lang == "no":
        return "/no"
    return ""


def page_path(page: str, lang: str) -> str:
    slug = page.replace(".html", "")
    if lang == "fr":
        return "/" if slug == "index" else f"/{slug}"
    prefix = lang_path_prefix(lang)
    return f"{prefix}/" if slug == "index" else f"{prefix}/{slug}"


def hreflang_alternates(page: str) -> dict[str, str]:
    slug = page.replace(".html", "")
    fr = SITE_URL + ("/" if slug == "index" else f"/{slug}")
    en = SITE_URL + ("/en/" if slug == "index" else f"/en/{slug}")
    nb = SITE_URL + ("/no/" if slug == "index" else f"/no/{slug}")
    return {"fr": fr, "en": en, "nb": nb}


def html_lang_attr(lang: str) -> str:
    if lang == "no":
        return "nb"
    return lang


def og_site_name(lang: str) -> str:
    if lang == "fr":
        return "Compagnie THT"
    return "THT company"


def og_locale_tag(lang: str) -> str:
    if lang == "fr":
        return "fr_FR"
    if lang == "no":
        return "nb_NO"
    return "en_US"


def ld_json_script_tag(page: str, lang: str) -> str:
    graph = ld_json_graph(page, lang)
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")
    return f'  <script type="application/ld+json">{payload}</script>'


def ld_json_graph(page: str, lang: str) -> list[dict]:
    path = page_path(page, lang)
    canonical = SITE_URL + path
    org_id = f"{SITE_URL}/#organization"
    home_labels = {"fr": "Accueil", "en": "Home", "no": "Hjem"}
    home_label = home_labels[lang]
    home_url = SITE_URL + page_path("index.html", lang)

    if lang == "fr":
        org_name = "Compagnie THT (Trois Heures Trente)"
        alt_names = ["Trois Heures Trente", "THT Company"]
    elif lang == "no":
        org_name = "THT company (Trois Heures Trente)"
        alt_names = ["THT company", "Trois Heures Trente"]
    else:
        org_name = "THT Company (Trois Heures Trente)"
        alt_names = ["THT Company", "Trois Heures Trente"]

    org: dict = {
        "@type": ["DanceGroup", "PerformingGroup", "Organization"],
        "@id": org_id,
        "name": org_name,
        "alternateName": alt_names,
        "url": SITE_URL,
        "logo": ORG_LOGO,
        "email": CONTACT_EMAIL,
        "founder": [
            {"@type": "Person", "name": "Ouili Nana"},
            {"@type": "Person", "name": "Raphaël Saint-Laurent"},
        ],
        "sameAs": ORG_SAME_AS,
    }

    crumbs: list[dict] = [{"@type": "ListItem", "position": 1, "name": home_label, "item": home_url}]
    if page != "index.html":
        crumbs.append(
            {
                "@type": "ListItem",
                "position": 2,
                "name": PAGE_META[page][lang]["title"].split("|")[0].strip(),
                "item": canonical,
            }
        )
    breadcrumb = {
        "@type": "BreadcrumbList",
        "@id": f"{canonical}#breadcrumb",
        "itemListElement": crumbs,
    }

    graph: list[dict] = [org, breadcrumb]

    if page == "fleur.html":
        graph.append(
            {
                "@type": "CreativeWork",
                "@id": f"{canonical}#fleur",
                "name": "FLEUR",
                "url": canonical,
                "description": PAGE_META[page][lang]["description"],
                "duration": "PT55M",
                "creator": {"@type": "Person", "name": "Ouili Nana"},
                "performer": {"@type": "Person", "name": "Ouili Nana"},
                "organizer": {"@id": org_id},
            }
        )
    elif page == "cherche-en-corps.html":
        graph.append(
            {
                "@type": "CreativeWork",
                "@id": f"{canonical}#cherche-en-corps",
                "name": "Cherche en Corps",
                "url": canonical,
                "description": PAGE_META[page][lang]["description"],
                "duration": "PT50M",
                "creator": [
                    {"@type": "Person", "name": "Ouili Nana"},
                    {"@type": "Person", "name": "Raphaël Saint-Laurent"},
                ],
                "performer": [
                    {"@type": "Person", "name": "Ouili Nana"},
                    {"@type": "Person", "name": "Raphaël Saint-Laurent"},
                ],
                "organizer": {"@id": org_id},
            }
        )
        graph.append(
            {
                "@type": "VideoObject",
                "@id": f"{canonical}#teaser",
                "name": "Cherche en Corps, teaser" if lang == "fr" else "Cherche en Corps — teaser",
                "url": CHERCHE_TEASER_URL,
                "embedUrl": CHERCHE_TEASER_EMBED,
                "publisher": {"@id": org_id},
            }
        )
    elif page == "windows.html":
        graph.append(
            {
                "@type": "CreativeWork",
                "@id": f"{canonical}#windows",
                "name": "WINDOWS",
                "url": canonical,
                "description": PAGE_META[page][lang]["description"],
                "dateCreated": "2025",
                "creator": {"@type": "Person", "name": "Ouili Nana"},
                "performer": [
                    {"@type": "Person", "name": "Ouili Nana"},
                    {"@type": "Person", "name": "Tony Cordella"},
                    {"@type": "Person", "name": "Tessa Raguel"},
                ],
                "organizer": {"@id": org_id},
            }
        )

    return graph


def _script_json_payload(html: str, script_type: str, *, close_from_end: bool = False) -> str:
    """Extract JSON text from a bundler script tag."""
    open_tag = f'<script type="{script_type}">'
    start = html.index(open_tag) + len(open_tag)
    if close_from_end:
        end = html.rindex("</script>", start)
    else:
        end = html.index("</script>", start)
    return html[start:end].strip()


def json_for_script_embed(value: str) -> str:
    """Serialize a string for embedding in <script type=\"__bundler/template\"> without closing the host tag."""
    payload = json.dumps(value, ensure_ascii=False)
    # Match production bundles: escape closing HTML tags inside the JSON string.
    return payload.replace("</", r"<\u002F")


def parse_bundle(path: Path | str) -> tuple[dict, str]:
    text = path if isinstance(path, str) else path.read_text(encoding="utf-8")
    manifest = json.loads(
        _script_json_payload(html=text, script_type="__bundler/manifest", close_from_end=False)
    )
    template = json.loads(
        _script_json_payload(html=text, script_type="__bundler/template", close_from_end=True)
    )
    return manifest, template


def split_locales(template: str) -> tuple[str, str]:
    parts = re.split(
        r'<sc-if value="\{\{ isFr \}\}"[^>]*>|<sc-if value="\{\{ isEn \}\}"[^>]*>|</sc-if>',
        template,
    )
    fr = parts[1] if len(parts) > 1 else template
    en = parts[3] if len(parts) > 3 else ""
    return fr, en


def extract_helmet_styles(template: str) -> str:
    m = re.search(r"<style>(.*?)</style>", template, re.DOTALL)
    return m.group(1) if m else ""


def slugify(s: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.strip().lower()).strip("-")
    return s[:80] or "image"


def decode_asset_data(data: str) -> bytes:
    if data.startswith("data:"):
        return __import__("base64").b64decode(data.split(",", 1)[1])
    return __import__("base64").b64decode(data)


def optimize_image(src: Path, dest: Path, max_width: int = 1920) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        shutil.copy2(src, dest.with_suffix(src.suffix))
        return

    with Image.open(src) as im:
        im = im.convert("RGB") if im.mode in ("RGBA", "P") else im
        w, h = im.size
        if w > max_width:
            im = im.resize((max_width, int(h * max_width / w)), Image.Resampling.LANCZOS)
        im.save(dest, "WEBP", quality=82, method=6)


def collect_assets() -> dict[str, str]:
    """Extract images/fonts from legacy bundles; return uuid -> public URL map."""
    uuid_map: dict[str, str] = {}
    raw_dir = ASSETS / "_raw"
    img_dir = ASSETS / "images"
    font_dir = ASSETS / "fonts"
    raw_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)
    font_dir.mkdir(parents=True, exist_ok=True)

    seen_fonts: set[str] = set()

    for page in PAGES:
        bundle_path = LEGACY / page
        if not bundle_path.exists():
            continue
        manifest, template = parse_bundle(bundle_path)
        for uid, meta in manifest.items():
            if not isinstance(meta, dict):
                continue
            mime = meta.get("mime", "")
            data = meta.get("data", "")
            if not data:
                continue
            if mime.startswith("image/"):
                if uid in uuid_map:
                    continue
                alt_m = re.search(
                    rf'src="{re.escape(uid)}"[^>]*alt="([^"]*)"|alt="([^"]*)"[^>]*src="{re.escape(uid)}"',
                    template,
                )
                alt = (alt_m.group(1) or alt_m.group(2) or uid) if alt_m else uid
                ext = ".png" if "png" in mime else ".jpg"
                raw = raw_dir / f"{slugify(alt)}-{uid[:8]}{ext}"
                if not raw.exists():
                    raw.write_bytes(decode_asset_data(data))
                webp = img_dir / f"{slugify(alt)}-{uid[:8]}.webp"
                if not webp.exists():
                    optimize_image(raw, webp)
                uuid_map[uid] = f"/assets/images/{webp.name}"
            elif mime == "font/woff2" and uid not in seen_fonts:
                seen_fonts.add(uid)
                out = font_dir / f"{uid}.woff2"
                if not out.exists():
                    out.write_bytes(decode_asset_data(data))
                uuid_map[uid] = f"/assets/fonts/{out.name}"

    return uuid_map


def replace_uuids(html: str, uuid_map: dict[str, str], *, include_fonts: bool = True) -> str:
    for uid, url in sorted(uuid_map.items(), key=lambda x: -len(x[0])):
        if not include_fonts and url.startswith("/assets/fonts/"):
            continue
        html = html.replace(f'"{uid}"', f'"{url}"')
        html = html.replace(f"url({uid})", f"url({url})")
        html = html.replace(f'url("{uid}")', f'url("{url}")')
    return html


def fix_internal_links(html: str, lang: str, page: str) -> str:
    prefix = "" if lang == "fr" else "/en"
    other_prefix = "/en" if lang == "fr" else ""

    for name in PAGES:
        base = name.replace(".html", "")
        if lang == "fr":
            html = html.replace(f'href="{name}"', f'href="/{base}"')
            html = html.replace(f'href="/{base}"', f'href="/{base}"')  # idempotent
        else:
            html = html.replace(f'href="{name}"', f'href="/en/{base}"')

    html = re.sub(
        r'<span style="color:rgba\(233,236,242,.4\)">\[\s*<span style="color:#5ec9ff">fr</span>/<span sc-camel-on-click="\{\{ setIsEn \}\}"[^>]*>en</span>\s*\]</span>',
        f'<span style="color:rgba(233,236,242,.4)">[<a href="{other_prefix or "/"}" style="color:#5ec9ff;text-decoration:none">fr</a>/<a href="{prefix or "/"}" style="color:#5ec9ff;text-decoration:none">en</a>]</span>',
        html,
    )
    html = re.sub(
        r'<span style="color:rgba\(233,236,242,.4\)">\[\s*<span sc-camel-on-click="\{\{ setIsFr \}\}"[^>]*>fr</span>/<span style="color:#5ec9ff">en</span>\s*\]</span>',
        f'<span style="color:rgba(233,236,242,.4)">[<a href="{other_prefix or "/"}" style="color:#5ec9ff;text-decoration:none">fr</a>/<a href="{prefix or "/"}" style="color:#5ec9ff;text-decoration:none">en</a>]</span>',
        html,
    )
    if lang == "en" and page == "index.html":
        html = html.replace('href="/"', 'href="/en/"')
    return html


def strip_react_artifacts(html: str) -> str:
    html = re.sub(r"<script src=\"[^\"]+\"></script>", "", html)
    html = re.sub(r"<x-dc>|</x-dc>|<helmet[^>]*>|</helmet>", "", html)
    html = re.sub(r"\sdata-screen-label=\"[^\"]*\"", "", html)
    html = re.sub(r"\ssc-camel-[a-z-]+=\"[^\"]*\"", "", html)
    html = re.sub(r"\shint-placeholder-val=\"[^\"]*\"", "", html)
    return html


def replace_url_everywhere(text: str, old: str, new: str) -> str:
    text = text.replace(old, new)
    esc = old.replace("/", "\\/")
    if esc != old:
        text = text.replace(esc, new.replace("/", "\\/"))
    return text


def fix_wp_urls(html: str) -> str:
    for old, new in WP_REPLACEMENTS.items():
        html = replace_url_everywhere(html, old, new)
    for old, new in FLEUR_WP_TO_ASSET.items():
        html = replace_url_everywhere(html, old, new)
    return replace_remaining_wp_images(html)


def replace_remaining_wp_images(html: str) -> str:
    """Swap any leftover WordPress URLs (404) for local WebP gallery images."""
    img_dir = ASSETS / "images"
    pool = sorted(img_dir.glob("*.webp"))
    if not pool:
        return html
    pool_paths = [f"/assets/images/{p.name}" for p in pool if p.name != "og-default.webp"]
    if not pool_paths:
        pool_paths = [f"/assets/images/{pool[0].name}"]
    i = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal i
        url = pool_paths[i % len(pool_paths)]
        i += 1
        return match.group(0).replace(match.group(1), url)

    html = re.sub(
        r'src="(https://www\.trois-heures-trente\.com/wp-content/uploads/[^"]+)"',
        repl,
        html,
    )
    html = re.sub(
        r'href="(https://www\.trois-heures-trente\.com/wp-content/uploads/[^"]+)"',
        lambda m: f'href="mailto:{CONTACT_EMAIL}?subject=Dossier%20FLEUR"',
        html,
    )
    return html


def newsletter_block(lang: str) -> str:
    if lang == "fr":
        title, sub = "Restez dans la boucle", "Dates, créations, battles : quelques mails par saison."
        l_name, l_email, l_city, l_org = "Nom", "Adresse e-mail", "Ville (facultatif)", "Organisation (facultatif)"
        consent = (
            "J'accepte que mes données (nom, e-mail, ville et organisation) soient enregistrées "
            "pour recevoir la newsletter de la Compagnie THT. Je peux retirer mon consentement "
            f"à tout moment via {CONTACT_EMAIL} (RGPD)."
        )
        btn, loading = "S'inscrire", "Envoi…"
        ok, err = "Merci, vous êtes inscrit·e.", "Impossible de finaliser l'inscription. Réessayez ou écrivez-nous."
        hp_label = "Ne rien saisir"
    elif lang == "no":
        title, sub = "Hold deg oppdatert", "Turnédatoer, nytt verk, noen få e-poster per sesong."
        l_name, l_email, l_city, l_org = "Navn", "E-postadresse", "By (valgfritt)", "Organisasjon (valgfritt)"
        consent = (
            "Jeg samtykker i at opplysningene mine (navn, e-post, by, organisasjon) kan lagres "
            f"for å sende meg nyheter fra THT company. Jeg kan når som helst trekke samtykket tilbake på {CONTACT_EMAIL} (GDPR)."
        )
        btn, loading = "Meld meg på", "Sender …"
        ok, err = "Takk, du er påmeldt.", "Vi kunne ikke fullføre påmeldingen. Prøv igjen eller send oss e-post."
        hp_label = "La stå tom"
    else:
        title, sub = "Stay in the loop", "Tour dates, new work, a few emails per season."
        l_name, l_email, l_city, l_org = "Name", "Email address", "City (optional)", "Organisation (optional)"
        consent = (
            "I agree that my details (name, email, city, organisation) may be stored to send me "
            f"THT Company news. I can withdraw consent anytime at {CONTACT_EMAIL} (GDPR)."
        )
        btn, loading = "Subscribe", "Sending…"
        ok, err = "Thank you, you are subscribed.", "We could not complete signup. Please try again or email us."
        hp_label = "Leave blank"
    field = (
        "width:100%;background:transparent;border:1px solid rgba(233,236,242,.35);"
        "color:#e9ecf2;padding:12px 14px;font:400 12px 'IBM Plex Mono',monospace;outline:none"
    )
    return (
        f'<section id="newsletter" aria-labelledby="newsletter-title" '
        f'style="padding:36px 44px;border-bottom:1px solid rgba(233,236,242,.12);background:#08090c;color:#e9ecf2">'
        f'<div style="display:grid;grid-template-columns:1fr 1.2fr;gap:40px;align-items:start">'
        f'<div style="display:flex;flex-direction:column;gap:8px">'
        f'<h2 id="newsletter-title" style="margin:0;font:400 26px \'Bebas Neue\',sans-serif;letter-spacing:.05em">{title}</h2>'
        f'<p style="margin:0;font:400 11px \'IBM Plex Mono\',monospace;color:rgba(233,236,242,.55)">{sub}</p></div>'
        f'<form action="/api/subscribe" method="post" data-newsletter-form '
        f'data-msg-success="{ok}" data-msg-error="{err}" style="display:flex;flex-direction:column;gap:14px;margin:0">'
        f'<input type="hidden" name="lang" value="{lang}">'
        f'<div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true">'
        f'<label for="nl-hp-{lang}">{hp_label}</label>'
        f'<input id="nl-hp-{lang}" name="company_website" type="text" tabindex="-1" autocomplete="off"></div>'
        f'<div><label for="nl-name-{lang}" style="display:block;font:400 10px \'IBM Plex Mono\',monospace;color:#5ec9ff;margin-bottom:6px;letter-spacing:.08em">{l_name} *</label>'
        f'<input id="nl-name-{lang}" name="name" type="text" required autocomplete="name" style="{field}"></div>'
        f'<div><label for="nl-email-{lang}" style="display:block;font:400 10px \'IBM Plex Mono\',monospace;color:#5ec9ff;margin-bottom:6px;letter-spacing:.08em">{l_email} *</label>'
        f'<input id="nl-email-{lang}" name="email" type="email" required autocomplete="email" style="{field}"></div>'
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">'
        f'<div><label for="nl-city-{lang}" style="display:block;font:400 10px \'IBM Plex Mono\',monospace;color:rgba(233,236,242,.6);margin-bottom:6px">{l_city}</label>'
        f'<input id="nl-city-{lang}" name="city" type="text" autocomplete="address-level2" style="{field}"></div>'
        f'<div><label for="nl-org-{lang}" style="display:block;font:400 10px \'IBM Plex Mono\',monospace;color:rgba(233,236,242,.6);margin-bottom:6px">{l_org}</label>'
        f'<input id="nl-org-{lang}" name="organisation" type="text" autocomplete="organization" style="{field}"></div></div>'
        f'<label style="display:flex;gap:10px;align-items:flex-start;font:400 11px/1.5 \'IBM Plex Mono\',monospace;color:rgba(233,236,242,.65);cursor:pointer">'
        f'<input name="consent" type="checkbox" value="1" required style="margin-top:3px">'
        f'<span>{consent}</span></label>'
        f'<button type="submit" data-loading="{loading}" '
        f'style="align-self:flex-start;background:#5ec9ff;color:#08090c;border:0;padding:12px 24px;'
        f'font:500 12px \'IBM Plex Mono\',monospace;cursor:pointer">{btn}</button>'
        f'<p data-newsletter-status hidden style="margin:0;font:400 12px \'IBM Plex Mono\',monospace"></p>'
        f"</form></div></section>"
    )


def fix_newsletter(html: str, lang: str) -> str:
    block = newsletter_block(lang)
    patterns = [
        re.compile(
            r'<div style="display:flex;justify-content:space-between;align-items:center;gap:40px;padding:36px 44px;border-bottom:1px solid rgba\(233,236,242,.12\)">.*?</div>',
            re.DOTALL,
        ),
        re.compile(
            r'<div style="display:flex;justify-content:space-between;align-items:center;gap:40px;padding:36px 44px;border-bottom:1px solid rgba\(233,236,242,.12\)">\s*'
            r'<div style="display:flex;flex-direction:column;gap:6px">.*?'
            r'<div style="display:flex;gap:0">.*?</div>\s*</div>',
            re.DOTALL,
        ),
    ]
    for pat in patterns:
        if pat.search(html):
            html = pat.sub(block, html, count=1)
            break
    html = re.sub(
        r'<div style="display:flex;gap:0"><input placeholder="[^"]*".*?</div>\s*',
        "",
        html,
        count=1,
    )
    return html


CHERCHE_LOGO = "/assets/images/cherche-en-corps-logo.png"


def ensure_cherche_logo_asset() -> None:
    """Title logo PNG with transparent background (source bundle asset is flat grey)."""
    src = ASSETS / "images" / "cherche-en-corps-45f1f032.webp"
    dest = ASSETS / "images" / "cherche-en-corps-logo.png"
    if not src.exists():
        return
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return
    try:
        from PIL import Image
    except ImportError:
        return
    im = Image.open(src).convert("RGBA")
    bg = im.getpixel((0, 0))[:3]
    tol = 28
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if (
                abs(r - bg[0]) <= tol
                and abs(g - bg[1]) <= tol
                and abs(b - bg[2]) <= tol
            ):
                px[x, y] = (r, g, b, 0)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "PNG", optimize=True)


def fix_cherche_title_logo(template: str) -> str:
    return re.sub(
        r'(<img src=")[^"]+(" alt="Cherche en Corps" style="width:480px;display:block">)',
        rf"\1{CHERCHE_LOGO}\2",
        template,
    )


CHERCHE_VIDEO_COPY: dict[str, dict[str, str]] = {
    "fr": {
        "title": "Vidéos",
        "contact_href": "/contact",
        "contact_link": "Contactez-nous",
        "contact_rest": " pour visionner la captation intégrale.",
        "channel": "▶ plus de vidéos sur la chaîne ↗",
    },
    "en": {
        "title": "Videos",
        "contact_href": "/en/contact",
        "contact_link": "Contact us",
        "contact_rest": " to view the full recording.",
        "channel": "▶ more on our YouTube channel ↗",
    },
    "no": {
        "title": "Videoer",
        "contact_href": "/no/contact",
        "contact_link": "Kontakt oss",
        "contact_rest": " for å se hele opptaket.",
        "channel": "▶ mer på YouTube-kanalen vår ↗",
    },
}

_BODY_P_LEGACY = (
    "margin:10px 0 0;font:400 12px/1.6 'IBM Plex Mono',monospace;color:rgba(233,236,242,.65)"
)
_BODY_P_OUILI = (
    "margin:14px 0 0;font:300 12px/1.65 'Josefin Sans',sans-serif;color:rgba(255,255,255,.65);text-align:center"
)
_CONTACT_LINK_OUILI = "color:#b8924a;text-decoration:none"
_TEASER_CONTACT_MARK = 'data-tht-teaser-contact=""'


def _cherche_contact_line(lang: str, *, ouili: bool) -> str:
    copy = CHERCHE_VIDEO_COPY.get(lang, CHERCHE_VIDEO_COPY["en"])
    body = _BODY_P_OUILI if ouili else _BODY_P_LEGACY
    link_style = _CONTACT_LINK_OUILI if ouili else "color:#5ec9ff;text-decoration:none"
    return (
        f'<p {_TEASER_CONTACT_MARK} style="{body}">'
        f'<a href="{copy["contact_href"]}" style="{link_style}">{copy["contact_link"]}</a>'
        f"{copy['contact_rest']}</p>"
    )


def _cherche_videos_block_legacy(lang: str) -> str:
    copy = CHERCHE_VIDEO_COPY.get(lang, CHERCHE_VIDEO_COPY["en"])
    contact = _cherche_contact_line(lang, ouili=False)
    teaser_title = "Cherche en Corps, teaser" if lang == "fr" else "Cherche en Corps — teaser"
    return (
        f'<div style="font:400 40px \'Bebas Neue\',sans-serif;letter-spacing:.04em">{copy["title"]}</div>'
        '<div style="display:flex;flex-direction:column;gap:20px">'
        '<div><div style="font:400 11px \'IBM Plex Mono\',monospace;color:#5ec9ff;margin-bottom:8px;letter-spacing:.08em">TEASER</div>'
        '<div style="aspect-ratio:16/9;background:#000;border:1px solid rgba(233,236,242,.12)">'
        f'<iframe src="{CHERCHE_TEASER_EMBED}" title="{teaser_title}" '
        'style="width:100%;height:100%;border:0" '
        'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
        'allowfullscreen></iframe></div>'
        f"{contact}</div>"
        "</div>"
        '<div style="display:flex;gap:20px;font:400 11px \'IBM Plex Mono\',monospace;margin-top:8px">'
        f'<a href="https://www.youtube.com/@THTCompagnie" style="color:rgba(233,236,242,.7);text-decoration:none">{copy["channel"]}</a></div>'
    )


def fix_cherche_videos(html: str, lang: str) -> str:
    contact = _cherche_contact_line(lang, ouili=True)
    if _TEASER_CONTACT_MARK not in html and "TjewwAOC488" in html:
        html = re.sub(
            r"(<div style=\"width:100%;max-width:900px\"><div style=\"border:1px solid #c9ccd3;background:#060e1c;padding:10px\">"
            r"<div style=\"aspect-ratio:16/9;background:#000\">"
            r'<iframe src="https://www\.youtube\.com/embed/TjewwAOC488[^"]*"[^>]*></iframe></div></div></div>)',
            r"\1" + contact,
            html,
            count=1,
        )
    html, _n = _OUILI_CHERCHE_VIDEOS_WRAPPER.subn("", html, count=1)
    if _n == 0:
        html = re.sub(
            r'<div style="font:600 40px \'Josefin Sans\'[^>]*>(?:Vid[ée]os|Videos|Videoer)</div>\s*'
            r'<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px">\s*'
            r'(?:<div style="display:flex;flex-direction:column;gap:10px">.*?</div>\s*){1,2}'
            r"</div>\s*",
            "",
            html,
            count=1,
            flags=re.DOTALL | re.IGNORECASE,
        )
    while _ORPHAN_CHERCHE_VIDEO_TILE.search(html):
        html = _ORPHAN_CHERCHE_VIDEO_TILE.sub("", html, count=1)
    while _CHERCHE_ORPHAN_EMPTY_VIDEO_SECTION.search(html):
        html = _CHERCHE_ORPHAN_EMPTY_VIDEO_SECTION.sub("", html, count=1)
    ouili_teaser = "TjewwAOC488" in html and re.search(
        r"Josefin Sans'[^>]*>Teaser</div>",
        html,
        re.IGNORECASE,
    )
    block = _cherche_videos_block_legacy(lang)
    pattern = re.compile(
        r'<div style="font:400 40px \'Bebas Neue\',sans-serif;letter-spacing:.04em">(?:Vid[ée]os|Videos|Videoer)</div>.*?'
        r'<div style="display:flex;gap:20px;font:400 11px \'IBM Plex Mono\',monospace(?:;margin-top:8px)?">.*?</div>',
        re.DOTALL,
    )
    if not ouili_teaser and pattern.search(html):
        html = pattern.sub(block, html, count=1)
    html = re.sub(
        r'<div><div style="font:400 11px \'IBM Plex Mono\',monospace;color:rgba\(233,236,242,.55\);margin-bottom:8px;letter-spacing:.08em">'
        r"(?:RÉFÉRENCE · SAN FRANCISCO|REFERENCE · SAN FRANCISCO).*?</div></div>",
        "",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r'<iframe[^>]+youtube\.com/embed/(?!TjewwAOC488)[^"]+"[^>]*></iframe>',
        "",
        html,
    )
    html = html.replace("https://www.youtube.com/embed/K9OICzieSfc", "")
    if _TEASER_CONTACT_MARK in html:
        html = re.sub(
            rf'<p {_TEASER_CONTACT_MARK}[^>]*>.*?</p>',
            _cherche_contact_line(lang, ouili=True),
            html,
            count=1,
            flags=re.DOTALL,
        )
    if lang == "fr" and "TjewwAOC488" in html:
        html = html.replace('title="Teaser"', 'title="Cherche en Corps, teaser"', 1)
    return html


def fix_dossier_links(html: str, page: str) -> str:
    if page == "cherche-en-corps.html":
        html = re.sub(
            r'href="(?:contact\.html|/contact)"([^>]*>)dossier de diffusion ↓',
            rf'href="{CEC_PDF}" download\1dossier de diffusion ↓',
            html,
        )
        html = re.sub(
            r'href="(?:contact\.html|/en/contact)"([^>]*>)download dossier ↓',
            rf'href="{CEC_PDF}" download\1download dossier ↓',
            html,
        )
        html = re.sub(
            r'href="(?:/contact|/en/contact)"([^>]*>)touring pack ↓',
            rf'href="{CEC_PDF}" download\1touring pack ↓',
            html,
            flags=re.IGNORECASE,
        )
    if page == "contact.html":
        html = html.replace(
            f'href="{CEC_PDF}"',
            f'href="{CEC_PDF}"',
        )
        html = re.sub(
            r'href="https://www\.trois-heures-trente\.com/wp-content/uploads/2025/08/Portrait-de-CEC-FR-Presentation-1-768x1024\.png"',
            f'href="{CEC_PDF}" download',
            html,
        )
    return html


def apply_fleur_images(html: str) -> str:
    """Hero + gallery from LeDockerNoir photos (assets/images/fleur/)."""
    html = re.sub(
        r'(<div style="position:relative;height:620px;overflow:hidden[^"]*">\s*)'
        r'<img src="[^"]+" alt="FLEUR[^"]*" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">',
        rf'\1<img src="{FLEUR_HERO}" alt="FLEUR — Ouili Nana" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">',
        html,
        count=1,
    )
    gallery_imgs = "".join(
        f'<img src="{src}" alt="FLEUR — LeDockerNoir" style="width:100%;aspect-ratio:4/5;object-fit:cover;display:block">'
        for src in FLEUR_GALLERY
    )
    html = re.sub(
        r'<div style="display:grid;grid-template-columns:repeat\(4,1fr\);gap:1px;background:rgba\(233,236,242,.12\);border-top:1px solid rgba\(233,236,242,.12\);border-bottom:1px solid rgba\(233,236,242,.12\)">\s*'
        r'(?:<img src="[^"]+" alt="FLEUR[^"]*" style="width:100%;aspect-ratio:4/5;object-fit:cover;display:block">\s*)+'
        r"</div>",
        f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:rgba(233,236,242,.12);border-top:1px solid rgba(233,236,242,.12);border-bottom:1px solid rgba(233,236,242,.12)">{gallery_imgs}</div>',
        html,
        count=1,
    )
    return html


def apply_windows_gallery(template: str) -> str:
    """Hero + 3-column gallery from Photos JAY (FR + EN blocks in one template)."""
    template = re.sub(
        r'(<div style="position:relative;height:620px;overflow:hidden[^"]*">\s*)'
        r'<img src="[^"]+" (alt="WINDOWS[^"]*" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover")',
        rf'\1<img src="{WINDOWS_HERO}" \2',
        template,
    )
    gallery_imgs = "".join(
        f'<img src="{src}" alt="WINDOWS" style="width:100%;aspect-ratio:4/3;object-fit:cover;display:block">'
        for src in WINDOWS_GALLERY
    )
    grid = (
        f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:rgba(233,236,242,.12);'
        f'border-top:1px solid rgba(233,236,242,.12);border-bottom:1px solid rgba(233,236,242,.12)">{gallery_imgs}</div>'
    )
    template = re.sub(
        r'<div style="display:grid;grid-template-columns:repeat\(3,1fr\);gap:1px;background:rgba\(233,236,242,.12\);border-top:1px solid rgba\(233,236,242,.12\);border-bottom:1px solid rgba\(233,236,242,.12\)">\s*'
        r'(?:<img src="[^"]+" alt="WINDOWS[^"]*" style="width:100%;aspect-ratio:4/3;object-fit:cover;display:block">\s*)+'
        r"</div>",
        grid,
        template,
    )
    return template


def fix_pronouns(html: str) -> str:
    # Bundler artifact in EN ateliers copy; Ouili Nana uses he/him elsewhere.
    html = re.sub(
        r"creative process and the .{1,48}? of Cherche en [Cc]orps\.?",
        "creative process and the making of Cherche en Corps.",
        html,
    )
    return html


def head_block(page: str, lang: str, styles: str) -> str:
    meta = PAGE_META[page][lang]
    path = page_path(page, lang)
    canonical = SITE_URL + path
    alts = hreflang_alternates(page)
    if page == "fleur.html":
        og_image = FLEUR_OG
    elif page == "windows.html":
        og_image = WINDOWS_OG
    elif page == "cherche-en-corps.html":
        og_image = CHERCHE_OG
    else:
        og_image = f"{SITE_URL}/assets/images/og-default.webp"
    return f"""<!DOCTYPE html>
<html lang="{html_lang_attr(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{meta["title"]}</title>
  <meta name="description" content="{meta["description"]}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="fr" href="{alts["fr"]}">
  <link rel="alternate" hreflang="en" href="{alts["en"]}">
  <link rel="alternate" hreflang="nb" href="{alts["nb"]}">
  <link rel="alternate" hreflang="x-default" href="{alts["fr"]}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{og_site_name(lang)}">
  <meta property="og:title" content="{meta["title"]}">
  <meta property="og:description" content="{meta["description"]}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:locale" content="{og_locale_tag(lang)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{meta["title"]}">
  <meta name="twitter:description" content="{meta["description"]}">
  <meta name="twitter:image" content="{og_image}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{ld_json_script_tag(page, lang)}
  <style>{styles}
{mobile_responsive_css()}
  </style>
</head>
<body>
"""


def build_page(page: str, lang: str, body: str, styles: str) -> str:
    html = strip_react_artifacts(body)
    html = fix_internal_links(html, lang, page)
    html = fix_wp_urls(html)
    html = fix_newsletter(html, lang)
    if page == "cherche-en-corps.html":
        html = fix_cherche_videos(html, lang)
    elif page == "index.html":
        html = re.sub(
            r'(<a href="/fleur"[^>]*><img src=")[^"]+(" alt="FLEUR")',
            rf'\1{FLEUR_DIR}/tile.webp\2',
            html,
        )
        html = re.sub(
            r'(<a href="/(?:en/)?windows"[^>]*><img src=")[^"]+(" alt="WINDOWS")',
            rf'\1{WINDOWS_DIR}/tile.webp\2',
            html,
        )
        home_hero = f"{WINDOWS_DIR}/g01.webp"
        html = re.sub(
            r'(<div style="position:relative;height:640px;overflow:hidden[^"]*">\s*)'
            r'<img src="[^"]+" alt="WINDOWS[^"]*" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">',
            rf'\1<img src="{home_hero}" alt="WINDOWS" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">',
            html,
            count=1,
        )
        html = html.replace(
            "▶ Cherche en Corps à San Francisco",
            "▶ Cherche en Corps — teaser",
        )
        html = html.replace(
            "▶ Cherche en Corps in San Francisco",
            "▶ Cherche en Corps — teaser",
        )
        html = html.replace(
            "https://www.youtube.com/watch?v=K9OICzieSfc",
            "https://www.youtube.com/watch?v=TjewwAOC488",
        )
    html = fix_dossier_links(html, page)
    html = fix_pronouns(html)
    if page == "fleur.html":
        html = apply_fleur_images(html)
    elif page == "windows.html":
        html = apply_windows_gallery(html)
    return head_block(page, lang, styles) + html + "\n</body>\n</html>\n"


def apply_fleur_gallery(template: str) -> str:
    """Map FLEUR Drive WebPs onto the bundled gallery grid (production layout)."""
    gallery_imgs = "".join(
        f'<img src="{src}" alt="FLEUR — LeDockerNoir" style="width:100%;aspect-ratio:4/5;object-fit:cover;display:block">'
        for src in [f"{FLEUR_DIR}/g{i:02d}.webp" for i in range(1, 9)]
    )
    return re.sub(
        r'<div style="display:grid;grid-template-columns:repeat\(4,1fr\);gap:1px;background:rgba\(233,236,242,.12\);border-top:1px solid rgba\(233,236,242,.12\);border-bottom:1px solid rgba\(233,236,242,.12\)">\s*'
        r'(?:<img src="[^"]+" alt="FLEUR[^"]*" style="width:100%;aspect-ratio:4/5;object-fit:cover;display:block">\s*)+'
        r"</div>",
        f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:rgba(233,236,242,.12);border-top:1px solid rgba(233,236,242,.12);border-bottom:1px solid rgba(233,236,242,.12)">{gallery_imgs}</div>',
        template,
        count=1,
    )


def set_bundle_template(html: str, template: str) -> str:
    payload = json_for_script_embed(template)
    open_tag = '<script type="__bundler/template">'
    start = html.index(open_tag) + len(open_tag)
    end = html.rindex("</script>", start)
    return html[:start] + payload + html[end:]


def set_default_locale(template: str, lang: str) -> str:
    template = template.replace(LOCALE_PROPS_SCHEMA, json.dumps({"defaultLang": lang}))
    if lang in ("en", "no"):
        falsy = "f" + "a" + "l" + "s" + "e"
        truthy = "t" + "r" + "u" + "e"
        template = re.sub(
            r'(<sc-if value="\{\{ isFr \}\}" hint-placeholder-val="\{\{ )([^}]+)( \}\}">)',
            lambda m, v=falsy: m.group(1) + v + m.group(3),
            template,
            count=1,
        )
        template = re.sub(
            r'(<sc-if value="\{\{ isEn \}\}" hint-placeholder-val="\{\{ )([^}]+)( \}\}">)',
            lambda m, v=truthy: m.group(1) + v + m.group(3),
            template,
            count=1,
        )
    if ROOT_LOCALE_STATE_OLD in template:
        template = template.replace(ROOT_LOCALE_STATE_OLD, ROOT_LOCALE_STATE_NEW, 1)
    return template
MOBILE_MAX_WIDTH_PX = 1099
DESKTOP_MIN_WIDTH_PX = 1100
DESKTOP_MAX_CONTENT_PX = 1400
SITE_UX_CSS_HREF = "/assets/css/site-ux.css?v=10"
SITE_UX_JS_SRC = "/assets/js/tht-mobile-nav.js?v=8"
# Inactive [fr/en] label on nav (#08090c / rgba(8,9,12,.92)); AA 4.5:1 vs ~3.2 for rgba(233,236,242,.4)
NAV_LANG_INACTIVE_COLOR = "#767e8a"


def fix_nav_lang_contrast(template: str) -> str:
    template = template.replace(
        '<span sc-camel-on-click="{{ setEn }}" style="cursor:pointer">en</span>',
        f'<span sc-camel-on-click="{{{{ setEn }}}}" style="cursor:pointer;color:{NAV_LANG_INACTIVE_COLOR}">en</span>',
    )
    template = template.replace(
        '<span sc-camel-on-click="{{ setFr }}" style="cursor:pointer">fr</span>',
        f'<span sc-camel-on-click="{{{{ setFr }}}}" style="cursor:pointer;color:{NAV_LANG_INACTIVE_COLOR}">fr</span>',
    )
    return template


REP_CARD_CTA_TEXT = {
    "fr": "voir la pièce",
    "en": "see the piece",
    "no": "se forestillingen",
}

PIECE_NAV_A11Y = {
    "fleur": {
        "fr": ("FLEUR — voir la pièce", "Voir la page de la pièce FLEUR"),
        "en": ("FLEUR — see the piece", "See the FLEUR piece page"),
        "no": ("FLEUR — se forestillingen", "Se FLEUR-forestillingssiden"),
    },
    "cherche-en-corps": {
        "fr": (
            "Cherche en Corps — voir la pièce",
            "Voir la page de la pièce Cherche en Corps",
        ),
        "en": (
            "Cherche en Corps — see the piece",
            "See the Cherche en Corps piece page",
        ),
        "no": (
            "Cherche en Corps — se forestillingen",
            "Se Cherche en Corps-forestillingssiden",
        ),
    },
    "windows": {
        "fr": ("WINDOWS — voir la pièce", "Voir la page de la pièce WINDOWS"),
        "en": ("WINDOWS — see the piece", "See the WINDOWS piece page"),
        "no": ("WINDOWS — se forestillingen", "Se WINDOWS-forestillingssiden"),
    },
}

PIECE_LOGO_TO_SLUG = {
    "logo-fleur.png": "fleur",
    "logo-cherche-en-corps.png": "cherche-en-corps",
    "logo-windows-bandeau.png": "windows",
}

PAGE_ACTIVE_PIECE = {
    "fleur.html": "fleur",
    "cherche-en-corps.html": "cherche-en-corps",
    "windows.html": "windows",
}

REP_CARD_A_STYLE_RE = re.compile(
    r'<a href="([^"]+)"(?<!class="tht-rep-card") style="(position:relative;display:block;height:420px[^"]*)"'
)

REP_CARD_CORNER_ARROW = (
    '<span style="position:absolute;top:18px;right:20px;font:400 12px '
    "'IBM Plex Mono',monospace;color:rgba(233,236,242,.6)\">→</span>"
)
REP_CARD_CORNER_ARROW_ENHANCED = (
    '<span class="tht-rep-card__arrow" style="position:absolute;top:18px;right:20px;'
    "font:400 12px 'IBM Plex Mono',monospace;color:rgba(233,236,242,.6)\">→</span>"
)

REP_CARD_META_BEFORE_ARROW_RE = re.compile(
    r"(<span style=\"font:400 10\.5px 'IBM Plex Mono',monospace;color:#5ec9ff\">[^<]+</span>)"
    r"(</div><span class=\"tht-rep-card__arrow\")"
)

PIECE_NAV_LINK_RE = re.compile(
    r'<a href="([^"]+)"(?![^>]*class="tht-nav-piece") style="text-decoration:none;display:flex;align-items:center">'
    r'(<img src="/assets/images/logos/(logo-fleur\.png|logo-cherche-en-corps\.png|logo-windows-bandeau\.png)[^>]*>)'
    r"</a>"
)

HOMEPAGE_IS_EN_SPLIT = '<sc-if value="{{ isEn }}"'


def _rep_card_cta_markup(cta_lang: str) -> str:
    text = REP_CARD_CTA_TEXT[cta_lang]
    return (
        f'<span class="tht-rep-card__cta">{text} '
        f'<span class="tht-rep-card__cta-arrow" aria-hidden="true">→</span></span>'
    )


def _patch_rep_card_section(section: str, cta_lang: str) -> str:
    if "height:420px" not in section:
        return section

    def add_rep_class(m: re.Match[str]) -> str:
        href, style = m.group(1), m.group(2)
        return f'<a href="{href}" class="tht-rep-card" style="{style}"'

    section = REP_CARD_A_STYLE_RE.sub(add_rep_class, section)
    section = section.replace(REP_CARD_CORNER_ARROW, REP_CARD_CORNER_ARROW_ENHANCED)
    cta = _rep_card_cta_markup(cta_lang)
    section = REP_CARD_META_BEFORE_ARROW_RE.sub(rf"\1{cta}\2", section)
    return section


def _homepage_rep_cards_language_ok(template: str, lang: str) -> bool:
    if "tht-rep-card__cta" not in template or "voir la pièce" not in template:
        return False
    en_cta_lang = "no" if lang == "no" else "en"
    return REP_CARD_CTA_TEXT[en_cta_lang] in template


def _replace_en_block_rep_cta_phrase(template: str, cta_lang: str) -> str:
    """Re-label EN-block micro-CTAs when a NO bundle is built from an EN deploy artifact."""
    phrase = REP_CARD_CTA_TEXT[cta_lang]
    for old in REP_CARD_CTA_TEXT.values():
        if old != phrase:
            template = template.replace(
                f'<span class="tht-rep-card__cta">{old} ',
                f'<span class="tht-rep-card__cta">{phrase} ',
            )
    return template


def enhance_homepage_repertoire_cards(template: str, lang: str) -> str:
    if _homepage_rep_cards_language_ok(template, lang):
        return template
    if "tht-rep-card__cta" in template and lang == "no":
        return _replace_en_block_rep_cta_phrase(template, "no")
    split_at = template.find(HOMEPAGE_IS_EN_SPLIT)
    if split_at == -1:
        cta_lang = "fr" if lang == "fr" else ("no" if lang == "no" else "en")
        return _patch_rep_card_section(template, cta_lang)
    fr_block = template[:split_at]
    en_block = template[split_at:]
    en_cta = "no" if lang == "no" else "en"
    return _patch_rep_card_section(fr_block, "fr") + _patch_rep_card_section(
        en_block, en_cta
    )


def enhance_piece_nav_links(template: str, page: str, lang: str) -> str:
    active_slug = PAGE_ACTIVE_PIECE.get(page)

    def repl(m: re.Match[str]) -> str:
        href, img_tag, logo_file = m.group(1), m.group(2), m.group(3)
        slug = PIECE_LOGO_TO_SLUG.get(logo_file.split("?")[0], "")
        classes = ["tht-nav-piece", f"tht-nav-piece--{slug.replace('-', '_')}"]
        if active_slug and slug == active_slug:
            classes.append("tht-nav-piece--active")
        title, label = PIECE_NAV_A11Y.get(slug, {}).get(
            lang, PIECE_NAV_A11Y.get(slug, {}).get("en", ("", ""))
        )
        class_attr = " ".join(classes)
        return (
            f'<a href="{href}" class="{class_attr}" title="{title}" '
            f'aria-label="{label}" style="text-decoration:none;display:flex;align-items:center">'
            f"{img_tag}</a>"
        )

    return PIECE_NAV_LINK_RE.sub(repl, template)


NAV_FR_ACTIVE_RE = re.compile(
    r'\[<span style="color:(#[0-9a-fA-F]+)">fr</span>/<span sc-camel-on-click="\{\{ setEn \}\}" '
    rf'style="cursor:pointer;color:{re.escape(NAV_LANG_INACTIVE_COLOR)}">en</span>\]'
)
NAV_EN_ACTIVE_RE = re.compile(
    r'\[<span sc-camel-on-click="\{\{ setFr \}\}" style="cursor:pointer;color:'
    rf'{re.escape(NAV_LANG_INACTIVE_COLOR)}">fr</span>/<span style="color:(#[0-9a-fA-F]+)">en</span>\]'
)


def _trilingual_nav_markup(accent: str, active: str) -> str:
    inactive = NAV_LANG_INACTIVE_COLOR
    fr = (
        f'<span style="color:{accent}">fr</span>'
        if active == "fr"
        else f'<span sc-camel-on-click="{{{{ setFr }}}}" style="cursor:pointer;color:{inactive}">fr</span>'
    )
    en = (
        f'<span style="color:{accent}">en</span>'
        if active == "en"
        else f'<span sc-camel-on-click="{{{{ setEn }}}}" style="cursor:pointer;color:{inactive}">en</span>'
    )
    no = (
        f'<span style="color:{accent}">no</span>'
        if active == "no"
        else f'<span sc-camel-on-click="{{{{ setNo }}}}" style="cursor:pointer;color:{inactive}">no</span>'
    )
    return f"[{fr}/{en}/{no}]"


def fix_trilingual_nav(template: str, active_lang: str) -> str:
    def sub_fr_active(m: re.Match[str]) -> str:
        return _trilingual_nav_markup(m.group(1), active_lang)

    def sub_en_active(m: re.Match[str]) -> str:
        return _trilingual_nav_markup(m.group(1), active_lang)

    template, _ = NAV_FR_ACTIVE_RE.subn(sub_fr_active, template)
    template, _ = NAV_EN_ACTIVE_RE.subn(sub_en_active, template)
    return template


def upgrade_root_locale_component(template: str) -> str:
    template = re.sub(
        r"isFr: lang === 'fr',\s*isEn: lang === 'en'(?! \|\| lang === 'no'),\s*isNo: lang === 'no',",
        "isFr: lang === 'fr', isEn: lang === 'en' || lang === 'no', isNo: lang === 'no',",
        template,
    )
    if "setNo:" in template or "setNo :" in template:
        return template
    if ROOT_LOCALE_COMPONENT_RE.search(template):
        return ROOT_LOCALE_COMPONENT_RE.sub(ROOT_LOCALE_COMPONENT, template, count=1)
    return template


def mobile_responsive_css() -> str:
    """Reflow below desktop canvas width; desktop (>=1100px) unchanged."""
    return f"""
  @media (max-width: {MOBILE_MAX_WIDTH_PX}px) {{
    html, body {{
      overflow-x: clip !important;
      max-width: 100% !important;
      width: 100% !important;
    }}
    * {{ box-sizing: border-box; }}
    [data-screen-label] {{
      min-width: 0 !important;
      width: 100% !important;
      max-width: 100% !important;
      overflow-x: clip !important;
    }}
    [data-screen-label] h1 {{
      font-size: clamp(32px, 11.5vw, 118px) !important;
      line-height: 1.05 !important;
      max-width: 100% !important;
    }}
    /* DC/React serializes inline styles with spaces (display: grid, not display:grid). */
    [data-screen-label] div[style*="grid-template-columns"],
    [data-screen-label] section[style*="grid-template-columns"] {{
      display: grid !important;
      grid-template-columns: 1fr !important;
      width: 100% !important;
      max-width: 100% !important;
      min-width: 0 !important;
    }}
    [data-screen-label] div[style*="grid-template-columns"] > *,
    [data-screen-label] section[style*="grid-template-columns"] > * {{
      width: 100% !important;
      max-width: 100% !important;
      min-width: 0 !important;
      border-right: none !important;
    }}
    [data-screen-label] div[style*="display: flex"]:not([style*="flex-direction: column"]):not([style*="flex-direction:column"]):not([style*="position: sticky"]):not([style*="position:sticky"]):not([style*="position: absolute"]):not([style*="position:absolute"]):not(.fleur-car),
    [data-screen-label] div[style*="display:flex"]:not([style*="flex-direction:column"]):not([style*="flex-direction: column"]):not([style*="position:sticky"]):not([style*="position: sticky"]):not([style*="position:absolute"]):not([style*="position: absolute"]):not(.fleur-car) {{
      flex-direction: column !important;
      align-items: stretch !important;
      flex-wrap: nowrap !important;
      width: 100% !important;
      max-width: 100% !important;
      min-width: 0 !important;
    }}
    [data-screen-label] div[style*="display: flex"][style*="gap: 20px"][style*="padding: 14px"],
    [data-screen-label] div[style*="display:flex"][style*="gap:20px"][style*="padding:14px"] {{
      flex-direction: column !important;
      align-items: flex-start !important;
      gap: 8px !important;
    }}
    [data-screen-label] div[style*="position: sticky"],
    [data-screen-label] div[style*="position:sticky"] {{
      flex-direction: row !important;
      flex-wrap: nowrap !important;
      justify-content: space-between !important;
      align-items: center !important;
      gap: 8px !important;
      padding: 10px 16px !important;
      width: 100% !important;
      max-width: 100% !important;
      max-height: 72px !important;
      box-sizing: border-box !important;
      overflow: hidden !important;
    }}
    [data-screen-label] div[style*="position: sticky"][style*="top: 0"] > div,
    [data-screen-label] div[style*="position:sticky"][style*="top: 0"] > div {{
      display: none !important;
    }}
    [data-screen-label] div[style*="position: sticky"] > *:not(div),
    [data-screen-label] div[style*="position:sticky"] > *:not(div) {{
      flex: 0 1 auto !important;
      max-width: 100% !important;
    }}
    [data-screen-label] div[style*="gap: 24px"],
    [data-screen-label] div[style*="gap:24px"] {{
      flex-wrap: wrap !important;
      max-width: 100% !important;
    }}
    [data-screen-label] a[style*="height: 420px"],
    [data-screen-label] a[style*="height:420px"] {{
      display: block !important;
      height: auto !important;
      min-height: 220px !important;
      width: 100% !important;
      max-width: 100% !important;
      border-right: none !important;
    }}
    [data-screen-label] span[style*="flex: 0 0"],
    [data-screen-label] span[style*="flex:0 0"],
    [data-screen-label] span[style*="width: 120px"],
    [data-screen-label] span[style*="width:120px"],
    [data-screen-label] span[style*="width: 90px"],
    [data-screen-label] span[style*="width:90px"] {{
      width: auto !important;
      flex: 1 1 100% !important;
      max-width: 100% !important;
    }}
    [data-screen-label] img {{
      max-width: 100% !important;
      height: auto !important;
    }}
    div[style*="min-width:1100px"],
    div[style*="min-width: 1100px"] {{
      min-width: 0 !important;
      width: 100% !important;
      max-width: 100% !important;
    }}
    div[style*="justify-content:space-between"]:not([style*="position:absolute"]):not([style*="position:sticky"]):not([style*="position: sticky"]) {{
      flex-direction: column !important;
      align-items: flex-start !important;
      gap: 12px !important;
    }}
    [data-screen-label] div[style*="position: absolute"][style*="justify-content: space-between"],
    [data-screen-label] div[style*="position:absolute"][style*="justify-content:space-between"],
    [data-screen-label] div[style*="position: absolute"][style*="display: flex"],
    [data-screen-label] div[style*="position:absolute"][style*="display:flex"] {{
      flex-direction: column !important;
      align-items: flex-start !important;
      flex-wrap: nowrap !important;
      left: 16px !important;
      right: 16px !important;
      bottom: 20px !important;
      gap: 16px !important;
      width: auto !important;
      max-width: none !important;
      box-sizing: border-box !important;
    }}
    [data-screen-label] div[style*="position: absolute"][style*="justify-content: space-between"] h1,
    [data-screen-label] div[style*="position:absolute"][style*="justify-content:space-between"] h1 {{
      max-width: 100% !important;
      overflow-wrap: anywhere !important;
    }}
    h1[style*="118px"], [style*="font: 400 118px"], [style*="font:400 118px"] {{
      font: clamp(32px, 11.5vw, 118px) / 1.05 "Bebas Neue", sans-serif !important;
      letter-spacing: 0.02em !important;
      max-width: 100% !important;
    }}
    [data-screen-label] [style*="padding: 36px"],
    [data-screen-label] [style*="padding:36px"],
    [data-screen-label] [style*="padding: 44px"],
    [data-screen-label] [style*="padding:44px"],
    [data-screen-label] [style*="padding: 56px"],
    [data-screen-label] [style*="padding:56px"] {{
      padding-left: 16px !important;
      padding-right: 16px !important;
      width: 100% !important;
      max-width: 100% !important;
      box-sizing: border-box !important;
    }}
    div[style*="height:640px"], div[style*="height:620px"] {{
      height: min(68vw, 420px) !important;
      min-height: 240px !important;
    }}
    img {{
      max-width: 100% !important;
      height: auto !important;
      object-fit: cover;
    }}
    img[style*="aspect-ratio"] {{
      height: auto !important;
      aspect-ratio: unset !important;
      object-fit: contain !important;
    }}
    img[style*="width:460px"], img[style*="width:520px"] {{
      width: min(100%, var(--tht-img-max, 460px)) !important;
    }}
    [style*="font:600"], [style*="font:700"], [style*="font:400 40px"],
    [style*="font:400 36px"], [style*="font:400 32px"], [style*="font:400 30px"],
    [style*="font:400 26px"] {{
      overflow-wrap: anywhere !important;
      word-wrap: break-word !important;
      max-width: 100% !important;
    }}
    iframe, video {{ max-width: 100% !important; }}
  }}
"""


def mobile_responsive_style_tag() -> str:
    return f'<style id="tht-responsive">{mobile_responsive_css().strip()}</style>'


def inject_mobile_responsive_css(template: str) -> str:
    tag = mobile_responsive_style_tag()
    if 'id="tht-responsive"' in template:
        return re.sub(
            r'<style id="tht-responsive">.*?</style>',
            tag,
            template,
            count=1,
            flags=re.DOTALL,
        )
    needle = '<helmet data-dc-atomics="">'
    if needle in template:
        return template.replace(needle, needle + "\n" + tag, 1)
    if "<head>" in template:
        return template.replace("<head>", "<head>\n" + tag, 1)
    return tag + template


def fix_homepage_duration(template: str) -> str:
    template = template.replace("duo · 25 min", "duo · 50 min")
    template = re.sub(r"\b25 min · Nana", "50 min · Nana", template)
    template = template.replace("solo · 50 min · Ouili Nana", "solo · 55 min · Ouili Nana")
    return template


def fix_logo_home_link(template: str) -> str:
    return template.replace('href="index.html"', 'href="/"').replace('href="/index"', 'href="/"')


def fix_festival_name(template: str) -> str:
    # Do not use str.replace("Fund", "Funds"): "Fund" is a prefix of "Funds" and grows on re-patch.
    template = re.sub(r"Theater Without Fund(?!s)", "Theater Without Funds", template)
    return re.sub(r"Theater Without Funds+", "Theater Without Funds", template)


def unwrap_fr_only_gate(template: str) -> str:
    """Remove a lone isFr wrapper so content stays visible when lang is EN."""
    if '<sc-if value="{{ isEn }}"' in template:
        return template
    template = re.sub(
        r'<sc-if value="\{\{ isFr \}\}"[^>]*>\s*',
        "",
        template,
        count=1,
    )
    return template.replace("</sc-if>", "", 1)


# Ouili live homepage agenda (FR/EN); do not invent alternate copy.
HOMEPAGE_AGENDA_ROWS_OUILI = (
    '<div style="display:flex;gap:20px;padding:14px 0;border-top:1px solid rgba(233,236,242,.12)">'
    '<span style="color:#5ec9ff;width:120px">15–19.02.27</span>'
    '<span style="flex:0 0 130px;font-weight:500">WORKSHOP</span>'
    '<span style="flex:1;color:rgba(233,236,242,.6)">Le Chaplin — Mantes-la-Jolie</span></div>'
    '<div style="display:flex;gap:20px;padding:14px 0;border-top:1px solid rgba(233,236,242,.12);'
    'border-bottom:1px solid rgba(233,236,242,.12)">'
    '<span style="color:#5ec9ff;width:120px">12.03.27</span>'
    '<span style="flex:0 0 130px;font-weight:500">FLEUR</span>'
    '<span style="flex:1;color:rgba(233,236,242,.6)">Festival « Sur quel pied danser » — Le Chaplin, Mantes-la-Jolie</span></div>'
)
_AGENDA_LIST_OPEN = (
    "<div style=\"display:flex;flex-direction:column;font:400 13px 'IBM Plex Mono',monospace\">"
)
_AGENDA_ROWS_INNER = re.compile(
    r"(<div style=\"display:flex;flex-direction:column;font:400 13px 'IBM Plex Mono',monospace\">)\s*"
    r"(?:<div style=\"display:flex;gap:20px;padding:14px 0[^\"]*\">.*?</div>\s*)+"
    r"(</div>)",
    flags=re.DOTALL,
)
# Ouili agenda mirrored for /no/ (same dates, nb labels).
HOMEPAGE_AGENDA_ROWS_NO = (
    '<div style="display:flex;gap:20px;padding:14px 0;border-top:1px solid rgba(233,236,242,.12)">'
    '<span style="color:#5ec9ff;width:120px">15–19.02.27</span>'
    '<span style="flex:0 0 130px;font-weight:500">WORKSHOP</span>'
    '<span style="flex:1;color:rgba(233,236,242,.6)">Le Chaplin, Mantes-la-Jolie</span></div>'
    '<div style="display:flex;gap:20px;padding:14px 0;border-top:1px solid rgba(233,236,242,.12);'
    'border-bottom:1px solid rgba(233,236,242,.12)">'
    '<span style="color:#5ec9ff;width:120px">12.03.27</span>'
    '<span style="flex:0 0 130px;font-weight:500">FLEUR</span>'
    '<span style="flex:1;color:rgba(233,236,242,.6)">Festival « Sur quel pied danser », Le Chaplin, Mantes-la-Jolie</span></div>'
)
_OUILI_CHERCHE_VIDEOS_WRAPPER = re.compile(
    r'<div style="padding:56px 44px;border-bottom:1px solid #b8924a;display:flex;flex-direction:column;gap:22px">\s*'
    r'<div style="font:600 40px \'Josefin Sans\'[^>]*>(?:Vid[ée]os|Videos|Videoer)</div>\s*'
    r'<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px">\s*'
    r'(?:<div style="display:flex;flex-direction:column;gap:10px">.*?</div>\s*){1,2}'
    r"</div>\s*</div>",
    flags=re.DOTALL | re.IGNORECASE,
)
_ORPHAN_CHERCHE_VIDEO_TILE = re.compile(
    r'<div style="display:flex;flex-direction:column;gap:10px">'
    r'<div style="font:400 11px \'Josefin Sans\'[^>]*>'
    r"(?:Bruxelles|San Francisco|Brussels)[^<]*</div>"
    r'<div style="border:1px solid #c9ccd3[^>]*>.*?</div></div>\s*',
    flags=re.DOTALL | re.IGNORECASE,
)
_CHERCHE_ORPHAN_EMPTY_VIDEO_SECTION = re.compile(
    r'<div style="padding:56px 44px;border-bottom:1px solid #b8924a;display:flex;flex-direction:column;gap:22px">\s*'
    r'<div style="border:1px solid #c9ccd3[^>]*>\s*'
    r'<div style="aspect-ratio:16/9;background:#000[^"]*"></div>\s*</div>\s*</div>\s*'
    r"(?:</div>\s*){0,4}",
    flags=re.DOTALL,
)


def fix_homepage_agenda(template: str, lang: str = "fr") -> str:
    """Preserve Ouili FR/EN agenda; restore if audit collapsed rows; mirror NO from same dates."""
    if "12.09.26" in template or "dates d'exemple" in template or "sample dates" in template:
        template = re.sub(
            r"<div style=\"display:flex;flex-direction:column;font:400 13px 'IBM Plex Mono',monospace\">"
            r"\s*<div style=\"display:flex;gap:20px;padding:14px 0;border-top:1px solid rgba\(233,236,242,.12\)\">"
            r"<span style=\"color:#5ec9ff;width:90px\">12\.09\.26</span>.*?"
            r"(?:\* dates d'exemple — à remplacer par votre calendrier|\* sample dates — replace with your calendar)</div>",
            _AGENDA_LIST_OPEN + HOMEPAGE_AGENDA_ROWS_OUILI + "</div>",
            template,
            count=1,
            flags=re.DOTALL,
        )
    if lang in ("fr", "en") and _AGENDA_ROWS_INNER.search(template):
        inner = _AGENDA_ROWS_INNER.search(template).group(0)
        if "15–19.02.27" not in inner and "15-19.02.27" not in inner:
            template = _AGENDA_ROWS_INNER.sub(
                rf"\1\n        {HOMEPAGE_AGENDA_ROWS_OUILI}\n      \2",
                template,
                count=1,
            )
    if lang == "no" and _AGENDA_ROWS_INNER.search(template):
        inner = _AGENDA_ROWS_INNER.search(template).group(0)
        if "15–19.02.27" not in inner and "15-19.02.27" not in inner:
            template = _AGENDA_ROWS_INNER.sub(
                rf"\1\n        {HOMEPAGE_AGENDA_ROWS_NO}\n      \2",
                template,
                count=1,
            )
        elif "12 mars 2027" in inner and "12.03.27" not in inner:
            template = _AGENDA_ROWS_INNER.sub(
                rf"\1\n        {HOMEPAGE_AGENDA_ROWS_NO}\n      \2",
                template,
                count=1,
            )
    return template


def apply_cherche_en_copy(template: str, lang: str) -> str:
    if lang not in ("en", "no"):
        return template
    template = apply_pairs(template, CHERCHE_FR_EN)
    template = apply_pairs(template, CHERCHE_OUILI_EN_UPDATES)
    prefix = lang_path_prefix(lang)
    template = template.replace('href="/contact"', f'href="{prefix}/contact"')
    if lang == "no":
        template = apply_pairs(template, CHERCHE_EN_NO)
    return template


def apply_site_no_copy(template: str, page: str) -> str:
    template = apply_pairs(template, SITE_EN_NO)
    if page == "windows.html":
        template = apply_pairs(template, WINDOWS_EN_NO)
    template = template.replace("meta navn=", "meta name=")
    return template


def fix_contact_field_labels(template: str) -> str:
    if 'name="name"' in template and 'aria-label="name"' not in template:
        template = template.replace(
            '<input name="name" autocomplete="name"',
            '<input name="name" aria-label="name" autocomplete="name"',
            1,
        )
    if 'name="email"' in template and 'aria-label="email"' not in template:
        template = template.replace(
            '<input name="email" type="email"',
            '<input name="email" aria-label="email" type="email"',
            1,
        )
    if 'name="organisation"' in template and 'aria-label="organisation"' not in template:
        template = template.replace(
            '<input name="organisation" autocomplete="organization"',
            '<input name="organisation" aria-label="organisation" autocomplete="organization"',
            1,
        )
    if 'name="message"' in template and 'aria-label="message"' not in template:
        template = template.replace(
            '<textarea name="message"',
            '<textarea name="message" aria-label="message"',
            1,
        )
    return template
def fix_bundle_nav_links(template: str, lang: str) -> str:
    prefix = lang_path_prefix(lang)
    for name in PAGES:
        base = name.replace(".html", "")
        if lang == "fr":
            path = "/" if name == "index.html" else f"/{base}"
        else:
            path = f"{prefix}/" if name == "index.html" else f"{prefix}/{base}"
        template = template.replace(f'href="{name}"', f'href="{path}"')
    return template


def fix_hardcoded_locale_nav_links(template: str, lang: str) -> str:
    """Rewrite stray /en/... header links on FR/NO bundles (Cherche en corps ship state)."""
    if lang == "en":
        return template

    def to_locale(en_path: str) -> str:
        rest = en_path[len("/en") :]
        if lang == "fr":
            if not rest or rest == "/":
                return "/"
            return rest if rest.startswith("/") else f"/{rest}"
        prefix = lang_path_prefix(lang)
        if not rest or rest == "/":
            return f"{prefix}/"
        rest = rest if rest.startswith("/") else f"/{rest}"
        return f"{prefix}{rest}"

    def repl(m: re.Match[str]) -> str:
        return f'href="{to_locale(m.group(1))}"'

    return re.sub(r'href="(/en(?:/[^"]*)?)"', repl, template)


def normalize_site_ux_asset_urls(text: str) -> str:
    """Point any site-ux.css / tht-mobile-nav.js cache-buster at the current href."""
    text = re.sub(
        r"/assets/css/site-ux\.css\?v=\d+",
        SITE_UX_CSS_HREF,
        text,
    )
    text = re.sub(
        r"/assets/js/tht-mobile-nav\.js\?v=\d+",
        SITE_UX_JS_SRC,
        text,
    )
    return text


def sync_shell_ux_asset_urls(html: str) -> str:
    """Bump cache-busters in bundler shell HTML (outside the embedded template)."""
    return normalize_site_ux_asset_urls(html)


def inject_site_ux_assets(template: str) -> str:
    css_link = f'<link rel="stylesheet" href="{SITE_UX_CSS_HREF}">'
    js_tag = f'<script src="{SITE_UX_JS_SRC}" defer></script>'
    template = normalize_site_ux_asset_urls(template)
    dup_css = re.compile(
        rf'<link rel="stylesheet" href="{re.escape(SITE_UX_CSS_HREF)}">\s*',
        re.MULTILINE,
    )
    if template.count(SITE_UX_CSS_HREF) > 1:
        seen = 0

        def keep_one_css(m: re.Match[str]) -> str:
            nonlocal seen
            seen += 1
            return m.group(0) if seen == 1 else ""

        template = dup_css.sub(keep_one_css, template)
    if SITE_UX_CSS_HREF not in template:
        if "bandeau.css" in template:
            template = template.replace(
                'href="/assets/css/bandeau.css?v=1">',
                'href="/assets/css/bandeau.css?v=1">\n' + css_link,
                1,
            )
        elif "</head>" in template:
            template = template.replace("</head>", css_link + "\n</head>", 1)
    if SITE_UX_JS_SRC not in template and "</body>" in template:
        template = template.replace("</body>", js_tag + "\n</body>", 1)
    return template


NEWSLETTER_JS_TAG = '<script src="/assets/js/newsletter.js" defer></script>'


def inject_newsletter_script_once(template: str) -> str:
    template = re.sub(
        r"\s*<script src=\"/assets/js/newsletter\.js\" defer></script>",
        "",
        template,
    )
    if NEWSLETTER_JS_TAG not in template and "</body>" in template:
        template = template.replace("</body>", NEWSLETTER_JS_TAG + "\n</body>", 1)
    return template


def inject_document_seo(html: str, page: str, lang: str) -> str:
    meta = PAGE_META[page][lang]
    path = page_path(page, lang)
    canonical = SITE_URL + path
    alts = hreflang_alternates(page)
    if page == "fleur.html":
        og = FLEUR_OG
    elif page == "windows.html":
        og = WINDOWS_OG
    elif page == "cherche-en-corps.html":
        og = CHERCHE_OG
    else:
        og = f"{SITE_URL}/assets/images/og-default.webp"
    block = f"""
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{meta["title"]}</title>
  <meta name="description" content="{meta["description"]}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="fr" href="{alts["fr"]}">
  <link rel="alternate" hreflang="en" href="{alts["en"]}">
  <link rel="alternate" hreflang="nb" href="{alts["nb"]}">
  <link rel="alternate" hreflang="x-default" href="{alts["fr"]}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{og_site_name(lang)}">
  <meta property="og:title" content="{meta["title"]}">
  <meta property="og:description" content="{meta["description"]}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og}">
  <meta property="og:locale" content="{og_locale_tag(lang)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{meta["title"]}">
  <meta name="twitter:description" content="{meta["description"]}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{ld_json_script_tag(page, lang)}
"""
    html = re.sub(r"<title>Bundled Page</title>", block.strip(), html, count=1)
    html = re.sub(r"<html>", f'<html lang="{html_lang_attr(lang)}">', html, count=1)
    return html


def shrink_externalized_manifest(html: str, uuid_map: dict[str, str] | None = None) -> str:
    m = re.search(r'(<script type="__bundler/manifest">)(.*?)(</script>)', html, re.DOTALL)
    if not m:
        return html
    manifest = json.loads(m.group(2))
    for uid, entry in manifest.items():
        if not isinstance(entry, dict) or not entry.get("mime", "").startswith("image/"):
            continue
        if uuid_map is not None and uid not in uuid_map and not entry.get("data"):
            continue
        if entry.get("data"):
            entry["data"] = ""
            entry["compressed"] = False
    payload = json.dumps(manifest, ensure_ascii=False, separators=(",", ":"))
    return html[: m.start(2)] + payload + html[m.end(2) :]


# Contact form: the bundled design component only toggled a "sent" flag and never
# sent anything. Wire the fields to POST /api/contact without touching the layout.
CONTACT_COMPONENT_SCRIPT = r"""
class Component extends DCLogic {
  state = {
    lang: (() => {
      try {
        const stored = localStorage.getItem('tht-lang');
        if (stored === 'en' || stored === 'fr' || stored === 'no') return stored;
      } catch (e) {}
      if (typeof location !== 'undefined') {
        const p = location.pathname;
        if (p.startsWith('/en')) return 'en';
        if (p.startsWith('/no')) return 'no';
      }
      return this.props.defaultLang ?? 'fr';
    })(),
    topic: 'booking', sent: false, sending: false, error: ''
  };
  localePath(l) {
    const raw = (typeof location !== 'undefined' ? location.pathname : '/') || '/';
    const path = raw.replace(/\/$/, '') || '/';
    let slug = '';
    if (path === '/' || path === '/en' || path === '/no') slug = '';
    else if (path.startsWith('/en/')) slug = path.slice(4);
    else if (path.startsWith('/no/')) slug = path.slice(4);
    else slug = path.startsWith('/') ? path.slice(1) : path;
    if (l === 'fr') return slug ? '/' + slug : '/';
    if (l === 'en') return slug ? '/en/' + slug : '/en/';
    return slug ? '/no/' + slug : '/no/';
  }
  submit() {
    if (this.state.sending) return;
    const form = document.querySelector('[data-tht-contact]');
    const val = (n) => { const el = form && form.querySelector('[name="' + n + '"]'); return el ? String(el.value || '').trim() : ''; };
    const lang = ['fr','en','no'].includes(this.state.lang) ? this.state.lang : 'fr';
    const data = {
      name: val('name'), email: val('email'), organisation: val('organisation'), message: val('message'),
      company_website: val('company_website'), topic: this.state.topic, lang: lang
    };
    if (data.name.length < 2 || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(data.email) || !data.message) {
      this.setState({ error: 'invalid' });
      return;
    }
    this.setState({ sending: true, error: '' });
    fetch('/api/contact', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(data)
    })
      .then((r) => r.json().catch(() => ({})).then((j) => ({ ok: r.ok && !!(j && j.ok), code: j && j.code })))
      .then((res) => {
        if (res.ok) this.setState({ sending: false, sent: true, error: '', topic: 'booking' });
        else this.setState({ sending: false, error: res.code === 'rate_limit' ? 'rate' : 'server' });
      })
      .catch(() => this.setState({ sending: false, error: 'server' }));
  }
  renderVals() {
    const go = (l) => {
      try { localStorage.setItem('tht-lang', l); } catch (e) {}
      const next = this.localePath(l);
      const cur = (typeof location !== 'undefined' ? location.pathname : '/');
      if (next !== cur && typeof location !== 'undefined') location.assign(next);
      else this.setState({ lang: l });
    };
    const base = 'border:1px solid rgba(233,236,242,.25);padding:9px 16px;cursor:pointer;user-select:none';
    const on = 'border:1px solid #5ec9ff;color:#5ec9ff;padding:9px 16px;cursor:pointer;user-select:none';
    const chip = (t) => this.state.topic === t ? on : base;
    const mail = 'compagnie.tht@gmail.com';
    const errors = {
      fr: {
        invalid: 'Merci d\u2019indiquer votre nom, un email valide et un message.',
        rate: 'Trop de messages envoy\u00e9s. R\u00e9essayez plus tard ou \u00e9crivez-nous \u00e0 ' + mail + '.',
        server: 'L\u2019envoi a \u00e9chou\u00e9. R\u00e9essayez ou \u00e9crivez-nous \u00e0 ' + mail + '.'
      },
      en: {
        invalid: 'Please enter your name, a valid email and a message.',
        rate: 'Too many messages sent. Please try again later or email us at ' + mail + '.',
        server: 'Sending failed. Please try again or email us at ' + mail + '.'
      },
      no: {
        invalid: 'Oppgi navn, gyldig e-post og en melding.',
        rate: 'For mange meldinger sendt. Pr\u00f8v senere eller send e-post til ' + mail + '.',
        server: 'Sendingen mislyktes. Pr\u00f8v igjen eller send e-post til ' + mail + '.'
      }
    };
    const err = this.state.error;
    const lang = this.state.lang;
    return {
      isFr: lang === 'fr', isEn: lang === 'en' || lang === 'no', isNo: lang === 'no',
      setFr: () => go('fr'), setEn: () => go('en'), setNo: () => go('no'),
      notSent: !this.state.sent, sent: this.state.sent,
      send: () => this.submit(), reset: () => this.setState({ sent: false, error: '' }),
      sendLabelFr: this.state.sending ? 'envoi\u2026' : 'envoyer \u2192',
      sendLabelEn: this.state.sending ? 'sending\u2026' : 'send \u2192',
      sendLabelNo: this.state.sending ? 'sender \u2026' : 'send \u2192',
      hasError: !!err, errorFr: err ? errors.fr[err] : '', errorEn: err ? errors.en[err] : '',
      errorNo: err ? errors.no[err] : '',
      chipBooking: chip('booking'), chipAtelier: chip('atelier'), chipEvent: chip('event'), chipAutre: chip('autre'),
      pickBooking: () => this.setState({ topic: 'booking' }), pickAtelier: () => this.setState({ topic: 'atelier' }),
      pickEvent: () => this.setState({ topic: 'event' }), pickAutre: () => this.setState({ topic: 'autre' })
    };
  }
}
"""

_CONTACT_INPUT_STYLE = "background:transparent;border:1px solid rgba(233,236,242,.25);color:#e9ecf2;padding:14px 16px;font:400 12px 'IBM Plex Mono',monospace;outline:none"
_CONTACT_SEND_STYLE = "align-self:flex-start;background:#5ec9ff;color:#08090c;padding:14px 28px;font:500 13px 'IBM Plex Mono',monospace;cursor:pointer"
_CONTACT_HONEYPOT = (
    '<input name="company_website" tabindex="-1" autocomplete="off" aria-hidden="true" '
    'style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
)


def fix_contact_form(template: str) -> str:
    """Make the bundled contact form actually send (idempotent)."""
    if "data-tht-contact" in template:
        if "setNo:" in template and "sent: false" in template and "[REDACTED]" not in template:
            return template
        start = template.index("class Component extends DCLogic {")
        end = template.index("</script>", start)
        return template[:start] + CONTACT_COMPONENT_SCRIPT.strip() + "\n" + template[end:]
    replacements = [
        # Wrapper the component uses to find the visible form's fields.
        (
            '<sc-if value="{{ notSent }}" hint-placeholder-val="{{ true }}">\n      <div style="display:flex;flex-direction:column;gap:18px">',
            '<sc-if value="{{ notSent }}" hint-placeholder-val="{{ true }}">\n      <div data-tht-contact="" style="display:flex;flex-direction:column;gap:18px;position:relative">'
            + _CONTACT_HONEYPOT,
        ),
        (f'<input placeholder="nom / prénom" style="{_CONTACT_INPUT_STYLE}">',
         f'<input name="name" autocomplete="name" maxlength="200" placeholder="nom / prénom" style="{_CONTACT_INPUT_STYLE}">'),
        (f'<input placeholder="name" style="{_CONTACT_INPUT_STYLE}">',
         f'<input name="name" autocomplete="name" maxlength="200" placeholder="name" style="{_CONTACT_INPUT_STYLE}">'),
        (f'<input placeholder="email" style="{_CONTACT_INPUT_STYLE}">',
         f'<input name="email" type="email" autocomplete="email" maxlength="320" placeholder="email" style="{_CONTACT_INPUT_STYLE}">'),
        (f'<input placeholder="structure / théâtre / collectivité (optionnel)" style="{_CONTACT_INPUT_STYLE}">',
         f'<input name="organisation" autocomplete="organization" maxlength="300" placeholder="structure / théâtre / collectivité (optionnel)" style="{_CONTACT_INPUT_STYLE}">'),
        (f'<input placeholder="venue / organization (optional)" style="{_CONTACT_INPUT_STYLE}">',
         f'<input name="organisation" autocomplete="organization" maxlength="300" placeholder="venue / organization (optional)" style="{_CONTACT_INPUT_STYLE}">'),
        ('<textarea placeholder=', '<textarea name="message" maxlength="5000" placeholder='),
        (
            f'<div sc-camel-on-click="{{{{ send }}}}" style-hover="background:#8ad8ff" style="{_CONTACT_SEND_STYLE}">envoyer →</div>',
            f'<div role="button" tabindex="0" sc-camel-on-click="{{{{ send }}}}" style-hover="background:#8ad8ff" style="{_CONTACT_SEND_STYLE}">{{{{ sendLabelFr }}}}</div>\n'
            "        <sc-if value=\"{{ hasError }}\" hint-placeholder-val=\"{{ false }}\"><p role=\"alert\" style=\"margin:0;font:400 12px/1.7 'IBM Plex Mono',monospace;color:#ff8a80\">{{ errorFr }}</p></sc-if>",
        ),
        (
            f'<div sc-camel-on-click="{{{{ send }}}}" style-hover="background:#8ad8ff" style="{_CONTACT_SEND_STYLE}">send →</div>',
            f'<div role="button" tabindex="0" sc-camel-on-click="{{{{ send }}}}" style-hover="background:#8ad8ff" style="{_CONTACT_SEND_STYLE}">{{{{ sendLabelEn }}}}</div>\n'
            "        <sc-if value=\"{{ hasError }}\" hint-placeholder-val=\"{{ false }}\"><p role=\"alert\" style=\"margin:0;font:400 12px/1.7 'IBM Plex Mono',monospace;color:#ff8a80\">{{ errorEn }}</p></sc-if>",
        ),
    ]
    for old, new in replacements:
        count = template.count(old)
        if count == 0:
            raise RuntimeError(f"contact form markup not found: {old[:80]!r}")
        template = template.replace(old, new)

    start = template.index("class Component extends DCLogic {")
    end = template.index("</script>", start)
    return template[:start] + CONTACT_COMPONENT_SCRIPT.strip() + "\n" + template[end:]


def patch_template(template: str, page: str, lang: str) -> str:
    template = fix_contact_email(template)
    template = set_default_locale(template, lang)
    template = fix_bundle_nav_links(template, lang)
    template = fix_hardcoded_locale_nav_links(template, lang)
    # Keep @font-face src as manifest UUIDs — the bundler split/join would break /assets/fonts/<uuid>.woff2 paths.
    template = replace_uuids(template, uuid_map_global, include_fonts=False)
    template = fix_wp_urls(template)
    template = fix_pronouns(template)
    if page == "cherche-en-corps.html":
        template = fix_cherche_title_logo(template)
        template = fix_cherche_videos(template, lang)
        template = template.replace("LgsgqCNG7_U", "")
        template = fix_dossier_links(template, page)
        template = apply_cherche_en_copy(template, lang)
    if page == "contact.html":
        template = fix_dossier_links(template, page)
        template = fix_contact_form(template)
        template = fix_contact_field_labels(template)
    if page == "fleur.html":
        template = apply_fleur_gallery(template)
    if page == "windows.html":
        template = fix_wp_urls(template)
        template = apply_windows_gallery(template)
        template = apply_windows_creation_year(template)
    template = fix_homepage_duration(template)
    template = fix_logo_home_link(template)
    template = fix_festival_name(template)
    template = fix_nav_lang_contrast(template)
    template = enhance_piece_nav_links(template, page, lang)
    if page == "index.html":
        template = fix_wp_urls(template)
        template = fix_homepage_agenda(template, lang)
        template = fix_newsletter(template, "fr")
        template = fix_newsletter(template, "en")
        template = fix_newsletter(template, "no")
        template = inject_newsletter_script_once(template)
        template = template.replace(
            "https://www.youtube.com/watch?v=K9OICzieSfc",
            "https://www.youtube.com/watch?v=TjewwAOC488",
        )
        template = template.replace(
            "▶ Cherche en Corps à San Francisco",
            "▶ Cherche en Corps, teaser",
        )
        template = template.replace(
            "▶ Cherche en Corps in San Francisco",
            "▶ Cherche en Corps — teaser",
        )
        template = enhance_homepage_repertoire_cards(template, lang)
    template = upgrade_root_locale_component(template)
    template = fix_trilingual_nav(template, lang)
    if lang == "no":
        template = apply_site_no_copy(template, page)
    if lang == "fr":
        template = apply_fr_native_copy(template, protect=(HOMEPAGE_AGENDA_ROWS_OUILI,))
    template = inject_site_ux_assets(template)
    return inject_mobile_responsive_css(template)


uuid_map_global: dict[str, str] = {}


def patch_bundle(html: str, page: str, lang: str) -> str:
    html = fix_contact_email(html)
    _manifest, template = parse_bundle(html)
    template = patch_template(template, page, lang)
    html = set_bundle_template(html, template)
    # Never replace_uuids/fix_wp_urls on the full document — that corrupts manifest JSON keys.
    html = inject_document_seo(html, page, lang)
    return html


def write_sitemap() -> None:
    urls = []
    for page in PAGES:
        for lang in ("fr", "en", "no"):
            urls.append(f"  <url><loc>{SITE_URL}{page_path(page, lang)}</loc></url>")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (OUT / "sitemap.xml").write_text(content, encoding="utf-8")


def write_robots() -> None:
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )


def write_llms_txt() -> None:
    fr = f"""# Compagnie THT (Trois Heures Trente)

> Compagnie de danse hip-hop et contemporaine, basée à Carrières-sous-Poissy (France) et Oslo (Norvège).

Contact: {CONTACT_EMAIL}
Site: {SITE_URL}

## Créations

- [FLEUR]({SITE_URL}/fleur): solo hip-hop de Ouili Nana, 55 minutes.
- [Cherche en Corps]({SITE_URL}/cherche-en-corps): duo de Ouili Nana et Raphaël Saint-Laurent, 50 minutes. Teaser: {CHERCHE_TEASER_URL}
- [WINDOWS]({SITE_URL}/windows): création 2025, chorégraphie Ouili Nana, trio hip-hop.

## Pages

- [Accueil]({SITE_URL}/)
- [Ateliers]({SITE_URL}/ateliers)
- [Contact]({SITE_URL}/contact)

## English

- [Home]({SITE_URL}/en/)
- [Workshops]({SITE_URL}/en/ateliers)
- [Contact]({SITE_URL}/en/contact)
- [FLEUR]({SITE_URL}/en/fleur)
- [Cherche en Corps]({SITE_URL}/en/cherche-en-corps)
- [WINDOWS]({SITE_URL}/en/windows)
"""
    en = f"""# THT Company (Trois Heures Trente)

> Hip-hop and contemporary dance company based in Carrières-sous-Poissy, France and Oslo, Norway.

Contact: {CONTACT_EMAIL}
Website: {SITE_URL}

## Works

- [FLEUR]({SITE_URL}/en/fleur): hip-hop solo by Ouili Nana, 55 minutes.
- [Cherche en Corps]({SITE_URL}/en/cherche-en-corps): duo by Ouili Nana and Raphaël Saint-Laurent, 50 minutes. Teaser: {CHERCHE_TEASER_URL}
- [WINDOWS]({SITE_URL}/en/windows): 2025 creation choreographed by Ouili Nana, hip-hop trio.

## Pages

- [Home]({SITE_URL}/en/)
- [Workshops]({SITE_URL}/en/ateliers)
- [Contact]({SITE_URL}/en/contact)

## Français

- [Accueil]({SITE_URL}/)
"""
    no = f"""# THT company (Trois Heures Trente)

> Hip-hop- og samtidsdanskompani basert i Carrières-sous-Poissy, Frankrike og Oslo, Norge.

Contact: {CONTACT_EMAIL}
Nettsted: {SITE_URL}

## Verk

- [FLEUR]({SITE_URL}/no/fleur): hip-hop-solo av Ouili Nana, 55 minutter.
- [Cherche en Corps]({SITE_URL}/no/cherche-en-corps): duo av Ouili Nana og Raphaël Saint-Laurent, 50 minutter. Teaser: {CHERCHE_TEASER_URL}
- [WINDOWS]({SITE_URL}/no/windows): verk fra 2025 koreografert av Ouili Nana, hip-hop-trio.

## Sider

- [Hjem]({SITE_URL}/no/)
- [Verksteder]({SITE_URL}/no/ateliers)
- [Kontakt]({SITE_URL}/no/contact)

## English

- [Home]({SITE_URL}/en/)

## Français

- [Accueil]({SITE_URL}/)
"""
    (OUT / "llms.txt").write_text(fr, encoding="utf-8")
    en_dir = OUT / "en"
    no_dir = OUT / "no"
    en_dir.mkdir(exist_ok=True)
    no_dir.mkdir(exist_ok=True)
    (en_dir / "llms.txt").write_text(en, encoding="utf-8")
    (no_dir / "llms.txt").write_text(no, encoding="utf-8")


def main() -> int:
    global uuid_map_global
    LEGACY.mkdir(parents=True, exist_ok=True)
    missing = [p for p in PAGES if not (LEGACY / p).exists()]
    if missing:
        print(
            "Missing legacy bundles (restore from main): " + ", ".join(missing),
            file=sys.stderr,
        )
        return 1

    ensure_cherche_logo_asset()
    uuid_map_global = collect_assets()

    og = ASSETS / "images" / "og-default.webp"
    if not og.exists():
        hero_candidates = list((ASSETS / "images" / "windows").glob("hero.webp"))
        if hero_candidates:
            shutil.copy2(hero_candidates[0], og)

    en_dir = OUT / "en"
    en_dir.mkdir(exist_ok=True)
    for page in PAGES:
        raw = (LEGACY / page).read_text(encoding="utf-8")
        (OUT / page).write_text(patch_bundle(raw, page, "fr"), encoding="utf-8")
        en_name = "index.html" if page == "index.html" else page
        (en_dir / en_name).write_text(patch_bundle(raw, page, "en"), encoding="utf-8")

    write_sitemap()
    write_robots()
    write_llms_txt()

    raw_dir = ASSETS / "_raw"
    if raw_dir.exists():
        shutil.rmtree(raw_dir)

    print("Patched bundled pages.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
