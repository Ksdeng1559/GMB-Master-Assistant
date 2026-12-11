import argparse
import json
import sys
from pathlib import Path
from .audit import audit, plan
from .metrics import compare
from .visibility import summarize
from .competitors import compare_competitors
from .semantic import cluster

def main():
    parser = argparse.ArgumentParser(description="Offline GBP assistant; no live writes")
    parser.add_argument("command", choices=["audit","plan","metrics","visibility","competitors","clusters"])
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        result = {"audit":audit,"plan":plan,"metrics":compare,"visibility":summarize,"competitors":compare_competitors,"clusters":cluster}[args.command](data)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
