# Five-dimension dossier v2

Run `python -m gbp dossier examples/dossier.json` for JSON or append `--html > dossier.html` for a private, noindex HTML report. No live external requests are made.

Input: businesses array; each record has name, optional legacy_website_score and legacy_gbp_score, and evidence object keyed by local_seo, aio, geo, technical_seo, gmb_optimization. Each check uses status (pass, partial, fail, unknown, not_applicable), evidence (required unless unknown), optional source and observed_at. See gbp/dossier.py for exact check IDs and weights. Use not_applicable only with a documented reason. Never convert unavailable fields into failures.

Scores: weighted pass=1, partial=0.5, fail=0 over assessed weight; coverage is assessed weight divided by applicable weight. Below 70% coverage, rating is unverified even if observed score is high. At sufficient coverage: 85+ strong, 70–84 adequate, 50–69 needs work, below 50 critical. These are proprietary readiness scores, not Google rankings. Preserve legacy scores separately.

## Hermes collection
- Local SEO: verify NAP, service areas and service content; collect permitted citation and geo-grid results.
- AIO: inspect indexability, useful answer content and original evidence; sample relevant Google AI Overview queries with date, locale, query and citation result.
- GEO: inspect entity consistency, external sources and citation-ready content; sample ChatGPT Search, Gemini or Perplexity using authorized tools. Record engine, query, date, region, mention and citation separately. Absence of an AI answer is not a failed citation test. Use unknown if no usable observations.
- Technical SEO: record destination HTTP/DNS, crawlability, sampled broken links, metadata, headings, relevant structured data, mobile performance and accessibility. No schema or map embed alone proves poor rankings.
- GMB: use permitted profile snapshot; verify actual website destination and location eligibility, not merely URL scheme. Unavailable hours, photos, descriptions and services remain unknown.

OpenSEO is an optional upstream evidence provider, not an installed adapter. No paid calls without authorization. Human review before CRM publication or outreach; no client records in public repository. Re-run with comparable queries and scope after remediation.

The renderer outputs the five ratings and evidence for every business. Existing audit, plan, metrics, opportunities and pitch commands remain compatible. Export normalized dossier JSON to the authorized CRM externally; no CRM writes are implemented.

## Prospect delivery HTML
Use `python -m gbp dossier SINGLE_PROSPECT.json --client-html > prospect-report.html`. The client report adapts the Open Design repository's `skills/data-report/SKILL.md` and `design-systems/dashboard/DESIGN.md`: five KPI cards, coverage meters, evidence table, current versus desired state, 30-day plan and consultation CTA. It is standalone HTML with inline CSS, no tracking or external scripts. No invented trends or scores; insufficient coverage displays Pending. Only one business per export; batch HTML is internal only. Review all evidence and contact details before sending. Noindex is not access control; use a private attachment or authenticated link, not public repository storage. The OpenSEO workspace found is specific to CommercialKonnect; Hermes must obtain authorized prospect-specific exports and map them to the documented evidence contract. No live API adapter or credentials are supplied.
