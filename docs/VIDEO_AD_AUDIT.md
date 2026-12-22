# Video advertising audit

Audit the video creatives a prospect is already running, so the pitch is about their
paid-social creative rather than a guess about whether they do paid social at all.
This extends [active Meta advertiser discovery](META_ADVERTISER_DISCOVERY.md) from
"does this business advertise" to "what are the video ads, and what is missing from
the set".

Companion track: [Meta Ads, UGC, and POV hiring signals](META_VIDEO_HIRING_SIGNALS.md)
reads operator notes for creative demand. This audit reads the published creatives
themselves. A hiring signal is a want; a live creative set is a fact. Do not score one
as the other.

## What this audit does and does not do

It records what a public creative shows and scores the sample against the elements a
paid-social test needs: a hook you can hear, a duration that suits the feed, a vertical
cut, readable captions, one next step, a named offer, one proof creative, and a sample
fresh enough to be current.

It cannot and never will state how an ad performed. A public creative carries no spend,
reach, ROAS, conversion, or quality score, and no field here accepts one. Absent formats
in a two-ad sample are a hypothesis to check, not an account-wide gap.

## Evidence contract

Per prospect, keep one private record. Synthetic example:
[examples/video-ads.example.json](../examples/video-ads.example.json).

```json
{
  "status": "active",
  "identity_verified": true,
  "source": "https://www.facebook.com/ads/library/?view_all_page_id=…",
  "checked_at": "2026-12-21T18:00:00-08:00",
  "page_id": "…",
  "ads": [
    {
      "ad_id": "…", "format": "live_action", "duration_s": 22,
      "aspect_ratio": "9:16", "captions": true,
      "hook_text": "Burst pipe at two in the morning",
      "cta": "Call now", "offer": "Same-day leak repair",
      "landing_page": "https://example.com/emergency",
      "last_seen": "2026-12-19"
    }
  ]
}
```

- `status`: `active` (live creatives observed), `none_found` (none observed for a
  verified page at check time), `unknown` (unavailable, ambiguous, or unverified).
- `identity_verified` plus non-blank `source`, `checked_at` and `page_id` open the
  gate. Without all four the audit returns `grade: "unverified"` and no creative
  findings, because the observed ads may belong to a different business.
- `format`: `live_action`, `ugc_testimonial`, `motion_graphics`, `slideshow`, `unknown`.
- `aspect_ratio`: `9:16`, `4:5`, `1:1`, `16:9`. `captions`: true only when captions are
  visible in the creative, not when a caption field exists in the ad object.
- `duration_s` is the creative runtime in seconds. `last_seen` is the date the creative
  was last observed live, not the date it was posted.
- Never record applicant, customer, or private contact data. No real prospect evidence
  belongs in this repository.

## Run it

```sh
python -m gbp video-ads examples/profile.json                                    # plan only
python -m gbp video-ads examples/profile.json --video-ads /private/evidence.json  # plan + audit
python -m gbp opportunities examples/profile.json --video-ads /private/evidence.json
```

`video-ads` prints `research_plan` and, when observations are supplied, `video_ad_audit`.
`opportunities` and `pitch` attach the same audit as `video_ad_audit` and leave it `null`
when no observations or no business name are supplied. Exit 2 means invalid input; the
CLI never invents a missing value and never calls the network.

## The checks

| Check | Weight | Passes when |
|---|---:|---|
| sample_size | 12 | three or more distinct creatives observed |
| hook | 14 | at least one opening line of twelve words or fewer |
| hook_variants | 10 | two or more distinct opening lines |
| duration | 12 | at least one creative between 10 and 45 seconds |
| vertical_frame | 12 | at least one 9:16 or 4:5 cut |
| captions | 12 | captions on most of the creatives where captions were measured |
| call_to_action | 8 | at least one explicit next step |
| offer | 8 | at least one named offer |
| customer_proof | 7 | at least one `ugc_testimonial` creative |
| freshness | 5 | at least one creative seen live within 45 days of `checked_at` |

Sum capped at 100. A sample under three creatives is capped at grade `thin` regardless
of score, and an extra `sample_too_small` finding says why.

Grades and routes:

| Grade | Score | Route |
|---|---|---|
| `strong` | 80–100 | `creative_scale_review` — refresh, keep the winning concept |
| `partial` | 55–79 | `creative_refresh_review` |
| `thin` | 30–54, or any sample under three | `creative_refresh_review` |
| `absent` | under 30 | `video_ad_gap_review` |
| `unverified` | gate closed | none; verify identity first |

The score is an internal creative-coverage heuristic. It is not a platform metric and
not a forecast of results.

## Live research: Hermoso AI MCP

The CLI emits a request plan; a connected agent host executes it.

1. Run `python -m gbp video-ads <profile.json>` and read `research_plan`.
2. Call `search_meta_ads` with `quote_arguments` (which carries `get_cost: true`) plus
   the selected account selector. Get explicit approval for the budget before any
   billable call. A quote is not a price guarantee.
3. Call `search_meta_ads` with `search_arguments`. They request `mediaType: VIDEO`,
   `status: ACTIVE`, `country: CA`, and a `domain` when the profile has a website.
   If the connected tool rejects the VIDEO media type, request `mediaType: ALL` and keep
   only the video samples, and record which request was used. Do not repeat chargeable
   calls without new authorization; reuse evidence already in private storage.
4. Verify the advertiser page against the business name, website domain and
   municipality before marking `identity_verified`. Prefer a known `pageId` over a name
   search when identity is ambiguous.
5. Normalize the returned creatives into the evidence contract above. A result limit is
   a sample, not the total active ad count.
6. Review the sample with this audit and write the findings to the authorized CRM
   review queue with the source URL, checked_at and page_id. No automated outreach.

Manual fallback: open the emitted `search_url` in the Meta Ad Library, filter to active
Canadian ads for the verified page, and record creatives by hand. Treg.to may supplement
the review when an authorized operator has access. Never scrape.

## Offer

- `creative_scale_review`: keep the concept that already exists, test two new openings
  and one new proof creative.
- `creative_refresh_review` and `video_ad_gap_review`: **Meta Video Test Pack** — three
  vertical concepts, hook variations, captions, and paid-social delivery. Confirm the
  outcome first (leads, booked appointments, sales, or awareness). Never promise reach,
  ranking, or approval.
- Default commercial shape used elsewhere in this repository: CAD 300 paid pilot or
  CAD 750 campaign package, subject to the client's approval.

## Recheck cadence

Re-observe the creatives monthly, or before any outreach after a gap of more than 45
days. Creative rotation is fast enough that a quarter-old screenshot is a different
account. Record each recheck as a new `checked_at` rather than editing the previous
observation, so the next audit diffs against a dated record.
