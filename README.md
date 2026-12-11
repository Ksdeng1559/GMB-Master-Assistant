# GMB Master Assistant v3.0

Local SEO, semantic search and AI Overview intelligence for Hermes and KlickSmartAI. Independent software, not affiliated with Google. Offline-first, read-only analysis; no ranking or lead guarantees.

## Architecture

Treg / Search Console / owner evidence (planned external adapters) -> normalized JSON -> GBP audit + competitor analysis + semantic clusters + AI visibility -> Boring Marketing workflows -> human approval -> Website Factory / Postiz / Atomic CRM (external) -> OODA.

## Quick start

Python 3.11+, standard library only.

```sh
git clone https://github.com/Ksdeng1559/GMB-Master-Assistant.git
cd GMB-Master-Assistant
git checkout feature/boring-marketing-v2
python -m unittest discover -s tests -v
python -m gbp audit examples/profile.json
python -m gbp plan examples/profile.json
python -m gbp competitors examples/competitors.json
python -m gbp clusters examples/clusters.json
python -m gbp visibility examples/visibility.json
python -m gbp metrics examples/metrics.json
```

All examples are synthetic. Commands consume local authorized normalized JSON, return JSON on stdout, and return exit 2 for invalid input. Keep real client records outside the public repository. No external requests or writes are made.

## Implemented versus planned

| Capability | Status |
|---|---|
| GBP audit and action plan | Offline implementation |
| Competitor comparison | Offline implementation |
| Semantic clustering | Offline cosine similarity, intent/market gates and optional SERP overlap |
| Opportunity scoring | Offline supplied evidence-linked judgments, incomplete scores null |
| AI visibility | Offline observed-answer aggregation; proxies excluded |
| Performance reporting | Offline comparison |
| Boring Marketing skills | Five vendored instruction sets and references |
| Treg / GBP OAuth / GSC / Ollama | Planned external adapters; not connected |
| Automated page mapping, content publication, CRM, MCP | Planned, not implemented |

## Semantic search workflow

Collect customer questions, group by meaning and intent, validate operational capability and map to existing pages before creating new ones. Generate embeddings externally with one model/version (e.g. Ollama nomic-embed-text). Provide vectors and optional SERP URLs to the clusters command. The algorithm is deterministic greedy complete-link clustering. The score is an internal priority heuristic, not a Google ranking score. Publication requires human review.

Weights: commercial 25, evidence 20, competition 15, demand 15, AIO opportunity 15, local relevance 10. Missing dimensions yield no score. See [semantic contracts](docs/SEMANTIC-CLUSTERS.md).

## Hermes operation

Read [AGENTS.md](AGENTS.md), [GBP JTBD](docs/JTBD.md), [data contract](docs/DATA.md), [semantic JTBD](docs/SEMANTIC-CLUSTERS.md), and [Boring Marketing integration](docs/BORING-INTEGRATION.md). Establish baseline, approve KPIs, execute jobs, measure outcomes, review OODA weekly.

## Governance and licence

No automated publishing, profile edits, fabricated reviews or addresses. Google API access and permitted provider use must be validated before integration. Vendored Boring Marketing material retains its [MIT licence](vendor/boring-marketing/LICENSE). Other repository code has no separately declared licence here.

Official references:
- https://developers.google.com/my-business/content/prereqs
- https://developers.google.com/my-business/content/policies
- https://developers.google.com/search/docs/appearance/ai-features
- https://support.google.com/business/answer/3038177

## Master audit 2.1
Use `python -m gbp master-audit input.json` for five evidence-gated scores. See [Master Audit](docs/MASTER_AUDIT.md) and [three-score inputs](docs/THREE_SCORE.md).
