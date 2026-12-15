"""Build the whole site into dist/, ready for Cloudflare Pages.

Usage (from the project folder):
    python3 -m audit_site.build            # normal build
    python3 -m audit_site.build --debug    # also log each file written

Business purpose: one command turns the prospect data files into the pages a
prospect sees. Re-run it after adding or editing a data/*.json file.
It writes files only into dist/ and never contacts any outside service.
"""
import argparse
import logging
import shutil
import sys
from pathlib import Path

from .model import DataError, load_brand, load_prospects
from .pages import render_request_page, render_result_pages
from .report import render_report

log = logging.getLogger("audit_site.build")
ROOT = Path(__file__).resolve().parent.parent

# Response headers Cloudflare Pages adds to every page:
# keep everything out of search engines, block framing, and allow only our
# own stylesheet (the pages run no scripts at all).
HEADERS = """/*
  X-Robots-Tag: noindex, nofollow
  Referrer-Policy: no-referrer
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Content-Security-Policy: default-src 'none'; style-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
  Cache-Control: no-store
"""
ROBOTS = "User-agent: *\nDisallow: /\n"


def write(out_dir, name, text):
    """Write one file into dist/ and log it."""
    path = out_dir / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    log.debug("wrote %s (%d bytes)", path.relative_to(out_dir), len(text.encode("utf-8")))


def build(root=ROOT, out_dir=None):
    """Build every page. Returns {business name: page file} for the run summary."""
    root = Path(root)
    out_dir = Path(out_dir or root / "dist")
    brand = load_brand(root / "brand.json")
    prospects = load_prospects(root / "data")

    # Start clean so a removed prospect's page can't linger in dist/.
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    links = {}
    for p in prospects:
        write(out_dir, p["filename"], render_report(p, brand))
        links[p["name"]] = p["filename"]

    sample = next((p["filename"] for p in prospects if p["sample"]), None)
    write(out_dir, "index.html", render_request_page(brand, sample))
    for name, html in render_result_pages(brand).items():
        write(out_dir, name, html)

    # One shared stylesheet for every page (change the look in one place).
    write(out_dir, "assets/audit.css", (root / "static" / "audit.css").read_text(encoding="utf-8"))
    write(out_dir, "_headers", HEADERS)
    write(out_dir, "robots.txt", ROBOTS)
    log.info("built %d audit page(s) into %s", len(prospects), out_dir)
    return links


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the KlickSmartAI audit site into dist/")
    parser.add_argument("--debug", action="store_true", help="log every file written")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO,
                        format="%(levelname)s %(name)s: %(message)s")
    try:
        links = build()
    except (DataError, OSError, ValueError) as exc:
        log.error("build stopped: %s", exc)
        return 2
    for name, page in links.items():
        print(f"{name}: /{page}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
