"""Shared page pieces: the HTML head, the KlickSmartAI footer, escaping.

Business purpose: every page a prospect sees (their audit, the request form,
the thank-you page) uses the same head and footer, so contact details and the
"keep this out of Google" setting are written once and can't drift apart.
"""
from html import escape


def e(value):
    """Escape any text before it goes into the page (stops broken or hostile HTML)."""
    return escape(str(value if value is not None else ""), quote=True)


def head(title, description=""):
    """Page head. noindex keeps prospect audits and forms out of search results."""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow">'
        '<meta name="referrer" content="no-referrer">'
        f'<meta name="description" content="{e(description)}">'
        f'<title>{e(title)}</title>'
        '<link rel="stylesheet" href="assets/audit.css"></head><body>'
    )


def contact_line(brand):
    """KlickSmartAI's own contact details. Never the prospect's number."""
    parts = [f'<a href="mailto:{e(brand["email"])}">{e(brand["email"])}</a>']
    if brand.get("phone"):
        tel = "".join(ch for ch in brand["phone"] if ch.isdigit() or ch == "+")
        parts.insert(0, f'<a href="tel:{e(tel)}">{e(brand["phone"])}</a>')
    return " · ".join(parts)


def footer(brand, note):
    """Closing strip with the brand, contact and the no-guarantee note."""
    return (
        '<footer class="foot">'
        f'<div><strong>{e(brand["name"])}</strong> · {e(brand["tagline"])}<br>{contact_line(brand)}</div>'
        f'<div class="mono">{note}</div>'
        '</footer></body></html>'
    )


def simple_page(brand, title, heading, body_html):
    """Small pages (thank-you, problem, not found) share one plain layout."""
    return (
        head(f"{title} | {brand['name']}")
        + '<header class="mast"><div><div class="sub">'
        + e(brand["site_title"]) + '</div>'
        + f'<h1 class="title">{e(heading)}</h1></div></header><div class="rule"></div>'
        + f'<section class="panel">{body_html}</section>'
        + footer(brand, "Your details are used only to prepare and send your audit.")
    )
