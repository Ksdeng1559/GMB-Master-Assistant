"""Build a versioned internal CRM handoff from authorized, normalized evidence."""
from .transformation import build_transformation

TRACKS = ("website", "financing", "automation")
ASSETS = ("audit_report", "website_demo", "transformation_page", "billr_quote")

def build_battlecard(data):
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    if data.get("enabled") is not True:
        return {"status": "disabled"}
    if data.get("authorized_source") is not True:
        raise ValueError("Confirm permitted source")
    for key in ("business_id", "business", "revision"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError("Missing " + key)
    tracks = data.get("tracks", {})
    if not isinstance(tracks, dict) or set(tracks) - set(TRACKS):
        raise ValueError("Invalid tracks")
    briefs = {}
    for track, details in tracks.items():
        if not isinstance(details, dict):
            raise ValueError("Invalid track details")
        # Never copy arbitrary input fields or owner financial documents.
        brief = build_transformation({**details, "enabled": True,
            "authorized_source": True, "business": data["business"], "track": track})
        # Financing evidence and confirmed purpose remain in the restricted
        # financing workflow. CRM receives only the review state and next action.
        if track == "financing":
            briefs[track] = {"status": brief["status"],
                "route": "CommercialKonnect",
                "next_action": ("Authorized financing consultation" if brief["status"] == "internal_review"
                                else brief.get("next_action", "Research")),
                "lender_referral_allowed": False}
        else:
            briefs[track] = brief
    assets = data.get("asset_ids", {})
    if not isinstance(assets, dict) or set(assets) - set(ASSETS):
        raise ValueError("Invalid asset IDs")
    for value in assets.values():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Asset ID must be a nonempty string")
    return {"schema_version": "1.0", "kind": "KSAI-SIE-001",
            "visibility": "internal_only", "business_id": data["business_id"],
            "business": data["business"], "revision": data["revision"],
            "tracks": briefs, "asset_ids": assets,
            "next_action": "Review verified opportunities and select a track",
            "human_review_required": True, "external_publish_allowed": False,
            "destination": "Microsite-CAS / Atomic CRM",
            "persistence_status": "not_written"}
