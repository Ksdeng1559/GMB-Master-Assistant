"""The front door: the page where a prospect asks for their free audit,
plus the small pages they land on after sending the form.

Business purpose: a local business owner fills in five fields, Dennis gets
the request by email, reviews the audit, then sends the private result page.
Nothing is scored or shown to the prospect without that human review.

The form posts to /api/request (functions/api/request.js). The field names
here must match FIELDS in that file; tests/test_build.py checks they do.
"""
from .layout import e, footer, head, simple_page

# (field name, label, input type, required, max length, autocomplete hint)
FORM_FIELDS = (
    ("business", "Business name", "text", True, 120, "organization"),
    ("city", "City or service area", "text", True, 100, "address-level2"),
    ("name", "Your name", "text", True, 100, "name"),
    ("email", "Business email", "email", True, 160, "email"),
    ("phone", "Phone (optional)", "tel", False, 40, "tel"),
    ("website", "Website (optional)", "text", False, 200, "url"),
)


def _field(name, label, kind, required, max_len, auto):
    req = " required" if required else ""
    return (f'<label for="{name}">{e(label)}</label>'
            f'<input id="{name}" name="{name}" type="{kind}" maxlength="{max_len}" autocomplete="{auto}"{req}>')


def request_form():
    """The audit request form. Works with no JavaScript at all."""
    fields = "".join(_field(*f) for f in FORM_FIELDS)
    return (
        '<form class="panel" method="post" action="/api/request" id="request">'
        '<h2 class="formhead">Request your free audit</h2>' + fields
        # Honeypot: hidden from people, filled in by spam bots, so we can drop them.
        + '<div class="hp" aria-hidden="true"><label for="fax">Fax</label>'
        '<input id="fax" name="fax" type="text" tabindex="-1" autocomplete="off"></div>'
        '<label class="check"><input type="checkbox" name="consent" value="yes" required> '
        'I request a free audit of my business and agree to be contacted about it.</label>'
        '<button type="submit">Send my request</button>'
        '<p class="small">No payment, no passwords, no obligation.</p></form>'
    )


def render_request_page(brand, sample_file):
    """Home page: what the audit is, a sample to look at, and the form."""
    sample_link = f'<a href="{e(sample_file)}">See a sample audit</a>' if sample_file else ""
    return (
        head(f"{brand['site_title']} | {brand['name']}",
             "Find out what is costing your business calls on Google.")
        + '<header class="mast"><div><div class="sub">' + e(brand["site_title"]) + '</div>'
        '<h1 class="title">See what\'s costing you calls on Google.</h1></div>'
        f'<div class="meta mono">prepared by<br>{e(brand["name"])}</div></header><div class="rule"></div>'
        '<div class="hero"><div>'
        '<p class="lead">We review your Google Business Profile, your reviews and your website, then send '
        'you a private audit page: your scores, the issues holding you back, and what fixing them could unlock.</p>'
        '<ul class="gets"><li>Google profile and local search scores</li>'
        '<li>The problems costing you calls, most serious first</li>'
        '<li>A picture of the site that wins you the job</li>'
        '<li>A plain estimate of what it could unlock, with the maths shown</li></ul>'
        f'<p>{sample_link}</p>'
        '<h2><span class="num">→</span> How it works</h2><ol class="how">'
        '<li><b>Request</b>: tell us your business name and city.</li>'
        f'<li><b>We audit</b>: a person checks every finding, {e(brand["turnaround"])}.</li>'
        '<li><b>You decide</b>: read your private audit, and book a free review only if you want one.</li></ol>'
        '</div>' + request_form() + '</div>'
        + footer(brand, "Free audit, no obligation. No rankings, calls or revenue are guaranteed.<br>"
                        "We use your details only to prepare and send your audit.")
    )


def render_result_pages(brand):
    """Pages the form sends people to. Static, so they need no server code."""
    contact = f'<a href="mailto:{e(brand["email"])}">{e(brand["email"])}</a>'
    return {
        "thanks.html": simple_page(
            brand, "Request received", "Thanks, your request is in.",
            f'<p>We\'ll prepare your audit and send your private link {e(brand["turnaround"])}.</p>'
            f'<p>Questions in the meantime? Email {contact}.</p><p><a href="./">Back to the start</a></p>'),
        "unavailable.html": simple_page(
            brand, "Request not sent", "Online requests are paused right now.",
            f'<p>Your request was not sent. Please email {contact} with your business name and city, '
            'and we\'ll prepare your audit from there.</p><p><a href="./">Back to the start</a></p>'),
        "problem.html": simple_page(
            brand, "Please check your request", "Something in the form needs another look.",
            '<p>Please go back and check that your business name, city, name and email are filled in, '
            'and that the consent box is ticked.</p><p><a href="./#request">Back to the form</a></p>'),
        "404.html": simple_page(
            brand, "Page not found", "This page isn't here.",
            f'<p>If you were sent an audit link, it may have been updated. Email {contact} and we\'ll resend it.</p>'
            '<p><a href="./">Request a free audit</a></p>'),
    }
