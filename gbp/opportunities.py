"""Opportunity detection layer — runs after audit.py, produces separate signals.

Rules (from docs/FINANCING_SIGNAL.md, docs/JOBBANK_HIRING_SIGNALS.md, and
docs/META_VIDEO_HIRING_SIGNALS.md):
- One discovery record, separate commercial tracks.
- A signal without dated, attributable evidence is research only.
- Financing details shared with a lender only with per-recipient owner permission.
- A job posting alone does not prove financing need or outsourcing intent.
- Meta/video signals are keyword matches on operator-supplied evidence, never a
  substitute for opening the source and checking its current status.
"""

# Financing signals in profile data
FINANCING_SIGNALS = {
    "equipment_financing": [
        "equipment", "machinery", "vehicle", "truck", "fleet", "tools",
        "excavator", "crane", "lift", "compressor",
    ],
    "working_capital": [
        "hiring", "new crew", "new staff", "expansion", "second location",
        "new branch", "opening", "scaling", "growing",
    ],
    "commercial_mortgage": [
        "new location", "buying", "purchasing premises", "own our building",
        "leasehold", "build out",
    ],
    "invoice_factoring": [
        "receivables", "invoices outstanding", "waiting to get paid",
        "slow pay", "net 60", "net 90",
    ],
    "csbfp": [
        "small business loan", "government loan", "startup financing",
        "new equipment", "franchise",
    ],
}

# AI automation signals in profile / job postings
AUTOMATION_SIGNALS = [
    "crm admin", "crm administrator", "appointment coordinator",
    "operations coordinator", "office manager", "dispatcher",
    "scheduling", "booking coordinator", "admin assistant",
    "data entry", "follow up", "lead coordinator",
]

# Paid-social creative and hiring signals. Categories are deliberately separate so
# the output explains why a record scored rather than returning one opaque score.
META_VIDEO_SIGNALS = {
    "meta_ads": [
        "meta ads", "facebook ads", "instagram ads", "paid social",
        "media buyer", "performance marketing", "meta ads manager", "meta pixel",
    ],
    "ugc_video": [
        "ugc", "user-generated content", "user generated content",
        "creator-style", "creator style", "testimonial video", "product demo",
    ],
    "pov_short_form": [
        "pov", "short-form video", "short form video", "reels", "tiktok",
        "youtube shorts", "vertical video", "9:16",
    ],
    "production_demand": [
        "content creator", "videographer", "video editor", "video producer",
        "creative strategist", "social media creator",
    ],
    "local_service_proof": [
        "job site", "job-site", "before and after", "before-and-after",
        "day in the life", "field crews", "service trucks",
    ],
    "outsourcing_intent": [
        "freelance", "contract", "contractor", "project rate",
        "ongoing freelance", "agency partner",
    ],
    "hiring_intent": [
        "we're hiring", "we are hiring", "hiring", "seeking",
        "looking for", "apply",
    ],
}

META_VIDEO_WEIGHTS = {
    "meta_ads": 30,
    "ugc_video": 25,
    "pov_short_form": 20,
    "production_demand": 15,
    "local_service_proof": 10,
    "outsourcing_intent": 20,
    "hiring_intent": 10,
}

# GBP completeness gaps that = website / local SEO opportunity
WEBSITE_OPPORTUNITY_GAPS = [
    "website",   # missing or non-https
    "photos",    # zero photos
    "services",  # no services listed
    "description",
]


def detect_opportunities(
    profile: dict,
    audit_findings: list,
    hiring_notes: str = "",
    marketing_notes: str = "",
) -> dict:
    """Run after audit() and produce a multi-track opportunity record.

    hiring_notes and marketing_notes must be manually supplied excerpts or
    summaries from sources the operator is permitted to use. The function makes
    no network request and does not establish that a posting is still active.
    """
    gaps = {f["id"] for f in audit_findings if f["status"] == "review"}

    # Track 0: Website / Local SEO opportunity
    website_gaps = [g for g in WEBSITE_OPPORTUNITY_GAPS if g in gaps]
    website_track = {
        "opportunity": bool(website_gaps),
        "gaps": website_gaps,
        "action": "Website & Local SEO — KlickSmartAI Website Factory",
        "route_to": "KlickSmartAI Website Factory — klicksmartai.com",
        "mrr_cad": 499 if website_gaps else None,
    }

    profile_text = " ".join([
        profile.get("description") or "",
        profile.get("name") or "",
        " ".join(profile.get("services") or []),
    ]).lower()
    operations_text = " ".join([profile_text, hiring_notes or ""]).lower()
    marketing_text = " ".join([
        profile_text,
        hiring_notes or "",
        marketing_notes or "",
    ]).lower()

    # Track 1: Financing signal
    financing_signals_found = {}
    for product, keywords in FINANCING_SIGNALS.items():
        matched = [kw for kw in keywords if kw in operations_text]
        if matched:
            financing_signals_found[product] = matched

    financing_track = {
        "opportunity": bool(financing_signals_found),
        "signals": financing_signals_found,
        "status": "verify" if financing_signals_found else "watch",
        "verification_question": (
            "Is this new work or a replacement? What's the purpose and rough amount?"
            if financing_signals_found else None
        ),
        "compliance_note": (
            "Lender referral requires explicit per-recipient owner permission. "
            "Confirm purpose, amount, and timing before discussing fit."
        ),
        "route_to": "CommercialKonnect → Nayacap referral" if financing_signals_found else None,
    }

    # Track 2: AI automation signal
    automation_matched = [kw for kw in AUTOMATION_SIGNALS if kw in operations_text]
    automation_track = {
        "opportunity": bool(automation_matched),
        "signals": automation_matched,
        "status": "verify" if automation_matched else "watch",
        "verification_question": (
            "What workflow takes your team the most manual time?"
            if automation_matched else None
        ),
        "route_to": "KlickSmartAI → workflow assessment" if automation_matched else None,
    }

    # Track 3: Meta Ads / UGC / POV video signal
    meta_video_matches = {}
    for category, keywords in META_VIDEO_SIGNALS.items():
        matched = sorted({kw for kw in keywords if kw in marketing_text})
        if matched:
            meta_video_matches[category] = matched

    meta_video_score = min(
        100,
        sum(META_VIDEO_WEIGHTS[category] for category in meta_video_matches),
    )
    evidence_supplied = bool((hiring_notes or "").strip() or (marketing_notes or "").strip())
    meta_video_track = {
        "opportunity": bool(meta_video_matches),
        "signals": meta_video_matches,
        "score": meta_video_score,
        "temperature": (
            "hot" if meta_video_score >= 70
            else "warm" if meta_video_score >= 40
            else "watch"
        ),
        "evidence_status": "operator_supplied" if evidence_supplied else "profile_only",
        "status": "verify" if meta_video_matches else "watch",
        "recommended_service": (
            "Meta Video Test Pack — three vertical concepts, hook variations, "
            "captions, and paid-social delivery"
            if meta_video_matches else None
        ),
        "verification_questions": (
            [
                "Is the role or project still active, and when was the source checked?",
                "Is the business open to a freelancer, contractor, or pilot project?",
                "Which outcome matters: leads, booked appointments, sales, or awareness?",
                "May current ads and public customer complaints be reviewed for a PSSO brief?",
            ]
            if meta_video_matches else []
        ),
        "route_to": (
            "Klick2Client → Meta Ads Muse Video assessment"
            if meta_video_matches else None
        ),
    }

    return {
        "schema_version": "1.1",
        "business": profile.get("name", ""),
        "audit_score": sum(
            f["weight"] for f in audit_findings if f["status"] == "present"
        ),
        "website_track": website_track,
        "financing_track": financing_track,
        "automation_track": automation_track,
        "meta_video_track": meta_video_track,
        "priority": _priority(
            website_track, financing_track, automation_track, meta_video_track
        ),
        "limitations": [
            "Signals are keyword-pattern matches on supplied text, not confirmed facts.",
            "A job posting alone does not establish financing need or outsourcing intent.",
            "Open the original source and record its URL, posted date, checked date, and current status.",
            "Do not use recruiter or applicant channels for sales outreach.",
            "No outreach, CRM write, profile change, or lender contact without human review and permission.",
        ],
    }


def _priority(w: dict, f: dict, a: dict, m: dict) -> str:
    """Hot = multiple tracks or a strong creative signal. Warm = one track."""
    active = sum([
        bool(w.get("opportunity")),
        bool(f.get("opportunity")),
        bool(a.get("opportunity")),
        bool(m.get("opportunity")),
    ])
    if m.get("score", 0) >= 70 or active >= 2:
        return "hot"
    if active == 1:
        return "warm"
    return "watch"
