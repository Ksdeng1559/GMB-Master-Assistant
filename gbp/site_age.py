"""Offline "old website" check for operator-supplied website evidence.

Business purpose: spot prospects whose owned website looks outdated (no
https, not built for phones, a stale copyright year, slow on mobile, or
legacy markup) so they can be offered a refresh. It complements Source A
(no useful website link) and Source B (Lovable/Base44 sites) in
docs/WEBSITE_OPPORTUNITIES.md.

This module never fetches anything. The operator saves the homepage source
and, optionally, a mobile PageSpeed score from their own tools, then this
code classifies that evidence. Unknown evidence is left unscored, never
counted as zero. A high score is a reason to look, not proof that the
owner wants a new site.
"""
import logging
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from .audit import present

log = logging.getLogger(__name__)

# Weights add up to 100 when every signal is known and present.
WEIGHTS = {
    "no_https": 25,        # browsers flag http sites as "Not secure"
    "no_viewport": 25,     # page was not built to fit a phone screen
    "stale_copyright": 20, # newest copyright year is old
    "slow_mobile": 15,     # operator-supplied mobile PageSpeed score is low
    "legacy_markup": 15,   # frames, Flash, <font> tags or an old builder
}
STALE_COPYRIGHT_YEARS = 3   # years behind the check date before it counts
SLOW_MOBILE_BELOW = 50      # PageSpeed performance score, 0 to 100
LIKELY_OUTDATED_AT = 45   # two strong signals, e.g. no https and no viewport
SOME_SIGNS_AT = 20        # any one strong signal, e.g. a stale copyright

# Generator tags that point to builders or versions long out of support.
OLD_GENERATORS = re.compile(
    r"frontpage|dreamweaver|iweb|joomla!? 1\.|wordpress [1-4]\.",
    re.IGNORECASE,
)
# Matches "© 2015", "&copy; 2012-2016", "Copyright 2019 –2021" and similar.
COPYRIGHT = re.compile(
    r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})",
    re.IGNORECASE,
)


class _HomepageScan(HTMLParser):
    """Collects the few markers this check needs from the saved homepage."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.viewport = False
        self.generator = ""
        self.legacy_tags = set()

    def handle_starttag(self, tag, attrs):
        attrs = {k: (v or "") for k, v in attrs}
        if tag == "meta":
            name = attrs.get("name", "").lower()
            if name == "viewport" and "width" in attrs.get("content", "").lower():
                self.viewport = True
            elif name == "generator":
                self.generator = attrs.get("content", "")
        elif tag in ("frameset", "frame", "font", "marquee"):
            self.legacy_tags.add(tag)
        elif tag in ("embed", "object") and ".swf" in " ".join(attrs.values()).lower():
            self.legacy_tags.add("flash")


def scan_html(html):
    """Return the raw markers found in homepage HTML (a string)."""
    scan = _HomepageScan()
    scan.feed(html)
    years = [int(y) for y in COPYRIGHT.findall(html)]
    return {
        "viewport": scan.viewport,
        "generator": scan.generator or None,
        "legacy_tags": sorted(scan.legacy_tags),
        "copyright_year": max(years) if years else None,
    }


def _looks_parked(url):
    """True when the final address is a registrar parking or for-sale page."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    return host.startswith("forsale.") or parts.path.rstrip("/").lower().endswith("/lander")


def _check_date(site):
    raw = site.get("checked_on")
    try:
        return date.fromisoformat(raw)
    except (TypeError, ValueError):
        raise ValueError("checked_on must be a YYYY-MM-DD date") from None


def _load_html(site, base_dir):
    """Read the saved homepage file named by homepage_html_file, if any."""
    name = site.get("homepage_html_file")
    if name is None:
        return None
    if not present(name):
        raise ValueError("homepage_html_file must be a non-empty string or null")
    path = (base_dir / name).resolve()
    log.debug("reading saved homepage %s", path)
    return path.read_text(encoding="utf-8", errors="replace")


def _pagespeed(site):
    value = site.get("pagespeed_mobile")
    if value is None:
        return None
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError("pagespeed_mobile must be an integer 0-100 or null")
    return value


def check_site(site, base_dir=Path(".")):
    """Classify one site. Returns signals, score, label and what is unknown."""
    if not isinstance(site, dict):
        raise ValueError("each site must be an object")
    checked = _check_date(site)
    url = site.get("website")
    result = {"name": site.get("name"), "website": url, "checked_on": checked.isoformat()}

    if not present(url):
        # No owned site: this is a Source A lead, not an old-site lead.
        result.update(label="no_site", score=None, signals=[], unknown=[],
                      next_step="Use Source A (no useful website link).")
        return result
    try:
        scheme = urlsplit(url).scheme.lower()
    except ValueError:
        raise ValueError("website is not a valid URL: " + url) from None
    if scheme not in ("http", "https"):
        raise ValueError("website must start with http:// or https://")

    if _looks_parked(url):
        # The address (after redirects) is a registrar parking or for-sale
        # page, so the business effectively has no working site.
        result.update(label="parked", score=None, signals=[], unknown=[],
                      next_step="Treat as Source A (no useful website) after a manual look.")
        return result

    fetch_error = site.get("fetch_error")
    if fetch_error is not None:
        # The operator tried to load the site and it failed (for example a
        # dead domain or a broken certificate). That is the strongest sign
        # of a neglected site, but it can also be a temporary outage.
        if not present(fetch_error):
            raise ValueError("fetch_error must be a non-empty string or null")
        result.update(label="unreachable", score=None, signals=[], unknown=list(WEIGHTS),
                      fetch_error=fetch_error,
                      next_step="Load the site by hand on another day before treating it as down.")
        return result

    html = _load_html(site, base_dir)
    markers = scan_html(html) if html is not None else None
    speed = _pagespeed(site)

    # Each check is True (sign present), False (looks fine) or None (unknown).
    checks = {"no_https": scheme == "http"}
    if markers is None:
        checks.update(no_viewport=None, stale_copyright=None, legacy_markup=None)
    else:
        year = markers["copyright_year"]
        old_gen = bool(markers["generator"] and OLD_GENERATORS.search(markers["generator"]))
        checks["no_viewport"] = not markers["viewport"]
        checks["stale_copyright"] = None if year is None else checked.year - year >= STALE_COPYRIGHT_YEARS
        checks["legacy_markup"] = old_gen or bool(markers["legacy_tags"])
    checks["slow_mobile"] = None if speed is None else speed < SLOW_MOBILE_BELOW

    score = sum(WEIGHTS[k] for k, hit in checks.items() if hit)
    unknown_weight = sum(WEIGHTS[k] for k, hit in checks.items() if hit is None)
    if score >= LIKELY_OUTDATED_AT:
        label = "likely_outdated"
    elif unknown_weight >= 50:
        # Too little evidence to call the site current; save the homepage first.
        label = "unclear"
    elif score >= SOME_SIGNS_AT:
        label = "some_signs"
    else:
        label = "looks_current"
    log.debug("%s: checks=%s score=%s", url, checks, score)

    result.update(
        label=label,
        score=score,
        signals=[{"id": k, "weight": WEIGHTS[k]} for k, hit in checks.items() if hit],
        unknown=[k for k, hit in checks.items() if hit is None],
        markers=markers,
        pagespeed_mobile=speed,
        next_step="Open the site on a phone and confirm before pitching a refresh.",
    )
    return result


def check_sites(data, base_dir=Path(".")):
    """Check a batch ({"sites": [...]}) and list the most outdated first."""
    if not isinstance(data, dict) or not isinstance(data.get("sites"), list):
        raise ValueError('input must be an object with a "sites" list')
    results = [check_site(s, base_dir) for s in data["sites"]]
    results.sort(key=lambda r: -1 if r["score"] is None else r["score"], reverse=True)
    return {
        "schema_version": "1.0",
        "score_type": "outdated_site_heuristic",
        "sites": results,
        "limitations": [
            "Signals come from saved homepage source and operator-supplied scores; nothing is fetched.",
            "A copyright year or missing viewport tag is a hint, not proof the site performs badly.",
            "Unknown signals are unscored. A high score is a reason to look, not buying intent.",
        ],
    }
