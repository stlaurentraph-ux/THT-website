"""Ensure the production image copies static site roots into /srv/."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")


def test_dockerfile_copies_static_roots_into_srv():
    required = [
        "COPY *.html /srv/",
        "COPY en /srv/en/",
        "COPY no /srv/no/",
        "COPY assets /srv/assets/",
        "COPY sitemap.xml robots.txt llms.txt /srv/",
    ]
    for line in required:
        assert line in DOCKERFILE, f"Dockerfile missing: {line}"