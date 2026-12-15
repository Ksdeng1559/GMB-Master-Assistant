# AI Overview readiness audit

Choose service pages against specific buying questions. Supply up to 50 distinct
URLs on one origin. The CLI checks the exact URLs supplied. Use final URLs.
Live mode reads robots.txt once, respects the audit crawler's rules and fetches
HTML without executing JavaScript or following redirects. Errors are reported
per page. Use this operator CLI only with trusted, authorized URL lists.

Example offline input (synthetic):

```json
{"pages":[{"url":"https://example.org/tarping","checks":{
  "direct_answer":{"pass":true,"evidence":"Reviewed against 'What does emergency tarping cost?'; opening paragraph gives a range."},
  "local_example":{"pass":false,"evidence":"Reviewed entire service page; no local project example."}
}}]}
```

Each check accepts a boolean and a nonempty evidence reference or explanation.
Include source and observation date. Omit unverified fields. Live observations
override the corresponding supplied checks. View exact page findings under
`pages[].checks`. Findings, coverage, priority page and next action are JSON.

| Readiness field | Points | Evidence |
|---|---:|---|
| accessible_html | 15 | Successful HTML response with readable body text (live or reviewed) |
| google_crawl | 15 | robots.txt allows Googlebot on this URL (live or reviewed) |
| direct_answer | 15 | Answers the chosen buying question directly |
| decision_details | 15 | Explains relevant costs, scope, timing or trade-offs |
| verified_facts | 15 | Claims supported by verifiable first-hand evidence |
| local_example | 10 | Documented service-area example |
| identity | 10 | Responsible business identified |
| service_area | 5 | Service geography stated |

The last six fields require reviewer evidence. Each assessed check earns all
its points or zero. Incomplete reviews return earned and assessed points and
a null final score. A complete review returns a 0–100 internal score.

Eligibility uses independent checks: indexed (Search Console URL Inspection),
snippet_allowed (snippet eligibility review, including headers and meta), and
ai_included (effective Search generative AI setting, including parent controls).
A failed gate or observed noindex blocks eligibility. All three gates must be
supported to verify eligibility. Otherwise it is unknown. Absence of a public
blocker alone cannot confirm eligibility. Actual citation requires a separate
dated observation. This audit does not connect to Search Console.

References: [Google Search requirements](https://developers.google.com/search/docs/appearance/ai-features)
and [Search Console inclusion control](https://support.google.com/webmasters/answer/16908024).
