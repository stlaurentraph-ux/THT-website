"""Shared security header values (mirrored in Caddyfile*)."""

from __future__ import annotations

# Bundled pages need inline/eval scripts; YouTube embeds; same-origin API; optional analytics.
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'self'; "
    "object-src 'none'; "
    "script-src 'self' 'unsafe-inline' 'unsafe-eval' blob: "
    "https://www.youtube.com https://www.youtube-nocookie.com "
    "https://static.cloudflareinsights.com "
    "https://www.googletagmanager.com; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob: https:; "
    "font-src 'self' data: blob:; "
    "media-src 'self' blob: https://*.googlevideo.com https://*.youtube.com; "
    "connect-src 'self' blob: data: "
    "https://www.youtube.com https://*.youtube.com https://*.googlevideo.com https://i.ytimg.com "
    "https://www.google.com https://*.google.com "
    "https://*.posthog.com https://*.i.posthog.com "
    "https://www.googletagmanager.com https://www.google-analytics.com https://*.google-analytics.com "
    "https://static.cloudflareinsights.com; "
    "worker-src 'self' blob:; "
    "frame-src https://www.youtube.com https://www.youtube-nocookie.com; "
    "upgrade-insecure-requests"
)

# Allow embedded YouTube players; keep other sensors off by default.
PERMISSIONS_POLICY = (
    "accelerometer=(self https://www.youtube.com https://www.youtube-nocookie.com), "
    "camera=(), geolocation=(), "
    "gyroscope=(self https://www.youtube.com https://www.youtube-nocookie.com), "
    "magnetometer=(), microphone=(), payment=(), usb=(), "
    "picture-in-picture=(self https://www.youtube.com https://www.youtube-nocookie.com)"
)

STANDARD_SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
    "Permissions-Policy": PERMISSIONS_POLICY,
    "Content-Security-Policy": CONTENT_SECURITY_POLICY,
}