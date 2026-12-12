"""Optional, offline local demand and commercial opportunity scoring."""
from datetime import datetime, timezone

WEIGHTS = {"reputation": 15, "demand": 20, "maps_gap": 15,
           "website_gap": 15, "conversion_gap": 15,
           "competitor_gap": 10, "aio_gap": 10}
SERVICES = {"maps_gap": "Local SEO / GBP optimization",
            "website_gap": "Website Factory / SEO remediation",
            "conversion_gap": "AI concierge / booking",
            "competitor_gap": "Service landing pages",
            "aio_gap": "Optional AIO/GEO optimization"}

def score_local_leads(data):
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    if data.get("enabled") is not True:
        return {"status": "disabled", "commercial_opportunity_score": None}
    if data.get("authorized_source") is not True:
        raise ValueError("Permitted source must be confirmed")
    evidence = data.get("evidence", {})
    if not isinstance(evidence, dict):
        raise ValueError("Evidence must be an object")
    points, unknown, offers = {}, [], []
    now = datetime.now(timezone.utc)
    for key, weight in WEIGHTS.items():
        item = evidence.get(key)
        if item is None:
            unknown.append(key)
            continue
        if not isinstance(item, dict):
            raise ValueError("Invalid evidence: " + key)
        value = item.get("fraction")
        source = item.get("source")
        try:
            date = datetime.fromisoformat(item.get("observed_at", ""))
            valid_date = date.tzinfo is not None and 0 <= (now-date).total_seconds() <= 30*86400
        except (ValueError, TypeError):
            valid_date = False
        if (not isinstance(value, (int, float)) or isinstance(value, bool)
                or not 0 <= value <= 1 or not isinstance(source, str)
                or not source.strip() or not valid_date):
            raise ValueError("Invalid or stale evidence: " + key)
        points[key] = round(value * weight, 4)
        if key in SERVICES and value >= .5:
            offers.append(SERVICES[key])
    lower = round(sum(points.values()), 2)
    upper = round(lower + sum(WEIGHTS[k] for k in unknown), 2)
    coverage = sum(WEIGHTS[k] for k in points)
    score = lower if not unknown else None
    priority = ("call_review" if lower >= 80 else "email_review" if lower >= 65
                else "nurture_review" if lower >= 50 else "deprioritize") if not unknown else "research"
    return {"schema_version": "1.0", "status": "review",
            "commercial_opportunity_score": score, "score_bounds": [lower, upper],
            "evidence_coverage_percent": coverage, "unknown": unknown,
            "points": points, "recommended_billr_services": offers,
            "next_action": priority, "human_review_required": True,
            "limitations": ["Input fractions are analyst assessments, not provider scores.",
                            "No live calls, CRM writes, outreach or revenue guarantees."]}
