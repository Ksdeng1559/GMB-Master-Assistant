# GMB Master Assistant v1.0

Offline Google Business Profile (GBP) audit and action-planning CLI for managed local SEO. This is an independent tool, not affiliated with Google.

## Quick start
Python 3.11+, no third-party dependencies.

```sh
python -m gbp audit examples/profile.json
python -m gbp metrics examples/metrics.json
python -m gbp plan examples/profile.json
python -m unittest discover -s tests -v
```

Inputs are owner-supplied, authorized snapshots in the documented normalized format, NOT raw Google API responses. Examples are synthetic. JSON output goes to stdout; errors go to stderr. No external API calls or profile writes are implemented. Audit score is an internal completeness heuristic, not a Google ranking score.

## Hermes integration
See AGENTS.md and docs/JTBD.md. Invoke the CLI on a validated, authorized local input; route findings to the client-specific review queue. Never commit real client records or credentials.

## Website opportunity discovery
Use the [website opportunity playbook](docs/WEBSITE_OPPORTUNITIES.md) for two prospect sources: Google profiles without a useful website link and profiles already linking to a Lovable or Base44 site. The playbook covers how to verify the gap and choose between a new site, a targeted fix, linking an existing page, or skipping. Discovery runs outside this offline CLI; it does not change audit scoring.

For dated employer postings, see the [Job Bank hiring-signal guide](docs/JOBBANK_HIRING_SIGNALS.md). It is a manual research workflow, not an automated feed.

## Roadmap
1. Validate offline CLI and onboarding.
2. Obtain Google Business Profile API access and implement authorized OAuth and read-only adapters in the operator's own environment.
3. Verify current Google policies, data retention, permissions and applicable privacy obligations.
4. Introduce authenticated, specific human approval and scoped execution only if permitted. MCP wrapper must respect provider restrictions; never expose credentials or provide prohibited indirect access to Google APIs.
5. Add CRM attribution and performance reporting.

Official references:
- https://developers.google.com/my-business/content/prereqs
- https://developers.google.com/my-business/content/policies
- https://developers.google.com/my-business/reference/businessinformation/rest
- https://support.google.com/business/answer/3038177

See docs/DATA.md for normalized input and scoring limitations.

## Five-dimension audit dossier
Run `python -m gbp dossier examples/dossier.json --html > dossier.html` or omit `--html` for CRM-ready JSON. See [dossier scoring and evidence contract](docs/DOSSIER.md). Ratings cover Local SEO, AIO, GEO, technical SEO and GMB optimization.

## Prospect delivery HTML
Use `python -m gbp dossier SINGLE_PROSPECT.json --client-html > prospect-report.html`. The client report adapts the Open Design repository's `skills/data-report/SKILL.md` and `design-systems/dashboard/DESIGN.md`: five KPI cards, coverage meters, evidence table, current versus desired state, 30-day plan and consultation CTA. It is standalone HTML with inline CSS, no tracking or external scripts. No invented trends or scores; insufficient coverage displays Pending. Only one business per export; batch HTML is internal only. Review all evidence and contact details before sending. Noindex is not access control; use a private attachment or authenticated link, not public repository storage. The OpenSEO workspace found is specific to CommercialKonnect; Hermes must obtain authorized prospect-specific exports and map them to the documented evidence contract. No live API adapter or credentials are supplied.
