"""Shared HTML shell / bundler loader patches (imported by build_site)."""

from __future__ import annotations

import re


def patch_bundler_preserve_seo(html: str) -> str:
    if "__thtShellTitle" in html:
        return html
    needle = "document.documentElement.replaceWith(doc.documentElement);"
    if needle not in html:
        return html
    helper = """
    function restoreThtShellSeo() {
      const tags = window.__thtShellHeadTags;
      if (!tags || !tags.length) return;
      const head = document.head;
      head.querySelectorAll('title, meta[name="description"], meta[name="viewport"], link[rel="canonical"], link[rel="alternate"], link[rel="icon"], meta[property^="og:"], meta[name^="twitter:"], script[type="application/ld+json"], style#tht-responsive').forEach((n) => n.remove());
      for (const node of tags) head.appendChild(node);
      if (window.__thtShellLang) document.documentElement.setAttribute('lang', window.__thtShellLang);
      if (window.__thtShellTitle) {
        document.title = window.__thtShellTitle;
        let t = head.querySelector('title');
        if (!t) { t = document.createElement('title'); head.appendChild(t); }
        t.textContent = window.__thtShellTitle;
      }
    }
"""
    save = """
    window.__thtShellLang = document.documentElement.getAttribute('lang') || '';
    window.__thtShellTitle = document.title || '';
    window.__thtShellHeadTags = Array.from(document.head.querySelectorAll(
      'title, meta[name="description"], meta[name="viewport"], link[rel="canonical"], link[rel="alternate"], link[rel="icon"], meta[property^="og:"], meta[name^="twitter:"], script[type="application/ld+json"], style#tht-responsive'
    )).map((n) => n.cloneNode());
"""
    html = html.replace(
        "    const doc = new DOMParser().parseFromString(template, 'text/html');",
        save + helper + "    const doc = new DOMParser().parseFromString(template, 'text/html');",
        1,
    )
    html = html.replace(needle, needle + "\n    restoreThtShellSeo();", 1)
    if "window.Babel.transformScriptTags" in html:
        html = html.replace(
            "      window.Babel.transformScriptTags();\n    }",
            "      window.Babel.transformScriptTags();\n    }\n    restoreThtShellSeo();",
            1,
        )
    # Remove legacy inline restore blocks from earlier passes.
    html = re.sub(
        r"\n    \(function restoreThtShellSeo\(\) \{.*?\}\)\(\);\n",
        "\n",
        html,
        count=1,
        flags=re.DOTALL,
    )
    return html


def sync_shell_seo(html: str, seo_block: str) -> str:
    """Replace shell <head> SEO tags (keep bundler loader styles + noscript)."""
    m_loader = re.search(
        r"(<style>\s*\* \{ margin: 0;.*?#__bundler_placeholder.*?</style>)",
        html,
        re.DOTALL,
    )
    loader = m_loader.group(1) if m_loader else ""
    m_noscript = re.search(r"(<noscript>.*?</noscript>)", html, re.DOTALL)
    noscript = m_noscript.group(1) if m_noscript else ""
    head = f"""<head>
  <meta charset="utf-8">
{seo_block.strip()}
  {loader}
  {noscript}
</head>"""
    return re.sub(r"<head>.*?</head>", head, html, count=1, flags=re.DOTALL)