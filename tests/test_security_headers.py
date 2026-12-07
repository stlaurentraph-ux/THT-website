"""Security policy and Caddy header alignment."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from security_policy import (  # noqa: E402
    CONTENT_SECURITY_POLICY,
    PERMISSIONS_POLICY,
    STANDARD_SECURITY_HEADERS,
)


def test_caddyfile_uses_shared_csp():
    text = (ROOT / "Caddyfile").read_text(encoding="utf-8")
    assert CONTENT_SECURITY_POLICY in text
    assert PERMISSIONS_POLICY in text
    assert "header Content-Security-Policy" in text


def test_csp_allows_youtube_and_api():
    assert "frame-src https://www.youtube.com" in CONTENT_SECURITY_POLICY
    assert "connect-src 'self'" in CONTENT_SECURITY_POLICY
    assert "*.googlevideo.com" in CONTENT_SECURITY_POLICY


def test_csp_allows_analytics_hosts():
    assert "posthog.com" in CONTENT_SECURITY_POLICY
    assert "googletagmanager.com" in CONTENT_SECURITY_POLICY
    assert "cloudflareinsights.com" in CONTENT_SECURITY_POLICY


def test_standard_headers_present():
    assert STANDARD_SECURITY_HEADERS["X-Content-Type-Options"] == "nosniff"
    assert "youtube.com" in STANDARD_SECURITY_HEADERS["Permissions-Policy"]


def test_live_site_headers_if_caddy_running():
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/api/health", timeout=2) as resp:
            assert resp.headers.get("X-Content-Type-Options") == "nosniff"
            csp = resp.headers.get("Content-Security-Policy")
            if csp:
                assert "frame-src" in csp
        with urllib.request.urlopen("http://127.0.0.1:8080/cherche-en-corps", timeout=3) as resp:
            csp = resp.headers.get("Content-Security-Policy", "")
            assert "www.youtube.com" in csp
            assert "posthog.com" in csp or "google-analytics.com" in csp
    except (urllib.error.URLError, TimeoutError, ConnectionResetError):
        pass  # optional when Caddy is not up in CI