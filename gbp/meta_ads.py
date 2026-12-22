"""Offline Meta advertiser evidence classification; never performs network requests."""
from urllib.parse import urlencode, urlsplit

def advertiser_search(profile, evidence=None):
    name = profile.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Business name required for advertiser search")
    url = "https://www.facebook.com/ads/library/?" + urlencode({
        "active_status": "active", "ad_type": "all", "country": "CA",
        "q": name, "search_type": "keyword_unordered"})
    result = {"business": name, "search_url": url, "status": "unknown",
              "active_ad_count": None, "route": "verify_advertiser",
              "source": None, "checked_at": None, "page_id": None}
    # Agent host resolves its connected Hermoso account and executes this plan.
    # Cost quote is deliberately separate from the billable call.
    arguments = {"companyName": name.strip(), "country": "CA",
                 "status": "ACTIVE", "mediaType": "ALL", "limit": 8}
    website = profile.get("website")
    if isinstance(website, str) and website.strip():
        try:
            domain = urlsplit(website if "://" in website else "https://" + website).hostname
            if domain:
                arguments["domain"] = domain
        except ValueError:
            pass
    result["research_plan"] = {
        "provider": "Hermoso AI", "tool": "search_meta_ads",
        "quote_arguments": dict(arguments, get_cost=True),
        "search_arguments": arguments,
        "requires_host_account": True, "requires_credit_approval": True,
        "fallback": "manual_meta_ad_library",
    }
    if evidence is None:
        return result
    if not isinstance(evidence, dict):
        raise ValueError("Advertiser evidence must be an object")
    status = evidence.get("status")
    if status not in ("active", "none_found", "unknown"):
        raise ValueError("Invalid advertiser status")
    count = evidence.get("active_ad_count")
    if count is not None and (type(count) is not int or count < 0):
        raise ValueError("Invalid ad count")
    if status == "active" and count == 0 or status == "none_found" and count not in (None, 0):
        raise ValueError("Contradictory ad count")
    for key in ("source", "checked_at", "page_id"):
        result[key] = evidence.get(key)
    if evidence.get("identity_verified") is not True or not all(
        isinstance(result[k], str) and result[k].strip()
        for k in ("source", "checked_at", "page_id")
    ):
        return result
    result.update(status=status, active_ad_count=count if status != "unknown" else None)
    if status == "active":
        result["route"] = "priority_story_ad_review"
    elif status == "none_found":
        result["route"] = "alternate_opportunity_review"
    return result
