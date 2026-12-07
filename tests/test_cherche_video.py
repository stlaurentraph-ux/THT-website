"""Cherche page: teaser only, localized contact line."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site as bs  # noqa: E402

CASES = [
    ("fr", ROOT / "cherche-en-corps.html", "Contactez-nous", "/contact", "captation entière"),
    ("en", ROOT / "en" / "cherche-en-corps.html", "Contact us", "/en/contact", "full recording"),
    ("no", ROOT / "no" / "cherche-en-corps.html", "Kontakt oss", "/no/contact", "hele opptaket"),
]


def test_cherche_teaser_only_and_contact_line():
    for _lang, path, link, href, snippet in CASES:
        _, template = bs.parse_bundle(path.read_text(encoding="utf-8"))
        embeds = re.findall(r"youtube\.com/embed/[A-Za-z0-9_-]+", template)
        assert len(embeds) == 1, f"{path}: expected 1 embed, got {embeds}"
        assert "TjewwAOC488" in embeds[0]
        assert "K9OICzieSfc" not in template
        assert link in template and href in template and snippet in template
        assert "RÉFÉRENCE · SAN FRANCISCO" not in template
        assert "REFERENCE · SAN FRANCISCO" not in template