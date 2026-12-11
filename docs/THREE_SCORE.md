# Three-score audit v2.0

Run `python -m gbp three-score input.json`. Existing audit, plan and metrics commands remain unchanged.

Input object:
- gbp_verified: operator attestation; gbp_url: exact verified HTTPS Maps URL; gbp_verified_at: date; profile: normalized legacy profile per DATA.md.
- website_observations: mobile, performance, technical_seo, service_content, conversion (20 points each; 0 poor, 5 strong).
- opportunity_observations: gbp_gap (15), reputation_gap (15), website_gap (25), visibility_gap (20), economics (15), conversion_gap (10). 0 = no addressable opportunity, 5 = strong evidenced opportunity.
- Each observation: rating (integer 0–5), evidence (specific finding), source (reference), observed_at (date). Omit unknowns; do not invent observations.

Outputs: GBP health (legacy completeness heuristic), website health, sales opportunity, weighted coverage, evidence and priority A >=80, B >=60, C >=40, D below 40, hold if missing evidence or GBP verification. All scores internal, not Google ranking metrics. Full score requires complete evidence. A/B require human review before outreach. No live profile verification or external writes.

Website Factory/CRM handoff: preserve historical scores; store three scores independently with rubric version, evidence coverage, audit time, next action, recommended offer, estimated contract value and MRR. Actual pricing requires approval. Do not commit private records to this public repo. Supabase and Atomic CRM adapters are not implemented in this change.

Next 30 Day Sprint: process the 20 prospects using authorized snapshots before sorting by opportunity; never substitute historical dossier scores for this rubric.
