"""Smoke tests for trilingual SEO and PAGE_META."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site as bs  # noqa: E402


def test_page_meta_has_no_for_all_pages():
    for page in bs.PAGES:
        assert "no" in bs.PAGE_META[page]
        assert "title" in bs.PAGE_META[page]["no"]


def test_hreflang_alternates_include_nb():
    alts = bs.hreflang_alternates("index.html")
    assert alts["nb"].endswith("/no/")
    assert alts["fr"].endswith("/")


def test_no_index_has_nb_hreflang_in_shell():
    html = (ROOT / "no" / "index.html").read_text(encoding="utf-8")
    assert 'hreflang="nb"' in html
    assert 'lang="nb"' in html
    assert "THT company" in html