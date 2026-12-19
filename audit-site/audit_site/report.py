"""The audit result page a prospect opens from their private link.

Business purpose: show a local business owner, in five minutes, where their
Google presence stands, what is costing them calls, what a fixed version
looks like, what it could be worth, and one clear way to talk to us.

Rules this page follows (from the GMB Master operating contract):
- Only facts from the audit data. No invented reviews, ratings or credentials.
- Projections are labelled as illustrative models, never forecasts.
- KlickSmartAI's contact details come from brand.json, never from the prospect.
"""
from urllib.parse import quote

from .layout import e, footer, head
from .model import slugify

DIAL_CIRCUMFERENCE = 339.3  # 2 x pi x 54, the radius of the score dial
SEVERITY_LABEL = {"critical": "CRIT", "major": "MAJOR", "moderate": "MOD"}


def tone(score):
    """Colour band for a score: red below 50, green from 70, neutral between."""
    return "crit" if score < 50 else "good" if score >= 70 else ""


def dial(score, grade):
    """Round score gauge drawn in SVG, so it prints and needs no script."""
    filled = round(score / 100 * DIAL_CIRCUMFERENCE, 1)
    colour = {"crit": "#b23a1c", "good": "#2f6b46"}.get(tone(score), "#8a6d2b")
    return (
        '<svg class="dial" viewBox="0 0 132 132" role="img" '
        f'aria-label="Google score {score} out of 100, grade {e(grade)}">'
        '<circle cx="66" cy="66" r="54" fill="none" stroke="#d8cdb5" stroke-width="10"></circle>'
        f'<circle cx="66" cy="66" r="54" fill="none" stroke="{colour}" stroke-width="10" '
        f'stroke-linecap="round" stroke-dasharray="{filled} {DIAL_CIRCUMFERENCE}" transform="rotate(-90 66 66)"></circle>'
        f'<text x="66" y="62" text-anchor="middle" class="dialnum">{score}</text>'
        f'<text x="66" y="82" text-anchor="middle" class="dialsub">{e(grade)} / 100</text></svg>'
    )


def kpi(label, value, extra="", css="", style=""):
    """One labelled number in the scoreboard."""
    return (f'<div class="kpi"{style}><span class="lab">{e(label)}</span>'
            f'<span class="v {css}">{value}<span class="g">{extra}</span></span></div>')


def scoreboard(p):
    """Section 01: the Google and local SEO scores at a glance."""
    s, r = p["scores"], p["reviews"]
    rating = f" · {r['rating']:.1f}★" if r.get("rating") is not None else ""
    status_css = "good" if p["listing_status"].lower() == "active" else "crit"
    return (
        '<h2><span class="num">01</span> Google Score Audit</h2><div class="scoreboard avoid">'
        + dial(s["gmb"], s["gmb_grade"]) + '<div class="stats">'
        + kpi("Google (GMB) Score", s["gmb"], e(s["gmb_grade"]), tone(s["gmb"]))
        + kpi("Local SEO Score", s["local_seo"], e(s["local_seo_grade"]), tone(s["local_seo"]))
        + kpi("Reviews / Rating", r["count"], e(rating))
        + kpi("Listing status", e(p["listing_status"]), css="small " + status_css, style=' style="grid-column:span 2"')
        + kpi("Category", e(p["category_status"]), css="small")
        + '</div></div>'
    )


def issues(p):
    """Section 02: the problems found, most serious first, numbered."""
    order = {"critical": 0, "major": 1, "moderate": 2}
    rows = sorted(p["issues"], key=lambda i: order[i["severity"]])
    items = "".join(
        f'<li class="issue {i["severity"]}"><span class="idx">{n:02d}</span>'
        f'<div><div class="it">{e(i["title"])}</div><div class="why">{e(i["why"])}</div></div>'
        f'<span class="mark {i["severity"]}">{SEVERITY_LABEL[i["severity"]]}</span></li>'
        for n, i in enumerate(rows, 1)
    )
    return f"<h2><span class=\"num\">02</span> What's costing you calls</h2><ol class=\"issues\">{items}</ol>"


def mockup(p):
    """Section 03: an illustrative site. Placeholders mark where THEIR real
    reviews and credentials go, so we never put words in a customer's mouth."""
    area, trade = e(p["area"]), e(p["trade"])
    cities = " · ".join(e(c) for c in p["service_areas"])
    legend = [
        ("City + service headline", f'targets "{p["area"]} {p["trade"]}" searches and tells the searcher instantly you\'re local.'),
        ("Click-to-call in the hero", 'one tap dials you; most "near me" searches are on phones.'),
        ("Your real stars + review count above the fold", "social proof that matches your Google profile."),
        ("Sticky action bar", "Call / Book / Directions always reachable, never buried."),
        ("A page per city you serve", "each one targets its own local searches."),
        ("Booking & instant-quote form", "captures the leads who won't call at 9pm."),
        ("LocalBusiness schema", "tells Google exactly what, where and when you are."),
    ]
    steps = "".join(f'<li><span class="n">{n}</span><div><b>{e(t)}</b>: {e(d)}</div></li>'
                    for n, (t, d) in enumerate(legend, 1))
    return (
        '<h2><span class="num">03</span> The site that wins you the job</h2><div class="dream avoid">'
        '<figure class="mockwrap"><div class="mock" role="img" aria-label="Illustrative mockup of an optimized local website">'
        f'<div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span class="url">{e(p["mock_domain"])}/{e(slugify(p["area"]))}</span></div>'
        f'<div class="screen"><div class="herohead">{trade.capitalize()} in <em>{area}</em></div>'
        '<div class="herosub">Your services · your guarantees · one tap to call.</div>'
        f'<span class="callbtn">☎ Call {e(p["business_phone"])}</span>'
        '<div class="starrow"><span class="stars">★★★★★</span> Your Google rating and review count, shown live</div>'
        '<div class="actions"><div class="act">☎ Call</div><div class="act">🗓 Book</div><div class="act">➤ Directions</div></div>'
        '<div class="cards"><div class="card placeholder"><b>Your best Google review</b>pulled from your profile</div>'
        '<div class="card placeholder"><b>Another real review</b>with the customer\'s city</div></div>'
        f'<div class="svc">Serving {cities} →</div></div></div>'
        '<figcaption>Illustrative mockup. Reviews shown on your site would be your real Google reviews.</figcaption></figure>'
        f'<div><div class="legcap">How we get you there: the build</div><ol class="legend">{steps}</ol></div></div>'
    )


def unlock(p):
    """Section 04: a clearly-labelled model of extra calls, with its inputs shown."""
    m = p["model"]
    return (
        '<h2><span class="num">04</span> What it unlocks</h2><div class="unlock avoid">'
        f'<div class="big">≈ <span>{m["calls_low"]}–{m["calls_high"]}</span> calls / month</div>'
        f'<div class="assump">model, not a forecast: {m["searches"]:,} category searches/mo · '
        f'map-pack CTR {m["ctr_from"]}% → {m["ctr_to"]}% · click-to-call {m["call_rate"]}%</div>'
        '<div class="disc">Illustrative model from the assumptions shown. An estimate, not a forecast or guarantee.</div></div>'
    )


def package(p):
    """Section 05: what we would build, and the entry price."""
    k = p["package"]
    return (
        '<h2><span class="num">05</span> What we build</h2><table class="avoid">'
        '<tr><th>Package</th><th>Includes</th><th>Entry</th></tr>'
        f'<tr><td>{e(k["name"])}</td><td>{e(k["includes"])}</td><td class="mono">{e(k["entry"])}</td></tr></table>'
    )


def next_step(p, brand):
    """Section 06: the one clear action. Email works with no setup at all;
    a phone button appears only once brand.json holds KlickSmartAI's number."""
    subject = quote(f"Audit review: {p['name']}")
    body = quote(f"Hi, I'd like to walk through the audit for {p['name']}.\n\nBest time to reach me:\n")
    call = ""
    if brand.get("phone"):
        tel = "".join(ch for ch in brand["phone"] if ch.isdigit() or ch == "+")
        call = f'<a class="cta ghost" href="tel:{e(tel)}">Call {e(brand["phone"])}</a>'
    return (
        '<h2><span class="num">06</span> Your next step</h2><section class="next avoid">'
        '<p class="nextline">Want to walk through this audit together?</p>'
        '<p>Book a free 20-minute review. We go through each finding, answer your questions, '
        'and you keep this audit either way. No obligation.</p>'
        f'<div class="ctas"><a class="cta" href="mailto:{e(brand["email"])}?subject={subject}&amp;body={body}">'
        f'Book my free review</a>{call}</div>'
        '<p class="small">Or simply reply to the message this link came with.</p></section>'
    )


def render_report(p, brand):
    """Build the full audit page for one prospect."""
    sample = '<div class="samplebar">Sample audit for a fictional business</div>' if p["sample"] else ""
    then = ("Top of the map with a review profile that earns the click and a site built to convert. "
            "A 9pm search becomes a booked job before a competitor's page loads.")
    return (
        head(f"GMB Audit: {p['name']}", f"Private Google Business Profile audit for {p['name']}")
        + sample
        + '<header class="mast"><div><div class="sub">Google Business Profile &amp; Website Audit</div>'
        f'<h1 class="title">{e(p["name"])}</h1>'
        f'<div class="sub" style="margin-top:8px">{e(p["area"])} · {e(p["category"])} · Confidential</div></div>'
        f'<div class="meta mono">{e(p["audit_date"])}<br>audit / gmb-local<br>prepared by {e(brand["name"])}</div></header>'
        '<div class="rule"></div><section class="dest avoid"><p class="kicker">The destination</p>'
        f'<p class="destline">Be the first {e(p["trade"])} <em>{e(p["area"])}</em> sees, and the one they call.</p>'
        '<div class="ba">'
        f'<div class="now"><span class="tag">Right now</span><p>{e(p["right_now"])}</p></div><div class="arrow">→</div>'
        f'<div class="then"><span class="tag good">Where this goes</span><p>{e(then)}</p></div></div></section>'
        + scoreboard(p) + issues(p) + mockup(p) + unlock(p) + package(p) + next_step(p, brand)
        + footer(brand, "No rankings, review counts, call volumes or revenue figures are guaranteed.<br>"
                        "Projections are illustrative models from the stated assumptions.")
    )
