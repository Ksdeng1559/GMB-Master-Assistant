import argparse
import json
import sys
from pathlib import Path
from .audit import audit, plan
from .metrics import compare
from .opportunities import detect_opportunities
from .pitch import generate_pitch
from .meta_ads import advertiser_search
from .video_ads import audit_video_ads, video_ad_plan


def _has_name(data):
    """A blank or absent name cannot identify an advertiser, so skip that track."""
    return isinstance(data, dict) and isinstance(data.get("name"), str) and bool(data["name"].strip())


def main():
    parser = argparse.ArgumentParser(description="Offline GBP assistant; no live writes")
    parser.add_argument(
        "command",
        choices=["audit", "plan", "metrics", "opportunities", "pitch", "meta-ads", "video-ads"],
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--hiring-notes", default="", help="Manually supplied hiring evidence from a permitted source")
    parser.add_argument(
        "--marketing-notes",
        default="",
        help="Manually supplied Meta Ads, UGC, POV, or short-form video evidence",
    )
    parser.add_argument("--meta-evidence", type=Path, help="Verified advertiser evidence JSON")
    parser.add_argument(
        "--video-ads",
        type=Path,
        help="Verified video creative observations JSON (see docs/VIDEO_AD_AUDIT.md)",
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("input must be a JSON object")
        evidence = json.loads(args.meta_evidence.read_text(encoding="utf-8")) if args.meta_evidence else None
        video = json.loads(args.video_ads.read_text(encoding="utf-8")) if args.video_ads else None
        if args.command == "meta-ads":
            result = advertiser_search(data, evidence)
            if video is not None and _has_name(data):
                result["video_ad_audit"] = audit_video_ads(data, video)
        elif args.command == "video-ads":
            result = {"research_plan": video_ad_plan(data)}
            if video is not None:
                result["video_ad_audit"] = audit_video_ads(data, video)
        elif args.command in ("opportunities", "pitch"):
            audit_result = audit(data)
            opps = detect_opportunities(
                data,
                audit_result["findings"],
                hiring_notes=args.hiring_notes,
                marketing_notes=args.marketing_notes,
            )
            result = generate_pitch(opps) if args.command == "pitch" else opps
            result["meta_advertiser_track"] = advertiser_search(data, evidence) if _has_name(data) else None
            result["video_ad_audit"] = audit_video_ads(data, video) if (video is not None and _has_name(data)) else None
        else:
            result = {"audit": audit, "plan": plan, "metrics": compare}[args.command](data)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
