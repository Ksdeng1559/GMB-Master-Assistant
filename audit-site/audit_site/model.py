"""Load and check the data behind each prospect audit page.

Business purpose: every audit page is built from one JSON file per prospect
(data/*.json) plus one brand file (brand.json). Checking those files before we
build stops a half-filled audit, a wrong grade or a missing contact from ever
reaching a prospect. A bad file stops the build with a plain-English message.
"""
import json
import logging
import re
from pathlib import Path

log = logging.getLogger("audit_site.model")

GRADES = {"A", "B", "C", "D", "F"}
SEVERITIES = ("critical", "major", "moderate")
TOKEN_RE = re.compile(r"^[a-z0-9]{6,32}$")
REQUIRED_TEXT = ("name", "area", "category", "trade", "audit_date", "listing_status",
                 "category_status", "right_now", "mock_domain")


class DataError(ValueError):
    """Raised when a data file would produce a wrong or unsafe page."""


def _need(cond, where, message):
    """Stop the build with a clear message naming the file and the field."""
    if not cond:
        raise DataError(f"{where}: {message}")


def _score(block, key, where):
    """Scores are whole numbers from 0 to 100, as the audit tool reports them."""
    value = block.get(key)
    _need(isinstance(value, int) and 0 <= value <= 100, where, f"{key} must be 0-100")
    return value


def slugify(text):
    """'Crucial Plumbing and Heating Ltd.' -> 'crucial-plumbing-and-heating-ltd'."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def load_brand(path):
    """Read KlickSmartAI's own contact details shown on every page."""
    brand = json.loads(Path(path).read_text(encoding="utf-8"))
    where = Path(path).name
    for key in ("name", "tagline", "email", "turnaround", "site_title"):
        _need(isinstance(brand.get(key), str) and brand[key].strip(), where, f"{key} is required")
    _need("@" in brand["email"], where, "email looks wrong")
    # Phone is optional: better no number than a wrong one.
    _need(brand.get("phone") is None or isinstance(brand["phone"], str), where, "phone must be text or null")
    return brand


def check_prospect(data, where):
    """Validate one prospect and return it with a few derived fields added."""
    _need(isinstance(data, dict), where, "file must hold one JSON object")
    for key in REQUIRED_TEXT:
        _need(isinstance(data.get(key), str) and data[key].strip(), where, f"{key} is required")
    _need(re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["audit_date"]), where, "audit_date must be YYYY-MM-DD")
    token = data.get("link_token", "")
    _need(isinstance(token, str) and TOKEN_RE.match(token), where,
          "link_token must be 6-32 lowercase letters/digits (keeps the page address private)")

    scores = data.get("scores") or {}
    for key in ("gmb", "local_seo"):
        _score(scores, key, where)
        _need(scores.get(key + "_grade") in GRADES, where, f"{key}_grade must be A-F")

    reviews = data.get("reviews") or {}
    _need(isinstance(reviews.get("count"), int) and reviews["count"] >= 0, where, "reviews.count required")
    rating = reviews.get("rating")
    _need(rating is None or (isinstance(rating, (int, float)) and 0 <= rating <= 5), where, "rating must be 0-5")

    issues = data.get("issues") or []
    _need(1 <= len(issues) <= 8, where, "list 1 to 8 issues")
    for i, issue in enumerate(issues, 1):
        _need(issue.get("severity") in SEVERITIES, where, f"issue {i} severity must be {SEVERITIES}")
        _need(issue.get("title") and issue.get("why"), where, f"issue {i} needs title and why")

    model = data.get("model") or {}
    for key in ("searches", "ctr_from", "ctr_to", "call_rate", "calls_low", "calls_high"):
        _need(isinstance(model.get(key), (int, float)) and model[key] >= 0, where, f"model.{key} required")
    _need(model["calls_low"] <= model["calls_high"], where, "model.calls_low must not exceed calls_high")

    package = data.get("package") or {}
    for key in ("name", "includes", "entry"):
        _need(package.get(key), where, f"package.{key} required")
    _need(isinstance(data.get("service_areas"), list) and data["service_areas"], where, "service_areas required")

    out = dict(data)
    out["slug"] = slugify(data["name"])
    # The random code makes the address unguessable, so one prospect cannot
    # find another prospect's audit by typing a business name.
    out["sample"] = bool(data.get("sample"))
    out["filename"] = "sample-audit.html" if out["sample"] else f"audit-{out['slug']}-{token}.html"
    return out


def load_prospects(folder):
    """Read every data/*.json file, sorted by name, and check each one."""
    files = sorted(Path(folder).glob("*.json"))
    _need(files, str(folder), "no prospect files found")
    prospects, seen = [], set()
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise DataError(f"{path.name}: not valid JSON ({exc})") from exc
        prospect = check_prospect(data, path.name)
        _need(prospect["filename"] not in seen, path.name, "duplicate page address")
        seen.add(prospect["filename"])
        log.debug("loaded %s -> %s", path.name, prospect["filename"])
        prospects.append(prospect)
    log.info("loaded %d prospect file(s)", len(prospects))
    return prospects
