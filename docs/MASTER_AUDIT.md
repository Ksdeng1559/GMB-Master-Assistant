# Master Audit 2.1
Run python -m gbp master-audit input.json. Retains all legacy commands including three-score, competitor comparison, semantic clusters and observed AI visibility. See THREE_SCORE.md and BORING-INTEGRATION.md for base inputs. All data is supplied by an authorized operator; no live collection or CRM writes.

Additional inputs:
- local_observations: list of channel (maps or organic), query, point, date, device, run_id, kind (direct/proxy/failed), state (present/absent/not_observed), evidence_ref. Use Maps top three and organic top ten, fixed unbranded service-city queries and comparable search contexts. 50 points each channel times observed presence rate.
- captures: existing visibility format, engine IDs chatgpt, google_ai_overviews, perplexity, gemini. Each platform contributes 10 × observed mention-or-citation rate and 5 × observed citation rate. No AI answer, failed or proxy retrieval excluded. Preserve exact query set, location, date and sample sizes; repeated runs recommended.
- aio_readiness: entity, content, accessibility rated 0–5 with evidence/source/observed_at as in THREE_SCORE.md. Weights 15/15/10 respectively. Composite = 40 mention + 20 citation + 40 readiness. This is a KlickSmartAI heuristic; not Google's or Boring Marketer's official score. Citation points deliberately reward cited appearances in addition to mentions. Separate detailed subchecks (direct vs third-party citation, schema, crawler checks) remain analyst evidence, not separately automated.
- competitor_observations: existing competitors input rows.

Full scores require all components observed, not merely submitted. Coverage is weighted component coverage, not statistical confidence. A single observation can satisfy a component; use a consistent multi-query repeated panel before commercial interpretation. Human verification, relevance, service economics and permission remain mandatory. GBP completeness is not a ranking or reputation score. Opportunity rubric unchanged; AI results inform service recommendations but do not automatically inflate it. Hold incomplete five-score audits; retain existing three-score command for partial research. Do not replace historical scores.

CRM: export JSON to authorized storage only; Supabase/Atomic CRM adapters and live collection remain follow-up work. Never commit real client data to public repository.
