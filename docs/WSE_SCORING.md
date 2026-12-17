# WSE-01 website opportunity scoring

Run `python -m gbp website-score /private/path/assessment.json`. This is an offline scorer, not a live Playwright crawler. Existing GBP completeness scoring remains unchanged.

Input fields: website_status (verified, no_site, unknown); checks (keyed by IDs in gbp/website_scoring.py; each has status problem/pass/unknown/not_applicable and evidence string); commercial (keyed by COMMERCIAL IDs; each has fraction 0, 0.5, 1 or null, and evidence string). Unknown is not a pass. No-site prospects are routed separately. Commercial score is conservative; use evidence coverage and human review.

Hermes should first reuse verified private dossiers, distinguish official websites from existing speculative previews, then collect permitted evidence at 390px and desktop, save screenshots privately, and pass normalized findings into the command. Measure time to initial visible content with recorded conditions; validate links without submitting forms; compare GBP contact details only from permitted sources. Do not infer a defect from the website builder platform alone.

Output includes confirmed deficiency score out of ten, observation coverage, first three problems in rubric order (review and reorder by commercial impact if appropriate), commercial score out of 100, weighted evidence coverage and recommended next action. A score of at least six plus commercial score at least 75 suggests a preview candidate for human review; it is not build authorization. No site means null deficiency rather than ten. Do not treat scores as buying intent or Google rankings.

Mission Control integration is a proposed downstream adapter: persist evidence, audit timestamp, both scores, coverage and recommendation in existing authorized fields after schema inspection; do not overwrite GBP score. No contact, deployment, or CRM mutation performed by this command. Keep all real prospect data, screenshots and secrets outside this public repository.

Run tests: `python -m unittest discover -s tests -v`.
