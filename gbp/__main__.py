import argparse
import json
import sys
from pathlib import Path
from .audit import audit, plan
from .metrics import compare
from .opportunities import detect_opportunities
from .pitch import generate_pitch
from .dossier import dossier, render_html
from .client_report import render_client


def main():
    parser = argparse.ArgumentParser(description="Offline GBP assistant; no live writes")
    parser.add_argument("command", choices=["audit", "plan", "metrics", "opportunities", "pitch", "dossier"])
    parser.add_argument("input", type=Path)
    parser.add_argument("--hiring-notes", default="", help="Free-text hiring signals from Job Bank / Indeed (manual)")
    parser.add_argument('--html', action='store_true', help='Render dossier as HTML')
    parser.add_argument('--client-html', action='store_true', help='Render a single prospect report')
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if (args.html or args.client_html) and args.command != "dossier":
            raise ValueError("--html requires dossier")
        if args.command == "dossier":
            result = dossier(data)
        elif args.command in ("opportunities", "pitch"):
            audit_result = audit(data)
            opps = detect_opportunities(data, audit_result["findings"], args.hiring_notes)
            result = generate_pitch(opps) if args.command == "pitch" else opps
        else:
            result = {"audit": audit, "plan": plan, "metrics": compare}[args.command](data)
        print(render_client(result) if args.client_html else render_html(result) if args.html else json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
