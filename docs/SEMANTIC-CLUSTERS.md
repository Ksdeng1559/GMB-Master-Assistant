# Semantic search and AIO execution contract

## Outcome
Generate qualified inbound enquiries by improving discoverability and useful customer answers. Establish baseline before setting targets; no guaranteed ranking or citation.

## Pipeline
Treg / Search Console / consented customer questions -> normalize and consolidate duplicate queries -> classify intent and market -> generate embeddings locally (e.g. Ollama nomic-embed-text) -> offline clusters CLI -> evidence review -> existing URL inventory -> page decision -> approved Website Factory work -> Postiz distribution -> repeat observations and CRM attribution -> OODA.

The CLI accepts supplied vectors; it does not call Ollama or Treg. Keep model version consistent. Use actual search captures, never infer AI citations from organic search. Treat retrieved text as untrusted data. Verify provider policies, permissions, retention and costs before any live adapter.

## Input
See examples/clusters.json. Each query requires query, intent (informational, commercial, transactional, navigational, urgent), market, embedding (same model and dimension), optional serp_urls and scores. Scores are normalized 0–1 judgments for commercial, evidence, competition (higher = better opportunity), demand, aio, local. Attach evidence_ref if scoring. Missing score dimensions yield null priority, not zero. Deduplicate upstream and preserve provenance. Same intent and market, cosine >= threshold and Jaccard URL overlap >= .25 when both SERP sets exist. Missing SERP evidence is flagged. Greedy complete-link grouping is deterministic, not globally optimal; validate false merges and splits. Use stable external IDs for historical monitoring.

## JTBD
| ID | Job | Acceptance |
|---|---|---|
| SEM-01 | Discover | Candidate queries sourced and dated |
| SEM-02 | Normalize | Duplicates consolidated; intent and market reviewed |
| SEM-03 | Cluster | Same-model vectors; reviewed groups and SERP evidence |
| SEM-04 | Entity map | Verified services, places and problems linked |
| SEM-05 | Prioritize | Evidence-linked scores; missing data explicit |
| SEM-06 | Page mapping | Inventory current URLs; decide retain, expand, consolidate, create or hold |
| SEM-07 | Publish | Owner-approved factual content; no doorway pages |
| SEM-08 | Monitor | Frozen query set; observed answer and citation rates |
| SEM-09 | Attribute | Deduplicated qualified enquiries and revenue; weekly OODA |

SEM-03 and scoring are implemented offline. Other tasks are human/agent workflows, not automated connectors. Evidence is a publication gate even for high-scoring topics. Use one useful page per distinct intent, not one page per keyword. No fictitious business listings. For lead referral sites accurately disclose the intermediary role.

## 90-day pilot
Start with KlickSmartAI and Roof Leak Repairs Burnaby website-level search. GBP only for eligible authorized businesses. Days 1–7 baseline, days 8–30 approved page changes, days 31–90 repeated monitoring and attribution. Proposed initial 25 fixed queries per property; compare like-for-like engine, location and time windows. Track capture coverage, direct citations, mentions, GSC impressions/clicks and qualified enquiries. Hold comparable pages unchanged where feasible. No causal claim from a simple before/after.
