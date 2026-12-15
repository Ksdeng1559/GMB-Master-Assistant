// POST /api/request : a prospect asks for their free audit.
//
// Business purpose: turn the form on the home page into an email to Dennis,
// with the prospect's email as the reply-to address, so he can review the
// business, publish their private audit page, and reply with the link.
//
// It is switched OFF until three secrets are set on the Pages project:
//   RESEND_API_KEY     - Resend key (same service the klicksmartai-site form uses)
//   LEAD_NOTIFY_EMAIL  - where requests go (Dennis's inbox)
//   LEAD_FROM_EMAIL    - a sender address on a domain verified in Resend
// While off, the prospect is sent to /unavailable.html, which asks them to email
// instead, so no request is lost silently.
//
// Safety: no scripts on the page, a hidden "fax" honeypot for bots, length
// limits on every field, only form posts from this site, and logs that
// never contain the prospect's email or phone.

// Field name -> max length. Must match FORM_FIELDS in audit_site/pages.py.
export const FIELDS = { business: 120, city: 100, name: 100, email: 160, phone: 40, website: 200 };
const REQUIRED = ["business", "city", "name", "email"];
const EMAIL_RE = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;

/** One structured log line, readable in Cloudflare's Functions logs. */
export function log(level, msg, extra = {}) {
  console[level === "error" ? "error" : "log"](JSON.stringify({ level, msg, at: "audit-request", ...extra }));
}

/** Escape text before it goes into the notification email. */
export const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

/**
 * Clean and check the submitted form.
 * Returns { ok: true, lead } | { ok: false, spam: true } | { ok: false, reason }.
 */
export function validateRequest(form) {
  if (form.get("fax")) return { ok: false, spam: true };
  const lead = {};
  for (const [key, max] of Object.entries(FIELDS)) {
    const value = String(form.get(key) ?? "").trim();
    if (value.length > max) return { ok: false, reason: `${key} too long` };
    lead[key] = value.replace(/[\r\n]+/g, " "); // one line each: keeps the email tidy
  }
  for (const key of REQUIRED) if (!lead[key]) return { ok: false, reason: `${key} missing` };
  if (!EMAIL_RE.test(lead.email)) return { ok: false, reason: "email invalid" };
  if (form.get("consent") !== "yes") return { ok: false, reason: "consent missing" };
  return { ok: true, lead };
}

/** The email Dennis receives: every field, plus the next step to take. */
export function notificationHtml(lead) {
  const rows = Object.entries(lead)
    .filter(([, v]) => v)
    .map(([k, v]) => `<tr><td style="padding:4px 12px 4px 0"><b>${esc(k)}</b></td><td>${esc(v)}</td></tr>`)
    .join("");
  return `<h2>New free audit request</h2><table>${rows}</table>
<p>Next step: run the GMB audit, add data/&lt;business&gt;.json, rebuild, publish, and reply with the private link.
The prospect agreed to be contacted about this audit.</p>`;
}

/** Send the request to Dennis through Resend. `send` is swappable for tests. */
export async function notify(env, lead, send = fetch) {
  const res = await send("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env.LEAD_FROM_EMAIL,
      to: [env.LEAD_NOTIFY_EMAIL],
      reply_to: lead.email,
      subject: `Audit request: ${lead.business} (${lead.city})`,
      html: notificationHtml(lead),
    }),
  });
  if (!res.ok) throw new Error(`Resend ${res.status}`);
}

/** Send the visitor to one of the static result pages. */
const go = (request, page) => Response.redirect(new URL(page, request.url).toString(), 303);

export async function handlePost({ request, env }) {
  // Only accept posts from this site's own form.
  const origin = request.headers.get("Origin");
  if (origin && origin !== new URL(request.url).origin) {
    log("warn", "blocked origin", { origin });
    return new Response("Not allowed", { status: 403 });
  }
  if (Number(request.headers.get("Content-Length") || 0) > 8000) return go(request, "/problem.html");

  let form;
  try {
    form = await request.formData();
  } catch {
    log("info", "unreadable form");
    return go(request, "/problem.html");
  }

  const result = validateRequest(form);
  if (result.spam) {
    log("info", "honeypot hit");
    return go(request, "/thanks.html"); // look normal to bots so they move on
  }
  if (!result.ok) {
    log("info", "validation failed", { reason: result.reason });
    return go(request, "/problem.html");
  }

  if (!env.RESEND_API_KEY || !env.LEAD_NOTIFY_EMAIL || !env.LEAD_FROM_EMAIL) {
    log("error", "intake switched off: email secrets missing", { business: result.lead.business });
    return go(request, "/unavailable.html");
  }
  try {
    await notify(env, result.lead);
    log("info", "request sent", { business: result.lead.business, city: result.lead.city });
    return go(request, "/thanks.html");
  } catch (err) {
    log("error", "send failed", { message: String(err.message || err) });
    return go(request, "/unavailable.html");
  }
}

// Pages entry point: POST is handled, anything else gets a plain refusal.
export const onRequest = (context) =>
  context.request.method === "POST"
    ? handlePost(context)
    : new Response("Method not allowed", { status: 405, headers: { Allow: "POST" } });
