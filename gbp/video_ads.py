"""Offline video-advertising audit for observed Meta video creatives.

Rules (docs/VIDEO_AD_AUDIT.md):
- Public creatives support creative review only. They never state or imply spend,
  ROAS, conversion rate, or whether an ad succeeded. No rule reads such a field,
  and none may be inferred from a public creative.
- A sample is not the account. A missing format or hook in the sample is a
  hypothesis, never proof of an account-wide gap.
- An unverified advertiser identity blocks creative findings: the observed ads may
  belong to a different business, so scoring them would be fiction.
- Nothing here performs a network request or writes to a profile or CRM.
"""

from datetime import date
from urllib.parse import urlencode, urlsplit

SCHEMA_VERSION = "1.0"

# Weighted coverage checks, capped at 100 in total. Higher score = the observed
# sample carries more of the creative elements a paid-social test needs.
CHECKS = (
    ("sample_size", 12),
    ("hook", 14),
    ("hook_variants", 10),
    ("duration", 12),
    ("vertical_frame", 12),
    ("captions", 12),
    ("call_to_action", 8),
    ("offer", 8),
    ("customer_proof", 7),
    ("freshness", 5),
)

ASPECT_RATIOS = ("9:16", "4:5", "1:1", "16:9")
VERTICAL_RATIOS = ("9:16", "4:5")
FORMATS = ("live_action", "ugc_testimonial", "motion_graphics", "slideshow", "unknown")

MIN_USEFUL_SAMPLE = 3
FEED_DURATION_MIN_S = 10
FEED_DURATION_MAX_S = 45
HOOK_WORD_LIMIT = 12
FRESHNESS_DAYS = 45

STATUSES = ("active", "none_found", "unknown")


def _text(value):
    """Return a stripped string, or None when the value is blank or not a string."""
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _int_or_none(value, field):
    if value is None:
        return None
    if type(value) is not int or value < 0:
        raise ValueError("Invalid " + field)
    return value


def _bool_or_none(value, field):
    if value is None:
        return None
    if type(value) is not bool:
        raise ValueError("Invalid " + field)
    return value


def _iso_date(value, field):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Invalid " + field)
    try:
        return date.fromisoformat(value.strip()[:10])
    except ValueError:
        raise ValueError("Invalid " + field) from None


def _normalize_ad(raw):
    """Validate one observed creative and keep only the fields the rules read."""
    if not isinstance(raw, dict):
        raise ValueError("Each observed ad must be an object")
    aspect = _text(raw.get("aspect_ratio"))
    if aspect is not None and aspect not in ASPECT_RATIOS:
        raise ValueError("Invalid aspect_ratio")
    creative_format = _text(raw.get("format"))
    if creative_format is not None and creative_format not in FORMATS:
        raise ValueError("Invalid format")
    return {
        "ad_id": _text(raw.get("ad_id")),
        "format": creative_format or "unknown",
        "duration_s": _int_or_none(raw.get("duration_s"), "duration_s"),
        "aspect_ratio": aspect,
        "captions": _bool_or_none(raw.get("captions"), "captions"),
        "hook_text": _text(raw.get("hook_text")),
        "cta": _text(raw.get("cta")),
        "offer": _text(raw.get("offer")),
        "landing_page": _text(raw.get("landing_page")),
        "last_seen": _iso_date(raw.get("last_seen"), "last_seen"),
    }


def video_ad_plan(profile):
    """Emit the research plan for pulling a prospect's video creatives.

    Mirrors meta_ads.advertiser_search: it builds the manual Ad Library link and a
    Hermoso AI search_meta_ads request with a separate cost quote. The CLI never
    calls the tool; a connected agent host does, after credit approval.
    """
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    name = _text(profile.get("name"))
    if name is None:
        raise ValueError("Business name required for video ad audit")

    search_url = "https://www.facebook.com/ads/library/?" + urlencode({
        "active_status": "active", "ad_type": "all", "country": "CA",
        "q": name, "search_type": "keyword_unordered"})

    arguments = {"companyName": name, "country": "CA", "status": "ACTIVE",
                 "mediaType": "VIDEO", "limit": 8}
    website = _text(profile.get("website"))
    if website is not None:
        try:
            domain = urlsplit(website if "://" in website else "https://" + website).hostname
            if domain:
                arguments["domain"] = domain
        except ValueError:
            pass

    return {
        "business": name,
        "search_url": search_url,
        "status": "unknown",
        "sample_contract": {
            "one_object_per_creative": True,
            "fields": ["ad_id", "format", "duration_s", "aspect_ratio", "captions",
                       "hook_text", "cta", "offer", "landing_page", "last_seen"],
            "format_values": list(FORMATS),
            "aspect_ratio_values": list(ASPECT_RATIOS),
            "note": "Record what the creative shows. Never record or estimate spend, "
                    "reach, ROAS or conversions.",
        },
        "research_plan": {
            "provider": "Hermoso AI", "tool": "search_meta_ads",
            "quote_arguments": dict(arguments, get_cost=True),
            "search_arguments": arguments,
            "requires_host_account": True, "requires_credit_approval": True,
            "media_type_fallback": "If the connected tool rejects mediaType VIDEO, "
                                   "request mediaType ALL and keep only video samples; "
                                   "record which request was used.",
            "fallback": "manual_meta_ad_library",
        },
    }


def audit_video_ads(profile, observations):
    """Score an operator-supplied sample of a prospect's video creatives.

    ``observations`` is the private evidence record: identity gate fields plus a
    list of observed creatives. Returns findings, a coverage score, a grade and a
    route. It never judges performance and never replaces opening the source.
    """
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    name = _text(profile.get("name"))
    if name is None:
        raise ValueError("Business name required for video ad audit")
    if not isinstance(observations, dict):
        raise ValueError("Video ad observations must be an object")

    status = observations.get("status")
    if status not in STATUSES:
        raise ValueError("Invalid video ad status")

    raw_ads = observations.get("ads")
    if raw_ads is None:
        raw_ads = []
    if not isinstance(raw_ads, list):
        raise ValueError("Video ad samples must be a list")
    ads = [_normalize_ad(raw) for raw in raw_ads]

    if status == "none_found" and ads:
        raise ValueError("Contradictory video ad samples")
    if status == "active" and not ads:
        raise ValueError("Active status requires at least one observed creative")

    checked_at = _iso_date(observations.get("checked_at"), "checked_at")
    source = _text(observations.get("source"))
    page_id = _text(observations.get("page_id"))
    verified = observations.get("identity_verified") is True and all(
        v is not None for v in (source, checked_at, page_id))

    result = {
        "schema_version": SCHEMA_VERSION,
        "business": name,
        "status": "unknown" if not verified else status,
        "checked_at": checked_at.isoformat() if checked_at else None,
        "page_id": page_id,
        "source": source,
        "score": 0,
        "score_type": "internal_creative_coverage_heuristic",
        "grade": "unverified",
        "sample": {"video_ads_observed": len(ads)},
        "findings": [],
        "opportunity": False,
        "recommended_service": None,
        "route_to": None,
        "limitations": _limitations(),
    }

    if not verified:
        result["findings"] = [{
            "id": "identity_unverified", "weight": 0, "status": "review",
            "recommendation": "Verify the advertiser page against the business name, "
                              "website domain and municipality, then record source URL, "
                              "checked_at and page_id before auditing creatives.",
        }]
        return result

    findings, passed = _findings(ads, checked_at)
    score = sum(weight for check_id, weight in CHECKS if check_id in passed)
    grade = _grade(score, len(ads))

    result.update(
        score=score,
        grade=grade,
        sample=_sample_summary(ads),
        findings=findings,
        opportunity=grade != "strong",
        recommended_service=_service(grade),
        route_to=_route(grade, len(ads)),
    )
    return result


def _findings(ads, checked_at):
    """Return (findings, set of passed check ids). Deterministic, order-stable."""
    count = len(ads)
    hooks = [a["hook_text"] for a in ads if a["hook_text"]]
    durations = [a["duration_s"] for a in ads if a["duration_s"] is not None]
    ratios = {a["aspect_ratio"] for a in ads if a["aspect_ratio"]}
    measured_captions = [a["captions"] for a in ads if a["captions"] is not None]
    ctas = [a["cta"] for a in ads if a["cta"]]
    offers = [a["offer"] for a in ads if a["offer"]]
    formats = {a["format"] for a in ads}

    passed = set()
    findings = []

    def check(check_id, ok, recommendation):
        if ok:
            passed.add(check_id)
        findings.append({
            "id": check_id,
            "weight": dict(CHECKS)[check_id],
            "status": "present" if ok else "review",
            "recommendation": recommendation,
        })

    check("sample_size", count >= MIN_USEFUL_SAMPLE,
          "Review at least three distinct creatives before judging consistency; a "
          "sample of one or two is a look, not an account.")
    check("hook", any(len(h.split()) <= HOOK_WORD_LIMIT for h in hooks),
          "Open with one concrete line inside the first two seconds, twelve words or "
          "fewer, naming the problem the customer already has.")
    check("hook_variants", len(set(hooks)) >= 2,
          "Run at least two distinct openings of the same creative so the sample "
          "tests an idea instead of one execution.")
    check("duration", any(FEED_DURATION_MIN_S <= d <= FEED_DURATION_MAX_S for d in durations),
          "Cut at least one edit inside the 10 to 45 second feed range; long "
          "explanations and sub-ten-second clips serve different placements.")
    check("vertical_frame", bool(ratios & set(VERTICAL_RATIOS)),
          "Shoot or cut at least one 9:16 version so Reels and Stories placements "
          "are available.")
    check("captions", bool(measured_captions) and
          sum(1 for c in measured_captions if c) * 2 >= len(measured_captions),
          "Burn captions in on most creatives; feed viewing is often sound-off, and "
          "a viewer who cannot read the offer is not a lead.")
    check("call_to_action", bool(ctas),
          "State one explicit next step in the creative and carry the same step onto "
          "the landing page.")
    check("offer", bool(offers),
          "Name the offer in the creative: what the customer gets, for what, and any "
          "boundary. Never state a guaranteed outcome.")
    check("customer_proof", "ugc_testimonial" in formats,
          "Include one customer-proof creative (job site, before and after, or a real "
          "testimonial) with the customer's permission.")
    fresh = []
    if checked_at:
        fresh = [a["last_seen"] for a in ads
                 if a["last_seen"] and (checked_at - a["last_seen"]).days <= FRESHNESS_DAYS]
    check("freshness", bool(fresh),
          "Confirm the sample was live within the last 45 days and recheck before any "
          "outreach; stale screenshots are not current ad activity.")

    if count < MIN_USEFUL_SAMPLE:
        findings.append({
            "id": "sample_too_small", "weight": 0, "status": "review",
            "recommendation": "Grade is capped at thin until at least three creatives "
                              "are observed; ask for the full active-ad list or a page "
                              "filtered view before proposing work.",
        })
    return findings, passed


def _sample_summary(ads):
    durations = [a["duration_s"] for a in ads if a["duration_s"] is not None]
    hooks = {a["hook_text"] for a in ads if a["hook_text"]}
    last_seen = [a["last_seen"] for a in ads if a["last_seen"]]
    return {
        "video_ads_observed": len(ads),
        "formats": sorted({a["format"] for a in ads}),
        "aspect_ratios": sorted(r for r in {a["aspect_ratio"] for a in ads} if r),
        "distinct_hooks": len(hooks),
        "captions_measured": sum(1 for a in ads if a["captions"] is not None),
        "captions_on": sum(1 for a in ads if a["captions"] is True),
        "duration_s_range": [min(durations), max(durations)] if durations else None,
        "latest_last_seen": max(last_seen).isoformat() if last_seen else None,
    }


def _grade(score, count):
    if count < MIN_USEFUL_SAMPLE:
        return "thin"
    if score >= 80:
        return "strong"
    if score >= 55:
        return "partial"
    if score >= 30:
        return "thin"
    return "absent"


def _service(grade):
    if grade == "strong":
        return ("Video creative refresh — keep the winning concept, test two new "
                "openings and one new proof creative")
    return ("Meta Video Test Pack — three vertical concepts, hook variations, "
            "captions, and paid-social delivery")


def _route(grade, count):
    if count == 0 or grade == "absent":
        return "video_ad_gap_review"
    if grade == "strong":
        return "creative_scale_review"
    return "creative_refresh_review"


def _limitations():
    return [
        "A public creative shows what was published, never how it performed. No spend, "
        "reach, ROAS, conversion or quality score can be inferred.",
        "A sample is not the account: absent formats or hooks are a hypothesis to "
        "verify, not proof of an account-wide gap.",
        "Scores are an internal creative-coverage heuristic, not a platform metric and "
        "not a forecast of results.",
        "Recheck the source before outreach; an ad observed once may already be off.",
        "No outreach, CRM write, or creative spend without a human approving the "
        "evidence and the channel.",
    ]
