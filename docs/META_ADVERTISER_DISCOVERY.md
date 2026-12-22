# Active Meta advertiser discovery

For each authorized or publicly known GMB prospect, run:
```sh
python -m gbp meta-ads examples/profile.json
python -m gbp meta-ads examples/profile.json --video-ads /private/video-evidence.json
python -m gbp video-ads examples/profile.json --video-ads /private/video-evidence.json
python -m gbp opportunities examples/profile.json --meta-evidence /private/evidence.json --video-ads /private/video-evidence.json
```
Open the returned Canadian Meta Ad Library search URL. Match the advertiser page to the business website, location and name; use page-specific results where possible. Treg.to may supplement the review when an authorized operator has access. Do not automate scraping or infer ad spend, ROAS or poor performance from public creatives. Record exact source URL, checked timestamp, verified page ID, active ad count (null if unavailable), identity verification and status in private storage. Example synthetic evidence:
```json
{"status":"active","active_ad_count":3,"source":"https://www.facebook.com/ads/library/","checked_at":"2026-12-21T18:00:00-08:00","page_id":"synthetic-example","identity_verified":true}
```
Statuses: active = verified live ads; none_found = no active ads observed for verified page at time of check, not proof of non-advertising; unknown = unavailable, ambiguous, or unverified. Recheck before outreach. Prioritize active advertisers for creative review; examine format, hooks, offers, CTAs and story opportunities without claiming performance. Start with roofing/HVAC; suggest a paid story-video pilot where appropriate. Route to private CRM with evidence and human review. Do not contact automatically or commit real prospects. The CLI remains offline; the connected agent host can execute the following live research workflow.

## Primary live provider: Hermoso AI MCP (agent-host execution)

Default cash-sprint mode: Greater Vancouver; roofing, HVAC, plumbing; up to 30 unique businesses per batch, subject to approved credit budget. Deduplicate by business domain and verified page ID. Use only permitted public business details.

1. Run the CLI to generate research_plan. Resolve the connected Hermoso account in the agent host; discover the current search_meta_ads tool schema. Never commit account IDs or credentials.
2. Call search_meta_ads with quote_arguments plus the selected account selector (get_cost=true). Obtain approval for the budget before paid calls; stop if quoted costs are unavailable or exceed remaining authorization. No implicit spending from a batch size. Quotes are not price guarantees.
3. Call search_meta_ads with search_arguments plus the account selector, status=ACTIVE, country=CA, mediaType=ALL, and stable per-request idempotency_key when supported. Prefer known pageId for ambiguous identity, instead of companyName; do not repeat chargeable calls without authorization. Reuse fresh evidence from private storage.
4. Verify returned advertiser identity against domain, Facebook page and municipality; verify Canadian coverage, current status and source URLs. If identity, coverage, or status is unclear, mark unknown. A limited result count is a sample, not total active ad count; store total as null unless explicitly reported. Empty results alone are not evidence of non-advertising.
5. Normalize verified evidence into the existing --meta-evidence JSON contract. Include observed_ad_count and sampled source URLs in private CRM notes, not in public repository. If a verified page ID is missing, use manual verification before marking active.
6. Normalise the returned creatives into the [video advertising audit](VIDEO_AD_AUDIT.md) evidence record and run the offline audit on them, in the same session as the pull: `python -m gbp meta-ads <profile.json> --video-ads <private-video-evidence.json>` returns the advertiser track and, when the record is verified, a `video_ad_audit` with a score, a grade and a route. Request `mediaType: VIDEO` for that pull; if the tool rejects it, request `ALL` and keep only the video samples, and record which request was used. The audit scores hook, duration, vertical cut, captions, call to action, offer, customer proof and freshness, and caps the grade at `thin` below three creatives. For selected prospects, call competitor_teardown with competitor name/domain and the existing raw ads array rather than triggering another pull; check costs before any paid teardown. A missing format or hook in a sample is a hypothesis, not proof of an account-wide gap. Never infer spend, conversion or ROAS.
7. Route verified active advertisers to priority_story_ad_review, then narrow it with the video grade: `creative_scale_review` (strong creative coverage — refresh, keep the winning concept), `creative_refresh_review` (partial or thin), `video_ad_gap_review` (absent, or no video observed at all). Prepare the PSSO concept with sourced statistics only. Proposed offer: CAD 300 paid pilot or CAD 750 campaign package. Output business, category, municipality, website, verified page, status, checked_at, sample count, total count if known, evidence links, creative hypothesis, next action, and approved business contact channel. Send to authorized Atomic CRM/Mission Control review queue only if connected; otherwise produce private JSON for review. No automatic outreach.
8. If MCP is unavailable, budget exhausted, or match ambiguous, use manual Meta Ad Library search. Treg.to is supplementary, subject to access and budget.

The Python CLI generates a structured MCP request plan and classifies evidence; it does not authenticate to or invoke the MCP server. A connected agent host executes the live calls. No live calls or credit spend occur in CLI or CI.
