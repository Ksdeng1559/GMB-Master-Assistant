import argparse
import json
import sys
from pathlib import Path
from .site_audit import audit_site
from .audit import audit, plan
from .metrics import compare
from .opportunities import detect_opportunities
from .pitch import generate_pitch


def main():
    parser = argparse.ArgumentParser(description="Offline GBP assistant; no live writes")
    parser.add_argument("command", choices=["audit", "plan", "metrics", "opportunities", "pitch", "site-audit"])
    parser.add_argument("input", help="Snapshot path or a homepage URL for site-audit --live")
    parser.add_argument("--hiring-notes", default="", help="Free-text hiring signals from Job Bank / Indeed (manual)")
    parser.add_argument("--live", action="store_true", help="Fetch selected authorized site-audit URLs")
    args = parser.parse_args()
    if args.live and args.command != "site-audit":
        parser.error("--live requires site-audit")
    try:
        if args.live and args.input.startswith(("https://", "http://")):
            data = {"pages": [{"url": args.input}]}
        else:
            data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if args.command == "site-audit":
            result = audit_site(data, live=args.live)
        elif args.command in ("opportunities", "pitch"):
            audit_result = audit(data)
            opps = detect_opportunities(data, audit_result["findings"], args.hiring_notes)
            result = generate_pitch(opps) if args.command == "pitch" else opps
        else:
            result = {"audit": audit, "plan": plan, "metrics": compare}[args.command](data)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
