"""WSE-01 evidence-based scoring; offline, no network calls."""
CHECKS = {
    "mobile_unfriendly": "Not mobile friendly",
    "no_https": "No HTTPS",
    "old_copyright": "Copyright year at least five years old",
    "broken_assets_or_links": "Broken images or dead links",
    "slow_initial_render": "Over four seconds to initial visible content",
    "obsolete_design": "Obsolete design",
    "missing_primary_cta": "No clear call, booking, order or quote CTA",
    "gbp_contact_mismatch": "Hours or phone mismatch with verified GBP",
    "missing_real_photos": "No authentic business photos",
    "missing_service_content": "Missing service/menu/price information or PDF only",
}
COMMERCIAL = {
    "website_gaps": 25, "reputation_activity": 20,
    "customer_value": 20, "conversion_gaps": 15,
    "active_operations": 10, "decision_maker_access": 10,
}

def score_website(data):
    if not isinstance(data, dict):
        raise ValueError("website assessment must be an object")
    site_status = data.get("website_status", "unknown")
    if site_status not in ("verified", "no_site", "unknown"):
        raise ValueError("invalid website_status")
    checks = data.get("checks", {})
    commercial = data.get("commercial", {})
    if not isinstance(checks, dict) or not isinstance(commercial, dict):
        raise ValueError("checks and commercial must be objects")
    findings, problems = [], []
    for key, label in CHECKS.items():
        item = checks.get(key, {})
        if not isinstance(item, dict):
            raise ValueError("check must be an object: " + key)
        status = item.get("status", "unknown")
        if status not in ("problem", "pass", "unknown", "not_applicable"):
            raise ValueError("invalid check status: " + key)
        evidence = item.get("evidence")
        if status != "unknown" and (not isinstance(evidence, str) or not evidence.strip()):
            raise ValueError("evidence required: " + key)
        if site_status != "verified":
            status, evidence = "unknown", None
        findings.append({"id": key, "label": label, "status": status, "evidence": evidence})
        if status == "problem":
            problems.append(label)
    scores = []
    for key, weight in COMMERCIAL.items():
        item = commercial.get(key, {})
        if not isinstance(item, dict):
            raise ValueError("commercial factor must be an object: " + key)
        fraction = item.get("fraction")
        evidence = item.get("evidence")
        if fraction is not None:
            if type(fraction) not in (int, float) or fraction not in (0, 0.5, 1):
                raise ValueError("commercial fraction must be 0, 0.5, 1 or null")
            if not isinstance(evidence, str) or not evidence.strip():
                raise ValueError("commercial evidence required: " + key)
        scores.append({"id": key, "weight": weight, "points": None if fraction is None else weight * fraction, "evidence": evidence})
    known = sum(f["status"] in ("problem", "pass") for f in findings)
    commercial_score = sum(f["points"] or 0 for f in scores)
    commercial_coverage = sum(f["weight"] for f in scores if f["points"] is not None)
    deficiency = len(problems) if site_status == "verified" and known else None
    if site_status == "no_site":
        action = "new_site_review"
    elif site_status != "verified" or deficiency is None:
        action = "verify_website"
    elif deficiency >= 6 and commercial_score >= 75:
        action = "preview_candidate_review"
    elif deficiency >= 6:
        action = "commercial_qualification_required"
    elif known < 10:
        action = "complete_audit"
    elif deficiency:
        action = "targeted_fix_review"
    else:
        action = "other_solution_review"
    return {
        "schema_version": "1.0", "score_type": "wse_website_deficiency",
        "website_status": site_status, "deficiency_score": deficiency,
        "deficiency_max": 10, "checks_observed": known,
        "unknown_checks": sum(f["status"] == "unknown" for f in findings),
        "top_3_problems": problems[:3], "findings": findings,
        "commercial_score": commercial_score if commercial_coverage else None,
        "commercial_evidence_coverage": commercial_coverage,
        "commercial_findings": scores, "recommended_action": action,
        "approval_required": True,
        "limitations": ["Confirmed deficiencies only; unknown is not a pass.",
                        "Top problems follow rubric order, not measured impact.",
                        "Commercial score is a conservative heuristic, not purchase intent.",
                        "No automatic deployment or outreach."],
    }
