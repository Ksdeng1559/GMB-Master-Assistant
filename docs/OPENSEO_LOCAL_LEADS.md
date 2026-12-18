# V3 proposal: OpenSEO local demand and commercial opportunity intelligence

OpenSEO is an optional external read-only research provider, not a dependency of the offline CLI. Hermes must verify available MCP tools, permissions, retention rules and actual credit cost before invoking them. No credentials or real prospect data in this public repository. No scraping Google Maps. No live integration is implemented by this PR.

## Workflow
1. Discover local businesses and commercial keywords via permitted sources; deduplicate by stable business ID and verified domain.
2. Screen reputation and demand; check GBP, technical SEO, legitimate service area, conversion and competitors. Run paid rank grids and AI visibility samples only on shortlisted prospects with approved credit limits. Record keyword, geography, date, methodology and source; AI responses vary.
3. Normalize evidence into the CLI contract below. Keep existing audit health, financing and hiring tracks independent. Unknown is not a deficiency.
4. Human reviews evidence and selects Billr service; confirm need and lawful outreach basis (including CASL where applicable). No automatic contact.
5. Route approved records to authorized Atomic CRM/Supabase integration outside this CLI; deduplicate and track quote, acceptance, cash collected, qualified inquiries, appointments and attributable revenue.
6. For consumer microsites, separately evaluate demand, competition, conversion, lead value and cost; never promise ranking or revenue. Avoid fake locations or doorway pages.

## Signals
High reputation/low visibility; poor website; verified AI-built site with SEO gap (technology detection separate); missing booking or after-hours handling; competitor keyword gap; sampled AI invisibility; geographic rank gap; underserved commercial demand.

## Input and scoring
Run python -m gbp local-leads path/to/normalized.json. Input object: enabled (default false), authorized_source (explicit true), evidence (object keyed by metric). Each metric has fraction 0..1, source (nonempty evidence reference), observed_at (timezone-aware ISO timestamp within 30 days). Omit unknown metrics. Fractions are human-reviewed normalized opportunity assessments, not native OpenSEO metrics. For reputation and demand higher means stronger commercial potential; for gaps higher means larger verified deficiency. Zero means verified absence of opportunity, not missing evidence. Score weights: reputation 15, demand 20, maps_gap 15, website_gap 15, conversion_gap 15, competitor_gap 10, aio_gap 10. Unknown metrics yield bounds rather than a definitive score; research before assigning priority. Complete scores: 80+ call review, 65+ email review, 50+ nurture review, otherwise deprioritize. No outreach is executed. AIO can be omitted; bounds remain visible.

## Operating targets (proposed)
Daily: discover 50, screen 30, preliminary audit 20, detailed audit 5–10, prepare 10 outreach candidates and 5 priority calls; review credit usage and actual conversion weekly. For the 30-day sprint prioritize paid remediation over speculative organic rankings.

## Follow-up integration
Validate actual OpenSEO MCP tool schemas and licensed usage, implement adapter and budget controls, add evidence links and stable IDs to CRM mapping, test against authorized live samples, establish baseline and monitor results. Provider reference: https://openseo.so/
