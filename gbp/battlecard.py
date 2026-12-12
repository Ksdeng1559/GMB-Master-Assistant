"""Build a versioned internal CRM handoff from authorized, normalized evidence."""
from .transformation import build_transformation

from datetime import datetime

def _consultation(data, restricted=False):
    if not isinstance(data, dict):
        raise ValueError("Invalid consultation")
    stages = data.get("closer", {})
    if not isinstance(stages, dict) or set(stages) - set("CLOSER"):
        raise ValueError("Invalid CLOSER stages")
    closer = {key: stages.get(key, "pending") for key in "CLOSER"}
    if any(v not in ("pending","discussed","confirmed","not_applicable") for v in closer.values()):
        raise ValueError("Invalid CLOSER status")
    meeting = data.get("bamfam", {})
    if not isinstance(meeting, dict):
        raise ValueError("Invalid BAMFAM record")
    status = meeting.get("status", "pending")
    if status not in ("pending","agreed","follow_up","declined","closed"):
        raise ValueError("Invalid BAMFAM status")
    result = {"status": status}
    if status == "agreed":
        if meeting.get("mutual_agreement") is not True:
            raise ValueError("Meeting requires mutual agreement")
        for key in ("scheduled_at","objective","owner"):
            if not isinstance(meeting.get(key), str) or not meeting[key].strip():
                raise ValueError("Missing meeting " + key)
        date = datetime.fromisoformat(meeting["scheduled_at"])
        if date.tzinfo is None:
            raise ValueError("Meeting requires timezone")
        if not restricted:
            result.update({k:meeting[k] for k in ("scheduled_at","objective","owner")})
            result["mutual_agreement"] = True
    return {"closer": closer, "bamfam": result}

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
        briefs[track]["consultation"] = _consultation(details.get("consultation", {}), restricted=(track == "financing"))
    assets = data.get("asset_ids", {})
    if not isinstance(assets, dict) or set(assets) - set(ASSETS):
        raise ValueError("Invalid asset IDs")
    for value in assets.values():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Asset ID must be a nonempty string")
    return {"schema_version": "1.1", "kind": "KSAI-SIE-001",
            "visibility": "internal_only", "business_id": data["business_id"],
            "business": data["business"], "revision": data["revision"],
            "tracks": briefs, "asset_ids": assets,
            "next_action": "Review verified opportunities and select a track",
            "human_review_required": True, "external_publish_allowed": False,
            "destination": "Microsite-CAS / Atomic CRM",
            "persistence_status": "not_written"}
