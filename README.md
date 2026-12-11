# GMB Master Assistant v2.0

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

## Boring Marketing integration
Five vendored skills and references, with MIT notice, are described in [the integration guide](docs/BORING-INTEGRATION.md).

```sh
python -m gbp competitors examples/competitors.json
python -m gbp visibility examples/visibility.json
```

These offline commands summarize owner-supplied observations; they do not capture live search results.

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
