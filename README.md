# GMB Master Assistant v1.0

Offline Google Business Profile (GBP) audit and action-planning CLI for managed local SEO. This is an independent tool, not affiliated with Google.

## Quick start
Python 3.11+, no third-party dependencies.

```sh
python -m gbp audit examples/profile.json
python -m gbp metrics examples/metrics.json
python -m gbp plan examples/profile.json
python -m gbp opportunities examples/profile.json --marketing-notes "Hiring a freelance UGC creator for Meta Ads and Reels"
python -m gbp pitch examples/profile.json --marketing-notes "Seeking contract short-form video production"
python -m gbp video-ads examples/profile.json --video-ads examples/video-ads.example.json
python -m unittest discover -s tests -v
```

Inputs are owner-supplied, authorized snapshots in the documented normalized format, NOT raw Google API responses. Examples are synthetic. JSON output goes to stdout; errors go to stderr. No external API calls or profile writes are implemented. Audit score is an internal completeness heuristic, not a Google ranking score.

## Hermes integration
See AGENTS.md and docs/JTBD.md. Invoke the CLI on a validated, authorized local input; route findings to the client-specific review queue. Never commit real client records or credentials.

## Website opportunity discovery
Use the [website opportunity playbook](docs/WEBSITE_OPPORTUNITIES.md) for two prospect sources: Google profiles without a useful website link and profiles already linking to a Lovable or Base44 site. The playbook covers how to verify the gap and choose between a new site, a targeted fix, linking an existing page, or skipping. Discovery runs outside this offline CLI; it does not change audit scoring.

For dated employer postings, see the [Job Bank hiring-signal guide](docs/JOBBANK_HIRING_SIGNALS.md). For Meta Ads, UGC, POV, and short-form creative demand, use the [Meta video hiring-signal guide](docs/META_VIDEO_HIRING_SIGNALS.md). Both are manual evidence workflows, not automated feeds. The offline detector scores operator-supplied notes and always requires original-source verification.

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

## Active Meta advertiser discovery
For each prospect, use the [active advertiser discovery workflow](docs/META_ADVERTISER_DISCOVERY.md). Run `python -m gbp meta-ads examples/profile.json`, execute the emitted research_plan via connected Hermoso AI search_meta_ads (quote and approve credits first), or use the manual Meta Ad Library fallback; verify identity and active ads, and prioritize confirmed advertisers for story-ad review. Unknown is not inactive; never infer spend or results. Keep evidence private.

Cash-sprint defaults and the host execution contract are in the advertiser discovery guide. The offline CLI never calls MCP itself. Use returned ad samples for creative teardown and route verified prospects to the authorized CRM review queue; no automatic outreach.

## Video advertising audit
Audit the video creatives a prospect already runs with the [video advertising audit](docs/VIDEO_AD_AUDIT.md). Run `python -m gbp video-ads examples/profile.json --video-ads /private/evidence.json`; the CLI emits the Hermoso `search_meta_ads` request plan (mediaType VIDEO, separate cost quote) and scores an operator-supplied sample on hook, duration, vertical cut, captions, call to action, offer, customer proof and freshness. Identity must be verified before any creative finding. Public creatives never reveal spend, ROAS or conversions, and a sample is not the account.

The audit is part of the advertiser workflow, not a separate errand: `python -m gbp meta-ads examples/profile.json --video-ads /private/evidence.json` returns the advertiser track and the scored `video_ad_audit` from one pull, and the same `--video-ads` flag adds it to `opportunities` and `pitch`.
