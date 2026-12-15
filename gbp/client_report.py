"""Client-only HTML, adapted from Open Design data-report/dashboard."""
from html import escape

LABELS = {"local_seo":"Local SEO","aio":"AIO","geo":"GEO","technical_seo":"Technical SEO","gmb_optimization":"GMB optimization"}
CSS = """
:root{color-scheme:dark;--bg:#09090b;--panel:#18181b;--text:#fafafa;--muted:#a1a1aa;--blue:#0c5cab;--line:#3f3f46}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,sans-serif}
main{max-width:1056px;margin:auto;padding:40px 24px}header{border-bottom:1px solid var(--line);padding-bottom:24px}h1{font-size:clamp(28px,5vw,48px);line-height:1.1;margin:12px 0}h2{font-size:24px;margin-top:32px}h3{font-size:16px;margin:0}p{margin:8px 0}.eyebrow,small{color:var(--muted)}.eyebrow{letter-spacing:.12em;text-transform:uppercase;font-size:12px;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.card,.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}.value{font-size:32px;font-weight:750;line-height:1.3}.strong{color:#10b981}.adequate{color:#93c5fd}.needs_work{color:#f59e0b}.critical{color:#f87171}.unverified{color:#a1a1aa}meter{width:100%;height:12px;display:block;margin:8px 0;accent-color:#60a5fa}small{display:block}.split{display:grid;grid-template-columns:1fr 1fr;gap:16px}.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;text-align:left}th,td{padding:12px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:13px}td{overflow-wrap:anywhere}details{margin-top:24px}summary{cursor:pointer;font-weight:700}.cta{border-left:4px solid #60a5fa;margin-top:24px}.button{display:inline-block;background:var(--blue);color:white;padding:10px 16px;border-radius:8px;text-decoration:none;margin-top:12px}footer{border-top:1px solid var(--line);margin-top:32px;padding-top:16px;font-size:13px;color:var(--muted)}@media(max-width:600px){.split{grid-template-columns:1fr}main{padding:24px 16px}}@media print{ :root{color-scheme:light;--bg:white;--panel:white;--text:#111;--muted:#444;--line:#ccc}.card,.panel{break-inside:avoid}.strong,.adequate,.needs_work,.critical,.unverified{color:#222}.button{color:#111;background:white;border:1px solid #777}}
"""
def safe(value):
    return escape(str(value if value is not None else ""))
def render_client(report):
    rows = report["businesses"]
    if len(rows) != 1:
        raise ValueError("client HTML requires exactly one business; never share batch reports")
    row = rows[0]
    ratings = row["ratings"]
    out = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Digital visibility assessment</title><style>', CSS, '</style></head><body><main><header><div class="eyebrow">KlickSmartAI / Digital visibility assessment / Draft for review</div><h1>',safe(row["name"]),'</h1><p>Five dimensions of search readiness. Evidence first; recommendations second.</p></header><h2>Your visibility scorecard</h2><div class="grid">']
    gaps, unknown = [], []
    for key,label in LABELS.items():
        r = ratings[key]
        verified = r["rating"] != "unverified"
        score = str(r["score"]) + "/100" if verified else "Pending"
        out += ['<article class="card"><h3>',label,'</h3><div class="value ',r["rating"],'">',score,'</div><small>',r["rating"].replace("_"," "),'</small><meter min="0" max="100" value="',str(r["coverage_pct"]),'" aria-label="Evidence coverage"></meter><small>',str(r["coverage_pct"]),'% evidence coverage</small></article>']
        for f in r["findings"]:
            if f["status"] in ("fail","partial"):
                gaps.append((label,f))
            elif f["status"] == "unknown":
                unknown.append(label+": "+f["id"].replace("_"," "))
    out += ['</div><h2>Current state → desired outcome</h2><div class="split"><section class="panel"><h3>Observed gaps</h3><p>',str(len(gaps)),' checks need attention. These are audit observations, not measured lost sales.</p></section><section class="panel"><h3>Desired outcome</h3><p>A reliable, accessible website and consistent business information, with measurable search visibility and enquiry performance.</p></section></div><h2>Priority findings and next actions</h2><div class="tablewrap"><table><thead><tr><th>Area</th><th>Observed evidence</th><th>Recommended next step</th></tr></thead><tbody>']
    for label,f in sorted(gaps,key=lambda x:(x[1]["status"]!="fail",-x[1]["weight"])):
        out += ['<tr><td>',safe(label),'<small>',safe(f["id"].replace("_"," ")),' · ',safe(f["status"]),'</small></td><td>',safe(f["evidence"]),'<small>',safe(f.get("source")),' ',safe(f.get("observed_at")),'</small></td><td>Verify with owner and scope remediation.</td></tr>']
    if not gaps: out.append('<tr><td colspan="3">No verified deficiencies in supplied evidence; this does not establish a clean audit.</td></tr>')
    out += ['</tbody></table></div><h2>Proposed 30-day plan</h2><div class="grid"><article class="card"><h3>01 · Validate</h3><p>Confirm business facts, baseline visibility and access.</p></article><article class="card"><h3>02 · Improve</h3><p>Agree on scope and repair confirmed deficiencies.</p></article><article class="card"><h3>03 · Measure</h3><p>Repeat comparable tests and track enquiries.</p></article></div><details><summary>Unverified checks and methodology</summary><p>',safe("; ".join(unknown) or "No unknown checks recorded."),'</p>']
    for item in report["limitations"]: out += ['<p>',safe(item),'</p>']
    out += ['</details><section class="panel cta"><h2>Review your opportunities</h2><p>Discuss the findings and agree on the most appropriate next step. No ranking or lead guarantees.</p><a class="button" href="mailto:dennis@partner.klicksmartai.com">Request an audit review</a></section><footer>KlickSmartAI · Confidential prospect assessment · Human review required before distribution. Noindex is not access control.</footer></main></body></html>']
    return "".join(out)
