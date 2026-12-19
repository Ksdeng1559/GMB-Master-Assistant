// Tests for the audit request handler. Run: node --test tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import { validateRequest, notify, notificationHtml, handlePost, onRequest } from "../functions/api/request.js";

const good = { business: "Acme Plumbing", city: "Burnaby", name: "Pat Lee", email: "pat@acme.ca", consent: "yes" };
const form = (fields) => { const f = new FormData(); for (const [k, v] of Object.entries(fields)) f.set(k, v); return f; };
const post = (fields, headers = {}) =>
  new Request("https://audit.example/api/request", { method: "POST", body: form(fields), headers });
const env = { RESEND_API_KEY: "k", LEAD_NOTIFY_EMAIL: "owner@example.com", LEAD_FROM_EMAIL: "audit@example.com" };
const where = (res) => new URL(res.headers.get("Location")).pathname;

test("accepts a complete request", () => {
  const r = validateRequest(form(good));
  assert.equal(r.ok, true);
  assert.equal(r.lead.business, "Acme Plumbing");
});

test("rejects missing consent, bad email and over-long fields", () => {
  assert.equal(validateRequest(form({ ...good, consent: "" })).ok, false);
  assert.equal(validateRequest(form({ ...good, email: "not-an-email" })).ok, false);
  assert.equal(validateRequest(form({ ...good, business: "x".repeat(121) })).ok, false);
});

test("honeypot marks spam", () => {
  assert.equal(validateRequest(form({ ...good, fax: "123" })).spam, true);
});

test("email body escapes what the prospect typed", () => {
  const html = notificationHtml({ business: "<b>x</b>", email: "a@b.co" });
  assert.ok(html.includes("&lt;b&gt;x&lt;/b&gt;"));
});

test("notify sends to the owner with the prospect as reply-to", async () => {
  let sent;
  await notify(env, { ...good }, async (url, init) => { sent = { url, body: JSON.parse(init.body) }; return { ok: true }; });
  assert.equal(sent.url, "https://api.resend.com/emails");
  assert.deepEqual(sent.body.to, ["owner@example.com"]);
  assert.equal(sent.body.reply_to, "pat@acme.ca");
});

test("switched off without secrets: visitor told to email instead", async () => {
  const res = await handlePost({ request: post(good), env: {} });
  assert.equal(res.status, 303);
  assert.equal(where(res), "/unavailable.html");
});

test("bad form goes to the problem page; spam looks accepted", async () => {
  assert.equal(where(await handlePost({ request: post({ ...good, email: "x" }), env })), "/problem.html");
  assert.equal(where(await handlePost({ request: post({ ...good, fax: "1" }), env })), "/thanks.html");
});

test("posts from another site are refused", async () => {
  const res = await handlePost({ request: post(good, { Origin: "https://evil.example" }), env });
  assert.equal(res.status, 403);
});

test("only POST is allowed", async () => {
  const res = await onRequest({ request: new Request("https://audit.example/api/request"), env });
  assert.equal(res.status, 405);
});
