"""Evidence-backed five-dimension readiness report; no network calls."""
from html import escape

RUBRICS = {
    "local_seo": {"nap_consistency":20,"local_service_content":25,"service_area_accuracy":15,"local_citations":15,"map_visibility":25},
    "aio": {"indexability":25,"answer_content":25,"original_expertise":20,"google_ai_overview_visibility":30},
    "geo": {"entity_consistency":20,"source_authority":20,"citation_ready_content":25,"generative_engine_visibility":35},
    "technical_seo": {"destination_access":20,"crawlability":15,"internal_links":15,"metadata":10,"headings":10,"structured_data":10,"mobile_performance":15,"accessibility":5},
    "gmb_optimization": {"name":10,"category":15,"phone":10,"website":10,"hours":10,"description":10,"services":10,"photos":5,"location":20},
}

def rate(checks, rubric):
    if not isinstance(checks, dict):
        raise ValueError("dimension evidence must be an object")
    earned = covered = 0
    findings = []
    for key, weight in rubric.items():
        item = checks.get(key, {})
        if not isinstance(item, dict):
            raise ValueError("check must be an object")
        status = item.get("status", "unknown")
        if status not in ("pass","partial","fail","unknown","not_applicable"):
            raise ValueError("invalid check status")
        evidence = item.get("evidence", "")
        if status != "unknown" and (not isinstance(evidence,str) or not evidence.strip()):
            raise ValueError("evidence required for " + key)
        if status in ("pass","partial","fail"):
            covered += weight
            earned += weight * {"pass":1,"partial":0.5,"fail":0}[status]
        findings.append({"id":key,"weight":weight,"status":status,"evidence":evidence,
                         "source":item.get("source"),"observed_at":item.get("observed_at")})
    applicable = sum(f["weight"] for f in findings if f["status"] != "not_applicable")
    coverage = round(100*covered/applicable) if applicable else 0
    score = round(100*earned/covered) if covered else None
    grade = "unverified" if coverage < 70 or score is None else (
        "strong" if score >= 85 else "adequate" if score >= 70 else "needs_work" if score >= 50 else "critical")
    return {"score":score,"coverage_pct":coverage,"rating":grade,"findings":findings,
            "score_type":"observed_readiness_heuristic"}

def dossier(data):
    if not isinstance(data,dict) or not isinstance(data.get("businesses"),list):
        raise ValueError("businesses must be a list")
    rows = []
    for business in data["businesses"]:
        if not isinstance(business,dict) or not isinstance(business.get("name"),str) or not business["name"].strip():
            raise ValueError("business name required")
        evidence = business.get("evidence",{})
        if not isinstance(evidence,dict):
            raise ValueError("evidence must be an object")
        ratings = {key:rate(evidence.get(key,{}),rubric) for key,rubric in RUBRICS.items()}
        rows.append({"name":business["name"],"ratings":ratings,
                     "legacy_website_score":business.get("legacy_website_score"),
                     "legacy_gbp_score":business.get("legacy_gbp_score")})
    return {"schema_version":"2.0","businesses":rows,"limitations":[
        "Internal readiness ratings, not Google scores or ranking predictions.",
        "Unknown evidence is excluded from the observed score; coverage below 70% is unverified.",
        "AIO and GEO visibility require dated, engine-specific query observations; schema absence alone is not failure."
    ]}

def render_html(report):
    labels = {"local_seo":"Local SEO","aio":"AIO","geo":"GEO","technical_seo":"Technical SEO","gmb_optimization":"GMB optimization"}
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><title>Five-dimension audit dossier</title><style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:1rem}table{border-collapse:collapse;width:100%}td,th{padding:.7rem;border:1px solid #ccc;text-align:left}small{display:block}</style><h1>Five-dimension audit dossier</h1><table><thead><tr><th>Business</th>']
    out.extend("<th>"+label+"</th>" for label in labels.values())
    out.append("</tr></thead><tbody>")
    for row in report["businesses"]:
        out.append("<tr><th>"+escape(row["name"])+"</th>")
        for key in labels:
            rating = row["ratings"][key]
            score = "N/A" if rating["score"] is None else str(rating["score"])+"/100"
            out.append("<td>"+score+"<small>"+rating["rating"]+" · "+str(rating["coverage_pct"])+"% coverage</small></td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    for row in report["businesses"]:
        out.append("<h2>"+escape(row["name"])+"</h2>")
        for key,label in labels.items():
            out.append("<h3>"+label+"</h3><ul>")
            for finding in row["ratings"][key]["findings"]:
                out.append("<li>"+escape(finding["id"])+": "+finding["status"]+" — "+escape(str(finding["evidence"]))+"</li>")
            out.append("</ul>")
    out.extend("<p>"+escape(x)+"</p>" for x in report["limitations"])
    out.append("</html>")
    return "".join(out)
