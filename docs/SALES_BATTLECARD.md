# KSAI-SIE-001 — Sales Intelligence & Battlecard Engine

## Outcome
One verified business identity, multiple independent revenue tracks, an internal sales battlecard and separately approved external transformation presentations. Optimize for cleared cash and qualified customer outcomes, not record count.

## Ownership
GMB Master produces normalized evidence and internal JSON. Microsite-CAS Supabase persists authorized records and revisions. Atomic CRM renders the internal company-level card and manages separate deals; Open Design renders an approved external projection and Website Factory supplies demo assets. Hermes coordinates review and next actions. Billr/Stripe track service quotations and verified payments; CommercialKonnect tracks permitted financing consultations and eligible cleared commissions separately.

Atomic CRM repository reviewed: Ksdeng1559/atomic-crm, existing company UI at src/components/atomic-crm/companies/CompanyShow.tsx and CompanyAside.tsx. Proposed placement: company detail battlecard with linked deals, not a separate company database. The actual deployed Microsite-CAS schema and identity mapping have not been verified. Do not apply migrations or assume upstream schema matches deployment.

## Offline contract
Run python -m gbp battlecard input.json after authorized research. Input: enabled, authorized_source, stable business_id from authorized CRM mapping, business, revision (immutable caller-managed version), tracks object keyed website/financing/automation using transformation inputs, optional asset_ids object keyed audit_report/website_demo/transformation_page/billr_quote. Asset values are opaque references resolved with authorization downstream, not public URLs. Output: schema_version, kind, internal visibility, identity, revision, independent track briefs, asset IDs, next action, human review and persistence status. No writes, publishing, emails, lender contact or billing. Attestations supplied by operator are not independently verified by code.

## CRM display requirements
Show verified reputation, health scores and separate internal commercial opportunity score with evidence coverage and timestamps. Missing values are unknown. Show each track's observed signals, current reality, bridge, dream destination, discovery questions, approved offer, status, next action, owner and asset links. Display financing review state only in general CRM; restrict detailed finance evidence, owner-confirmed purpose, amount and timing to authorized financing workflow. No digital score implies capital demand or creditworthiness. Do not present internal priorities or objections to prospects.

## Lifecycle and persistence (proposed integration)
Resolve existing stable business identity; inspect deployed schema, constraints, access policies and company/deal mappings before migration. Reuse current entities. Idempotency key business_id + revision; reject conflicting payloads for same revision, preserve audit history, prevent older events overwriting current view. Validate version, permitted fields and provenance. Authorized writer and least-privilege row-level access; no secrets in browser or GitHub. Explicitly approve external projection; never publish the full internal card. Sanitize rendered evidence and resolve asset access server-side. Financing recipient-specific permission is separate. Track interactions, objections, contact basis, payments and consent in their existing authorized systems. Reconcile refunds and cleared payments without double counting.

## Acceptance gates
1. Synthetic three-track card renders in existing company detail; unknowns clearly marked.
2. Replaying revision does not duplicate companies or deals; unauthorized readers/writers denied.
3. Financing details absent from website presentation and general CRM card.
4. Open Design preview protected by access control and noindex; approved fields only.
5. Billr and Stripe service payments and financing commissions reconciled separately.
6. Hermes daily queue tracks presentation-to-meeting, quote-to-paid, time to cash and preparation cost. Use existing sprint quota; no speculative build before paid work.

PR #6 is a prerequisite; PR #5 optional scoring integration is separate. This PR implements offline handoff only. Live schema mapping, rendering, internal scores/reputation enrichment, dynamic refresh, deal stage/owner data, revenue synchronization and next-best-action ranking are follow-up work. No production changes.

Apply the required CLOSER + BAMFAM methodology in [KSAI-SALES-001](CONSULTATIVE_SALES.md). Record per-track consultation states and mutually agreed next meetings; respect declines and isolate financing details. No automatic booking.

## Quick-win card requirements (proposed UI/data extension)
Show a track-specific recommended quick win or no-fit state; include evidence reference, customer JTBD, scope, acceptance test, approved Billr offer ID where applicable, estimated effort, dependencies, expected cash timing, owner, status and mutually agreed next action. Keep proposed estimates distinct from confirmed terms and cleared receipts. Financing uses restricted consultation milestones, not website-service quotes or funding promises. This is a documented requirement; machine-readable quick-win fields and CRM UI remain follow-up implementation.
