"""Evidence-gated three-score report; no network or external writes."""
from urllib.parse import urlsplit
from .audit import audit

VERSION = "2.0"
WEIGHTS = {
    "gbp_gap": 15, "reputation_gap": 15, "website_gap": 25,
    "visibility_gap": 20, "economics": 15, "conversion_gap": 10,
}
WEBSITE = {"mobile":20,"performance":20,"technical_seo":20,
           "service_content":20,"conversion":20}

def evidence_score(items, weights):
    if not isinstance(items, dict):
        raise ValueError("observations must be an object")
    unknown = set(items) - set(weights)
    if unknown:
        raise ValueError("unknown observations: " + ", ".join(sorted(unknown)))
    known, total, findings = 0, 0, []
    for key, weight in weights.items():
        item = items.get(key)
        if item is None:
            findings.append({"id":key,"weight":weight,"status":"unknown"})
            continue
        if not isinstance(item, dict):
            raise ValueError(key + ": expected observation object")
        value = item.get("rating")
        if type(value) is not int or not 0 <= value <= 5:
            raise ValueError(key + ": rating must be integer 0–5")
        for field in ("evidence","source","observed_at"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(key + ": missing " + field)
        known += weight
        points = weight * value / 5
        total += points
        findings.append({"id":key,"weight":weight,"points":points,**{
            f:item[f] for f in ("rating","evidence","source","observed_at")}})
    return {"score":round(total) if known == 100 else None,
            "coverage_pct":known,"observed_points":total,"findings":findings}

def three_score(data):
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    url = data.get("gbp_url")
    parsed = urlsplit(url) if isinstance(url,str) else urlsplit("")
    verified = (data.get("gbp_verified") is True and parsed.scheme == "https"
                and bool(parsed.hostname) and bool(data.get("gbp_verified_at")))
    gbp = audit(data["profile"]) if verified and isinstance(data.get("profile"),dict) else None
    website = evidence_score(data.get("website_observations",{}), WEBSITE)
    opportunity = evidence_score(data.get("opportunity_observations",{}), WEIGHTS)
    score = opportunity["score"] if verified else None
    opportunity["score"] = score
    priority = ("hold" if score is None else "A" if score >=80 else
                "B" if score >=60 else "C" if score >=40 else "D")
    return {"schema_version":VERSION,"gbp_health":gbp,
            "website_health":website,"sales_opportunity":opportunity,
            "gbp_identity_verified":verified,"priority":priority,
            "human_review_required":True,"writes_enabled":False,
            "limitations":["GBP health is the legacy completeness heuristic, not verified accuracy.",
                           "Website ratings: 0 poor, 5 strong. Opportunity ratings: 0 low, 5 high.",
                           "Missing evidence is unknown, not zero; no full score until complete.",
                           "Verification is an operator attestation, not a live lookup."]}
