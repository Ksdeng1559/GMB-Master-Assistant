# Meta Ads, UGC, and POV video hiring signals

This workflow helps a human operator identify local-service businesses that have
publicly demonstrated demand for paid-social creative. It extends opportunity
research; it does not authorize scraping, outreach, or use of an applicant channel
for sales.

## What counts as a signal

Record the exact public evidence that supports one or more categories:

| Category | Examples | Weight |
|---|---|---:|
| Meta Ads | Meta Ads, Facebook/Instagram ads, paid social, media buyer, Meta Pixel | 30 |
| UGC video | UGC, creator-style, testimonial video, product demo | 25 |
| POV/short-form | POV, Reels, TikTok, Shorts, vertical video, 9:16 | 20 |
| Production demand | Content creator, videographer, video editor, creative strategist | 15 |
| Local-service proof | Job site, before-and-after, field crews, service trucks | 10 |
| Outsourcing intent | Freelance, contract, project rate, agency partner | 20 |
| Hiring intent | Hiring, seeking, looking for, apply | 10 |

The score is capped at 100. A score of 70 or more is hot, 40–69 is warm,
and anything below 40 stays on watch. The score measures signal strength, not
close probability or permission to contact.

## Evidence record

Before treating a match as current, record these fields in approved private
storage:

- Business name, municipality, category, and website
- Original source URL and source type
- Role or project title
- Posted date when shown
- Date and time checked
- Active, closed, or unknown status
- Exact short excerpt or operator summary supporting the match
- Whether the source explicitly permits freelance, contract, or vendor work
- Decision-maker or approved business contact channel, if publicly provided
- Duplicate or repost identifier

Do not store applicant information, private contact data, full job descriptions,
credentials, or real prospect evidence in this public repository.

## Permitted source pattern

Prefer the employer's own careers, news, project, or social page and sources whose
terms permit the intended manual research. A job-board snippet is a discovery
lead, not conclusive evidence. Open the original posting when possible.

Do not automate Job Bank access. Do not scrape Google Maps. Do not use an
application form, recruiter email, or applicant messaging channel for a sales
pitch. A hiring post does not prove the company wants an agency.

Meta Ad Library review must be handled as a separate, provider-compliant research
step. An empty result does not prove that the company has no ads. To score the video
creatives a verified advertiser is already running, use the
[video advertising audit](VIDEO_AD_AUDIT.md) instead of this hiring-signal guide.

## Operator workflow

1. Start with an authorized or publicly known local business.
2. Search permitted sources manually for recent marketing, video, creative, or
   paid-social evidence.
3. Confirm the business identity and municipality.
4. Record the minimum evidence fields above.
5. Run the offline detector with a concise evidence summary.
6. Open the original source again before any contact and confirm that it remains
   current.
7. Use the verification questions to determine whether a paid pilot, freelance
   engagement, or in-house role is actually appropriate.
8. If appropriate, prepare a PSSO brief from verified customer problems and
   business facts. Never invent statistics.
9. A human approves the contact channel and message. No automated outreach.

## CLI example

```sh
python -m gbp opportunities examples/profile.json \
  --marketing-notes "Hiring a freelance UGC creator for short-form job-site videos and two Meta ads per week"

python -m gbp pitch examples/profile.json \
  --marketing-notes "Seeking a contract creator for Meta Ads, Reels, and before-and-after videos"
```

The JSON output includes `meta_video_track` with matched categories, signal
score, temperature, verification questions, recommended service, and route.

## Recommended offer

For a verified hot signal, the default assessment is:

**Meta Video Test Pack** — three vertical concepts, hook variations, captions,
and paid-social delivery.

Confirm the desired outcome before proposing the pack: qualified leads, booked
appointments, sales, or awareness. The pitch output suggests a small paid pilot;
it never promises performance.
