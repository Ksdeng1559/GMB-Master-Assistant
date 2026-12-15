"""Optional, read-only audit of explicitly selected website pages."""
import re
from collections import Counter
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

AGENT = "GMBMasterAudit"
LIMIT = 2_000_000
RUBRIC = {
    "accessible_html": (15, "Serve a successful HTML response with readable body text."),
    "google_crawl": (15, "Review Googlebot access in robots.txt."),
    "direct_answer": (15, "Answer the target buying question directly."),
    "decision_details": (15, "Explain the details a customer needs to decide."),
    "verified_facts": (15, "Support the answer with verifiable first-hand facts."),
    "local_example": (10, "Add a documented example from the service area."),
    "identity": (10, "Identify the business responsible for this service."),
    "service_area": (5, "State where the service is available."),
}
GATES = ("indexed", "snippet_allowed", "ai_included")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.body = False
        self.readable = False
        self.directives = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "body":
            self.body = True
        if tag in ("script", "style", "template"):
            self.hidden += 1
        if tag == "meta" and (fields.get("name") or "").lower() in ("robots", "googlebot"):
            self.directives.append(fields.get("content") or "")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template"):
            self.hidden = max(0, self.hidden - 1)
        if tag == "body":
            self.body = False

    def handle_data(self, data):
        if self.body and not self.hidden and data.strip():
            self.readable = True


def validate_url(value):
    if not isinstance(value, str):
        raise ValueError("A page URL must be a string")
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None or parts.fragment:
        raise ValueError("Use a full HTTP(S) URL without credentials or fragment")
    return parts


def fetch(url):
    request = Request(url, headers={"User-Agent": AGENT})
    with build_opener(NoRedirect()).open(request, timeout=8) as response:
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("Response exceeds size limit")
        return response.headers, data.decode(response.headers.get_content_charset() or "utf-8", errors="replace")


def observation(passed, evidence):
    return {"pass": passed, "evidence": evidence}


def collect(url, rules):
    checks = {}
    crawl = rules.can_fetch("Googlebot", url)
    checks["google_crawl"] = observation(crawl, "robots.txt rule for Googlebot")
    if not rules.can_fetch(AGENT, url):
        return checks, "Audit crawler disallowed by robots.txt"
    headers, html = fetch(url)
    parser = PageParser()
    is_html = headers.get_content_type() in ("text/html", "application/xhtml+xml")
    if is_html:
        parser.feed(html)
        parser.close()
    checks["accessible_html"] = observation(is_html and parser.readable, "Fetched page type and body text")
    for header in headers.get_all("X-Robots-Tag", []):
        # A crawler prefix scopes the remaining directives in this header.
        scoped = re.match(r"^([\w*-]+)\s*:\s*(.*)$", header.strip())
        if scoped and scoped[1].lower() not in ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after"):
            if scoped[1].lower() not in ("googlebot", "*"):
                continue
            header = scoped[2]
        parser.directives.append(header)
    directives = ",".join(parser.directives).lower()
    if re.search(r"\bnosnippet\b|\bmax-snippet\s*:\s*0\b", directives):
        checks["snippet_allowed"] = observation(False, directives)
    if re.search(r"(?:^|[,\s])(?:noindex|none)(?:$|[,\s])", directives):
        checks["indexing_permitted"] = observation(False, directives)
    return checks, None


def read_rules(origin):
    rules = RobotFileParser()
    try:
        _, body = fetch(origin + "/robots.txt")
    except HTTPError as exc:
        if exc.code not in (404, 410):
            raise
        body = ""
    rules.parse(body.splitlines())
    return rules


def audit_site(data, live=False):
    if not isinstance(data, dict) or not isinstance(data.get("pages"), list) or not 1 <= len(data["pages"]) <= 50:
        raise ValueError("Supply 1 to 50 selected pages")
    pages = []
    seen = set()
    origin = None
    for page in data["pages"]:
        if not isinstance(page, dict):
            raise ValueError("Page must be an object")
        url = page.get("url")
        parts = validate_url(url)
        current = parts.scheme + "://" + parts.netloc.lower()
        if url in seen or (origin and current != origin):
            raise ValueError("Use unique pages on one origin")
        origin = current
        seen.add(url)
        supplied = page.get("checks", {})
        if not isinstance(supplied, dict):
            raise ValueError("checks must be an object")
        for key, value in supplied.items():
            if key not in (*GATES, *RUBRIC) or not isinstance(value, dict) or type(value.get("pass")) is not bool or not isinstance(value.get("evidence"), str) or not value["evidence"].strip():
                raise ValueError(f"Invalid evidence for {key}")
        pages.append((url, dict(supplied)))
    rules = None
    warning = None
    if live:
        try:
            rules = read_rules(origin)
        except (OSError, URLError, ValueError, LookupError) as exc:
            warning = str(exc)
    results = []
    for url, checks in pages:
        error = warning
        if rules is not None:
            try:
                observed, error = collect(url, rules)
                checks.update(observed)
            except (OSError, URLError, ValueError, LookupError) as exc:
                error = str(exc)
        blockers = [key for key in (*GATES, "indexing_permitted") if checks.get(key, {}).get("pass") is False]
        status = "blocked" if blockers else "verified" if all(k in checks for k in GATES) else "unknown"
        covered = sum(weight for key, (weight, _) in RUBRIC.items() if key in checks)
        earned = sum(weight for key, (weight, _) in RUBRIC.items() if checks.get(key, {}).get("pass"))
        fixes = [fix for key, (_, fix) in RUBRIC.items() if checks.get(key, {}).get("pass") is False]
        if blockers:
            fixes.insert(0, "Review eligibility evidence for " + ", ".join(blockers))
        results.append(dict(url=url, eligibility=status, blockers=blockers, earned_points=earned,
                            assessed_points=covered, readiness_score=earned if covered == 100 else None,
                            missing=[k for k in (*GATES, *RUBRIC) if k not in checks],
                            checks=checks, fixes=fixes, capture_error=error))
    priority = sorted(results, key=lambda p: (p["eligibility"] != "blocked", not p["fixes"], -(p["assessed_points"] - p["earned_points"])))
    first = priority[0]
    return {"rubric": "KlickSmartAI AIO readiness v1", "pages_audited": len(results),
            "eligibility_counts": dict(Counter(p["eligibility"] for p in results)),
            "priority_page": first["url"], "next_action": next(iter(first["fixes"]), "Collect missing evidence" if first["missing"] else "Monitor target query"),
            "pages": results}
