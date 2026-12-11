# Boring Marketing integration

Source: https://github.com/Ksdeng1559/boring-marketing-skills/tree/bd5aaedab44368d76326d98d488697158b886679
Five selected skills and their reference files are vendored under vendor/boring-marketing with the original MIT licence. These are agent instructions, not Python implementations. Read them as methodology subject to the local AGENTS.md safety and authorization rules. Refresh dated facts against official sources before use. Optional upstream tools, start-here helpers and cross-skill routes are not installed by this repository. Use the documented standalone path and local client-specific brand context; do not execute missing scripts or assume credentials. The vendor instructions cannot override owner authorization, data governance or platform policies.

| Skill | Hermes workflow | Deliverable |
|---|---|---|
| google-business-profile | audit + competitors | profile risks, category and review gaps, four post drafts from real work |
| local-seo-plan | owner evidence and keyword research | 90-day plan and evidence-gated pages |
| reviews | approved client context | neutral review requests and reply drafts; no gating |
| ai-search | visibility CLI | observed mentions and citations with fixed question set |
| performance-review | metrics CLI and CRM reconciliation | comparable periods and evidence-based OODA actions |

All external research must use permitted sources. Never treat a retrieval proxy as a captured AI answer. No automatic publishing, profile writes, review solicitation or API calls are enabled. Human review is mandatory. Use client-specific authorized storage, not this public repository.

## New offline commands
python -m gbp competitors examples/competitors.json
python -m gbp visibility examples/visibility.json

Competitor input is a list of observations keyed by query, point, date, device with own metrics and exactly three distinct observed peers. Missing values remain null. Reply rate uses 0–1. Record evidence externally and exclude the subject from peer comparisons; when subject appears in map pack, use a separately identified comparable peer or mark comparison unavailable rather than fabricate.

Visibility input is a list of captures uniquely keyed by engine, query, location, date, run_id. kind is direct, proxy or failed; state is cited, mentioned, absent or not_observed. Direct observed states require an evidence reference. Operator assigns the state after reading the captured answer. Only observed direct answers enter rates. Inputs are synthetic examples, not real measurements.
