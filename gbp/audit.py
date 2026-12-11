"""Deterministic completeness audit. No external services."""
from urllib.parse import urlsplit

def present(value):
    return isinstance(value, str) and bool(value.strip())

def website_ok(value):
    if not present(value):
        return False
    try:
        u = urlsplit(value)
        return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password
    except ValueError:
        return False

def nonempty_list(value):
    return isinstance(value, list) and any(present(x) for x in value)

def audit(profile):
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    model = profile.get("business_model")
    if model not in ("storefront", "service_area", "hybrid"):
        raise ValueError("business_model must be storefront, service_area or hybrid")
    checks = [
        ("name", 10, present(profile.get("name")), "Verify real-world business name; do not add keywords."),
        ("category", 15, present(profile.get("primary_category")), "Confirm the most specific accurate primary category."),
        ("phone", 10, present(profile.get("phone")), "Confirm the authorized customer-facing phone number."),
        ("website", 10, website_ok(profile.get("website")), "Confirm a relevant secure website URL."),
        ("hours", 10, isinstance(profile.get("hours"), dict) and bool(profile["hours"]), "Review applicable regular and special hours."),
        ("description", 10, present(profile.get("description")), "Draft a factual, non-promotional business description."),
        ("services", 10, nonempty_list(profile.get("services")), "Review applicable, genuinely offered services."),
        ("photos", 5, type(profile.get("photo_count")) is int and profile["photo_count"] > 0, "Request authentic, permissioned business photos."),
        ("location", 20, (present(profile.get("public_address")) if model in ("storefront","hybrid") else True) and (nonempty_list(profile.get("service_areas")) if model in ("service_area","hybrid") else True) and (not present(profile.get("public_address")) if model == "service_area" else True), "Confirm eligibility, accurate address visibility and applicable service areas; never invent an address."),
    ]
    findings = [{"id":k,"weight":w,"status":"present" if ok else "review","recommendation":msg} for k,w,ok,msg in checks]
    return {"schema_version":"1.0","score":sum(w for _,w,ok,_ in checks if ok),"score_type":"internal_completeness_heuristic","findings":findings,"limitations":["Presence does not establish accuracy, eligibility, verification, or ranking.","Some fields may be inapplicable; operator review is mandatory."]}

def plan(profile):
    report = audit(profile)
    return {"mode":"recommendation_only","actions":[{"id":f["id"],"priority":"P0" if f["id"] in ("name","location","category") else "P1","recommendation":f["recommendation"],"state":"pending_human_review","weight":f["weight"]} for f in report["findings"] if f["status"]=="review"],"writes_enabled":False}
