# KlickSmartAI free audit site (klicksmart-gmb-audit)

What it does, in business terms:
1. **Home page** (`index.html`): a local business owner asks for a free Google Business Profile audit (business, city, name, email; phone and website optional). A sample audit shows what they'll get.
2. **Request email**: the form emails Dennis, with the prospect's email as reply-to. Nothing is scored or shown to the prospect automatically.
3. **Private audit page**: Dennis runs the audit, adds one data file, rebuilds, publishes, and replies with the private link. The Crucial Plumbing page is the model.

## Add a prospect
1. Copy `data/sample-example-plumbing.json` to `data/<business>.json` and fill in the audit results.
2. Give it a new `link_token` (10 random lowercase letters/digits: `python3 -c "import secrets;print(secrets.token_hex(5))"`). This keeps the address unguessable.
3. `python3 -m audit_site.build` prints each page's private address.

## Check before publishing
- `python3 -m unittest discover -s tests -v` (page safety checks)
- `node --test tests/request.test.mjs` (form handler checks)

## Publish (only after Dennis says yes)
`npx wrangler pages deploy` from this folder (project `klicksmart-gmb-audit`).

## Switch the request form on
Set three secrets on the Pages project (Settings > Variables and Secrets):
`RESEND_API_KEY`, `LEAD_NOTIFY_EMAIL`, `LEAD_FROM_EMAIL` (sender on a Resend-verified domain).
Until then the form sends people to a page asking them to email sales@klicksmartai.com.

## Contact details
`brand.json` holds KlickSmartAI's email and optional phone. Put the sales phone there to add a Call button.

## Files
- `audit_site/model.py` checks data files; `report.py` builds the audit page; `pages.py` the home and thank-you pages; `layout.py` shared head and footer; `build.py` writes `dist/`.
- `functions/api/request.js` handles the form on Cloudflare.
- `static/audit.css` the look for every page.

Real prospect data files stay out of this public repository (see AGENTS.md: no client records here). Only the fictional sample is committed; `.gitignore` blocks the rest. Keep real `data/*.json` in the private project folder and build from there.
