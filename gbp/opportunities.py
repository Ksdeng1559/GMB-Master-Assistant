"""Opportunity detection layer — runs after audit.py, produces two-track signals.

Rules (from docs/FINANCING_SIGNAL.md and docs/JOBBANK_HIRING_SIGNALS.md):
- One discovery record, two separate tracks.
- A signal without a dated trigger is marked 'watch' — no outreach.
- Financing details shared with lender only with per-recipient owner permission.
- Job posting alone ≠ financing need. Growth vs replacement must be verified.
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

# GBP completeness gaps that = website / local SEO opportunity
WEBSITE_OPPORTUNITY_GAPS = [
    "website",   # missing or non-https
    "photos",    # zero photos
    "services",  # no services listed
    "description",
]


def detect_opportunities(profile: dict, audit_findings: list, hiring_notes: str = "") -> dict:
    """
    Run after audit(). Produce a two-track opportunity record.

    Args:
        profile: normalized GBP profile dict
        audit_findings: list of findings from audit()
        hiring_notes: free-text string from manual Job Bank / Indeed check (optional)

    Returns:
        opportunity dict with website_track, financing_track, automation_track
    """
    gaps = {f["id"] for f in audit_findings if f["status"] == "review"}

    # ── Track 0: Website / Local SEO opportunity ─────────────────────────────
    website_gaps = [g for g in WEBSITE_OPPORTUNITY_GAPS if g in gaps]
    website_track = {
        "opportunity": bool(website_gaps),
        "gaps": website_gaps,
        "action": "Website & Local SEO — KlickSmartAI Website Factory",
        "route_to": "KlickSmartAI Website Factory — klicksmartai.com",
        "mrr_cad": 499 if website_gaps else None,
    }

    # ── Track 1: Financing signal ─────────────────────────────────────────────
    text_to_scan = " ".join([
        profile.get("description") or "",
        profile.get("name") or "",
        " ".join(profile.get("services") or []),
        hiring_notes or "",
    ]).lower()

    financing_signals_found = {}
    for product, keywords in FINANCING_SIGNALS.items():
        matched = [kw for kw in keywords if kw in text_to_scan]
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

    # ── Track 2: AI automation signal ────────────────────────────────────────
    automation_matched = [kw for kw in AUTOMATION_SIGNALS if kw in text_to_scan]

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

    return {
        "schema_version": "1.0",
        "business": profile.get("name", ""),
        "audit_score": sum(
            f["weight"] for f in audit_findings if f["status"] == "present"
        ),
        "website_track": website_track,
        "financing_track": financing_track,
        "automation_track": automation_track,
        "priority": _priority(website_track, financing_track, automation_track),
        "limitations": [
            "Signals are keyword-pattern matches on supplied text, not confirmed facts.",
            "A job posting alone does not establish a financing need.",
            "No outreach, CRM write, or lender contact without owner confirmation.",
            "Operator review mandatory before any action.",
        ],
    }


def _priority(w: dict, f: dict, a: dict) -> str:
    """Hot = multiple tracks active. Warm = one. Watch = none."""
    active = sum([w["opportunity"], f["opportunity"], a["opportunity"]])
    if active >= 2:
        return "hot"
    if active == 1:
        return "warm"
    return "watch"
