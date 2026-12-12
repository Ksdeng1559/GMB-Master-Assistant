"""Offline, track-isolated presentation briefs. No publication or external writes."""
from datetime import datetime, timezone

def _evidence(item):
    if not isinstance(item, dict):
        raise ValueError("Expected evidence object")
    for key in ("observation", "source", "observed_at"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError("Missing evidence field: " + key)
    date = datetime.fromisoformat(item["observed_at"])
    if date.tzinfo is None or not 0 <= (datetime.now(timezone.utc)-date).total_seconds() <= 30*86400:
        raise ValueError("Evidence must be dated within 30 days")
    return {k:item[k] for k in ("observation","source","observed_at")}

def build_transformation(data):
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    if data.get("enabled") is not True:
        return {"status":"disabled"}
    if data.get("authorized_source") is not True:
        raise ValueError("Confirm permitted source")
    track = data.get("track")
    if track not in ("website","financing","automation"):
        raise ValueError("Select exactly one track")
    business = data.get("business")
    if not isinstance(business,str) or not business.strip():
        raise ValueError("Business required")
    items = data.get("evidence", [])
    if not isinstance(items,list):
        raise ValueError("Evidence must be a list")
    evidence = [_evidence(x) for x in items]
    base = {"schema_version":"1.0","business":business,"track":track,
            "status":"internal_review","human_review_required":True,
            "publish_allowed":False,"evidence":evidence,
            "template":"web-prototype + data-report + storytelling"}
    if not evidence:
        return {**base,"status":"research","next_action":"Obtain dated evidence"}
    if track == "financing":
        # Explicit confirmation is independent of SEO or keyword signals.
        if data.get("independent_trigger_verified") is not True:
            return {**base,"status":"research","next_action":"Verify independent capital-related trigger"}
        if data.get("owner_need_confirmed") is not True:
            return {**base,"status":"discovery_only","next_action":"Ask whether the observed event creates a funding need; do not pitch financing"}
        purpose = data.get("confirmed_purpose")
        timing = data.get("confirmed_timing")
        if not all(isinstance(x,str) and x.strip() for x in (purpose,timing)):
            raise ValueError("Confirmed purpose and timing required")
        return {**base,"brand":"CommercialKonnect","current_reality":{"purpose":purpose,"timing":timing},
                "bridge":"Authorized consultation to assess options, costs, repayment capacity and suitability.",
                "dream_destination":"Explore funding that could support the confirmed business objective if suitable and approved.",
                "cta":"Discuss financing needs","lender_referral_allowed":False,
                "limitations":"No eligibility, approval, rate, funding speed or savings guarantee. Separate recipient-specific permission required."}
    if track == "website":
        scores = data.get("health_scores",{})
        if not isinstance(scores,dict):
            raise ValueError("Scores must be an object")
        allowed = ("gbp","local_visibility","website_seo","conversion","aio")
        output = {}
        for key in allowed:
            item = scores.get(key)
            if item is None:
                output[key] = None
                continue
            ev = _evidence(item)
            value = item.get("score")
            if isinstance(value,bool) or not isinstance(value,(float,int)) or not 0 <= value <= 100:
                raise ValueError("Invalid health score")
            output[key] = {**ev,"score":value}
        return {**base,"brand":"KlickSmartAI","health_scores":output,
                "current_reality":"Review documented digital gaps; do not infer lost revenue.",
                "bridge":"Compare current website with a labeled Website Factory concept.",
                "dream_destination":"Improve discoverability, trust and inquiry capture.",
                "cta":"Review scoped Billr proposal","limitations":"No ranking, lead or revenue guarantees."}
    return {**base,"brand":"KlickSmartAI","current_reality":"Review verified workflow observations.",
            "bridge":"Map the workflow and demonstrate a proposed automation.",
            "dream_destination":"Reduce avoidable manual effort and improve response consistency.",
            "cta":"Review workflow assessment","limitations":"Validate baseline and savings before making claims."}
