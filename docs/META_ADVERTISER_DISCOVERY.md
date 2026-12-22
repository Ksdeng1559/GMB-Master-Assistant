# Active Meta advertiser discovery

For each authorized or publicly known GMB prospect, run:
```sh
python -m gbp meta-ads examples/profile.json
python -m gbp opportunities examples/profile.json --meta-evidence /private/evidence.json
```
Open the returned Canadian Meta Ad Library search URL. Match the advertiser page to the business website, location and name; use page-specific results where possible. Treg.to may supplement the review when an authorized operator has access. Do not automate scraping or infer ad spend, ROAS or poor performance from public creatives. Record exact source URL, checked timestamp, verified page ID, active ad count (null if unavailable), identity verification and status in private storage. Example synthetic evidence:
```json
{"status":"active","active_ad_count":3,"source":"https://www.facebook.com/ads/library/","checked_at":"2026-12-21T18:00:00-08:00","page_id":"synthetic-example","identity_verified":true}
```
Statuses: active = verified live ads; none_found = no active ads observed for verified page at time of check, not proof of non-advertising; unknown = unavailable, ambiguous, or unverified. Recheck before outreach. Prioritize active advertisers for creative review; examine format, hooks, offers, CTAs and story opportunities without claiming performance. Start with roofing/HVAC; suggest a paid story-video pilot where appropriate. Route to private CRM with evidence and human review. Do not contact automatically or commit real prospects. This is an offline workflow with direct search links, not a live API integration.
