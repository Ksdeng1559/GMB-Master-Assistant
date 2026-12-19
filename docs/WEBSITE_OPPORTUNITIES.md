# Website opportunity sourcing

Use GMB Master to qualify local businesses for website and intake improvements. Keep discovery separate from the offline audit: this workflow describes what an operator or Hermes checks, not a new scanner, scoring command, or CRM connection.

## Three sources

| Source | What to verify | What to propose |
| --- | --- | --- |
| **A. Google profile has no useful website link** | Open the Google Business Profile (GBP). Note whether its website button is missing, broken, points to social or a directory, or points to an existing site. Cross-check the trading name, location, and business phone before deciding that no owned site was found. | If a useful owned site already exists, propose linking to the right page. If none is found and the owner wants more of a specific job, propose a simple service page and a clear way to request a quote. |
| **B. Google profile links to a Lovable or Base44 site** | Confirm the profile's website field links directly to a `.lovable.app` or `.base44.app` site. For a custom domain, record the platform only when independently verified; do not infer it from appearance. Match the business and inspect the public mobile path from the homepage to the next step. A site found elsewhere but not linked from the profile is a secondary match, not a verified source B lead. | Keep the existing site. Propose the smallest demonstrated improvement: a clearer quote path, an estimate request with job details, a better link to existing booking, or a branded domain only if it solves a real problem. |
| **C. Existing site has an observable enquiry gap** | Check the public mobile path for a specific service: broken form, unusable phone link, missing or misleading service information, or no clear quote request. Record the exact URL, observation, and date. An old visual style or a speed score alone is not evidence of lost work. | Offer a targeted repair or service page first. Recommend a larger rebuild only when the owner confirms a broader problem. |

A platform hostname does not establish who built the site, the quality of the site, or the owner's willingness to buy. Reviews are a prioritization signal, not buying intent. Record the date, rating, and review count from the GBP, not from testimonials on the candidate site. As an initial preference, look for at least 4.5 stars and 10 reviews; flag thinner evidence rather than treating the threshold as a score.

## Revenue growth screen

The commercial question is whether the owner wants more revenue from a particular service and can fulfill the additional work. Public activity is a reason to investigate, not evidence of budget or buying intent. Hiring, new locations, ads, recent projects, and offers can be recorded as dated clues with source URLs; do not infer a growth target from them.

In the private prospect tracker, keep these fields separate from the GBP audit score:

| Field | Allowed values or prompt |
| --- | --- |
| Growth intent | `unknown`, `confirmed`, `not_now`; record the owner's words and confirmation date |
| Desired outcome | More qualified enquiries, more of a named profitable service, expansion into a named area, repeat work/referrals, or another owner-stated outcome |
| Capacity | `unknown`, `confirmed`, `limited`; ask whether the business can take on the desired work now |
| Constraint | Owner-stated bottleneck: visibility, enquiry conversion, response/follow-up, fulfillment, or unknown |
| Evidence | Public URL, observation, screenshot reference, and date; keep observed facts distinct from hypotheses |
| Proposed first step | `new_site`, `targeted_fix`, `link_only`, `intake_follow_up`, `growth_pilot`, or `skip`; state scope and how the owner will judge it |

Ask: "If you could add more of one kind of job next month, which would you choose?" Then ask what stops that growth, whether capacity is available, and what a useful result would look like. Do not claim a website change will produce a revenue target. Prioritize an active business with a specific owner-confirmed goal, capacity, and a demonstrated gap. If intent or capacity is unknown, mark it for discovery rather than scoring it as confirmed.

Match the smallest offer to the bottleneck: repair an enquiry path, make a service page, improve intake and follow-up, or run a defined growth pilot with baseline and agreed measures. If the existing path works and the owner has no current growth goal, skip the pitch.

## Qualification steps

1. **Capture the evidence.** Save the direct GBP URL, Place ID if available, business name and city, the website URL exactly as shown on the profile, the destination URL if different, source links, and the check date. Deduplicate across the two sources by Place ID and check business name, domain, and public business phone before adding a possible duplicate.
2. **Check the next step.** Classify it as phone/text only, inquiry form, booking request awaiting confirmation, live calendar, or unknown. A “Book now” button is not proof of scheduling; follow it to the next public screen without submitting. For variable-scope work, a good quote request may be better than instant booking.
3. **State the problem as a hypothesis.** Separate the observed fact from the possible friction. Ask one question about what the owner has to chase today. Do not claim missed leads, abandonment, lost revenue, or ranking impact without evidence.
4. **Describe the destination.** Say what the customer can do and what the owner receives. Choose one recommendation from the revenue growth screen. Do not treat a website as the default solution when the owner identifies a different bottleneck. Use the owner’s preferred inbox; offer WhatsApp only if they already use it for work or want to adopt it.
5. **Hand off for review.** In the authorized private prospect tracker, save the source, evidence, hypothesis, owner-confirmed growth intent and capacity (or unknown), desired outcome, recommendation, and one discovery question. Keep the commercial screen separate from GBP completeness, local visibility, and AI visibility. Unknown or pending audit results are unscored, not zero.

## Synthetic examples

- **Missing link:** A fence company's Google listing has no website button, and no owned website was found in a name/phone cross-check. Ask whether callers usually have to send photos in a separate message. Offer one page that distinguishes repair from replacement and asks for rough length and neighbourhood. If the owner uses WhatsApp, the button can open a draft; the customer adds photos and chooses whether to send.
- **Existing builder site:** A laundry site's pickup button opens the phone dialer. Ask which details the shop needs before giving a pickup time. Offer to add a small request flow for postal code, laundry type, and preferred window without replacing the site. It requests a time; it does not confirm one.
- **Skip:** A salon already sends customers from its profile to a usable booking calendar. Do not pitch replacement booking unless the owner identifies a problem.

Use public evidence or authorized inputs only. Do not submit test inquiries, contact prospects, automate outreach, or commit real prospect records, reviews, credentials, or private tracker data to this repository.

## Separate financing track

If there is a dated and independently verified business trigger, use the [CommercialKonnect financing-signal playbook](FINANCING_SIGNAL.md). Keep financing discovery separate from website qualification; neither a website gap nor review count is a financing signal.
