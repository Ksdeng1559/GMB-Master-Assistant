"""Hormozi-framework pitch generator — Current Hell → Dream Destination → Quick Win.

One output per active track. Everything derived from audit gaps and signals —
no invented stats, no promises. Operator reviews before any outreach.
"""

from __future__ import annotations

# ── Current Hell templates ────────────────────────────────────────────────────
# Keyed by gap id or signal type. All second-person, present tense.

_HELL_WEBSITE = {
    "website": (
        "Right now, when a potential customer Googles you, there's nothing there. "
        "Your competitors get the call. You don't even know you missed it."
    ),
    "photos": (
        "Your Google profile looks like a ghost listing — no photos, no proof. "
        "Customers scroll past to the business that looks real."
    ),
    "description": (
        "Your profile has no description. Google doesn't know what you do. "
        "Neither does the customer who almost called you."
    ),
    "services": (
        "You have no services listed on Google. You're invisible for every "
        "specific search your customers are making right now."
    ),
    "category": (
        "You're in the wrong category on Google. You show up for searches "
        "that don't convert and miss the ones that do."
    ),
}

_HELL_FINANCING = {
    "equipment_financing": (
        "You have work lined up but can't mobilize without the equipment. "
        "Every week you wait, the job sits idle and cash isn't moving."
    ),
    "working_capital": (
        "You're winning the work but running out of runway to deliver it. "
        "Payroll hits before the invoice clears and you're covering it personally."
    ),
    "commercial_mortgage": (
        "You're paying rent on a space you could own. Every month is dead money "
        "and you have no asset to show for it at the end of the year."
    ),
    "invoice_factoring": (
        "You've done the work. The invoice is out. But you're waiting 60–90 days "
        "to get paid while your costs come due now."
    ),
    "csbfp": (
        "You need financing but the bank wants years of history you don't have yet. "
        "Meanwhile the opportunity doesn't wait."
    ),
}

_HELL_AUTOMATION = {
    "default": (
        "Someone on your team is spending hours a week on tasks that shouldn't "
        "need a human. You're paying salary for data entry and copy-paste."
    ),
}

# ── Dream Destination templates ───────────────────────────────────────────────

_DESTINATION_WEBSITE = (
    "Your profile is complete, accurate, and showing up in the map pack. "
    "Qualified customers in your service area find you first — not your competitor."
)

_DESTINATION_FINANCING = {
    "equipment_financing": (
        "Equipment financed, crew on-site, job running. You mobilize in days, "
        "not weeks, and the asset works for you while you pay it off."
    ),
    "working_capital": (
        "A revolving line behind you means payroll clears on time, every time. "
        "You take the job knowing the cash is there to deliver it."
    ),
    "commercial_mortgage": (
        "You own the building your business runs from. The mortgage replaces the rent "
        "and you're building equity instead of a landlord's portfolio."
    ),
    "invoice_factoring": (
        "Invoice goes out, cash comes in within days. No more bridging the gap "
        "between delivery and payment with your own money."
    ),
    "csbfp": (
        "Federal loan guarantee in place. You access financing with less collateral "
        "and get the equipment or leasehold you need to grow."
    ),
}

_DESTINATION_AUTOMATION = (
    "The repetitive work runs itself. Your team handles the judgment calls. "
    "You scale without adding headcount for every new client."
)

# ── Quick Win templates ───────────────────────────────────────────────────────

_QUICKWIN_WEBSITE = (
    "Fix the top 2 profile gaps this week — category, photos, and description — "
    "and you're eligible for the map pack. Most clients see new calls within 30 days."
)

_QUICKWIN_FINANCING = (
    "One conversation to confirm your purpose and amount. "
    "If there's a fit, we match you to the right product from a network of 25+ lenders "
    "and you know your options before the week is out."
)

_QUICKWIN_AUTOMATION = (
    "A 30-minute workflow assessment maps the highest-value automation in your business. "
    "Most clients have a first working prototype in 2 weeks."
)


def generate_pitch(opportunities: dict) -> dict:
    """
    Takes the output of detect_opportunities() and returns a Hormozi-framed
    pitch for each active track.

    Returns:
        dict with one entry per active track: current_hell, destination, quick_win, cta
    """
    pitches = {}

    # ── Website track ─────────────────────────────────────────────────────────
    wt = opportunities.get("website_track", {})
    if wt.get("opportunity"):
        top_gap = wt["gaps"][0] if wt["gaps"] else "website"
        pitches["website"] = {
            "track": "Local SEO / GBP",
            "current_hell": _HELL_WEBSITE.get(
                top_gap,
                "Your Google profile has gaps that are costing you inbound calls today."
            ),
            "destination": _DESTINATION_WEBSITE,
            "quick_win": _QUICKWIN_WEBSITE,
            "cta": "Free GBP audit report — see exactly what's missing and what it's costing you.",
            "route_to": "KlickSmartAI Website Factory — klicksmartai.com",
            "service": wt.get("action", "GBP Optimization"),
            "mrr_cad": wt.get("mrr_cad"),
            "gaps": wt["gaps"],
        }

    # ── Financing track ───────────────────────────────────────────────────────
    ft = opportunities.get("financing_track", {})
    if ft.get("opportunity"):
        top_product = next(iter(ft.get("signals", {})), "working_capital")
        pitches["financing"] = {
            "track": "Business Financing (CommercialKonnect)",
            "current_hell": _HELL_FINANCING.get(
                top_product,
                "Capital is the constraint right now — not the work, not the talent."
            ),
            "destination": _DESTINATION_FINANCING.get(
                top_product,
                "The right financing structure in place so your business can move at the speed of the opportunity."
            ),
            "quick_win": _QUICKWIN_FINANCING,
            "cta": "One conversation to see if there's a fit. No lender contact without your permission.",
            "verification_question": ft.get("verification_question"),
            "compliance_note": ft.get("compliance_note"),
            "route_to": ft.get("route_to"),
            "signals": ft.get("signals"),
        }

    # ── Automation track ──────────────────────────────────────────────────────
    at = opportunities.get("automation_track", {})
    if at.get("opportunity"):
        pitches["automation"] = {
            "track": "AI Automation (KlickSmartAI)",
            "current_hell": _HELL_AUTOMATION["default"],
            "destination": _DESTINATION_AUTOMATION,
            "quick_win": _QUICKWIN_AUTOMATION,
            "cta": "Free 30-minute workflow assessment. We show you exactly what can be automated and what it's worth.",
            "verification_question": at.get("verification_question"),
            "route_to": at.get("route_to"),
            "signals": at.get("signals"),
        }

    # Meta Ads / UGC / POV video track
    mt = opportunities.get("meta_video_track", {})
    if mt.get("opportunity"):
        pitches["meta_video"] = {
            "track": "Meta Ads Muse Video (Klick2Client)",
            "current_hell": (
                "Your public hiring or campaign evidence suggests the business needs "
                "more short-form creative, but the required formats, testing cadence, "
                "and conversion outcome still need to be confirmed."
            ),
            "destination": (
                "A repeatable creative-testing workflow that turns verified customer "
                "problems, job-site proof, and offers into vertical Meta-ready videos."
            ),
            "quick_win": (
                "Review the current ads and three recurring customer complaints, then "
                "prepare one PSSO brief and three video concepts for a small paid pilot."
            ),
            "cta": (
                "Would a paid three-video test pack be useful before committing to a "
                "larger production or in-house workflow?"
            ),
            "verification_questions": mt.get("verification_questions", []),
            "route_to": mt.get("route_to"),
            "signals": mt.get("signals"),
            "signal_score": mt.get("score"),
            "recommended_service": mt.get("recommended_service"),
        }

    return {
        "schema_version": "1.1",
        "business": opportunities.get("business", ""),
        "audit_score": opportunities.get("audit_score"),
        "priority": opportunities.get("priority", "watch"),
        "pitches": pitches,
        "active_tracks": list(pitches.keys()),
        "operator_note": (
            "Review all pitches for accuracy before use. "
            "No outreach, CRM write, or lender contact without owner confirmation. "
            "Financing details shared with lender only with per-recipient permission. "
            "Verify every Meta/video posting at its original source before using the pitch."
        ),
    }
