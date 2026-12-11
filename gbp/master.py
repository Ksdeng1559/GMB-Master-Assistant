"""Unified offline audit; observed visibility is distinct from readiness."""
from .three_score import three_score, evidence_score
from .visibility import summarize
from .competitors import compare_competitors

ENGINES = ("chatgpt", "google_ai_overviews", "perplexity", "gemini")
READINESS = {"entity":15,"content":15,"accessibility":10}
LOCAL = {"maps":50,"organic":50}

def local_visibility(rows):
    if not isinstance(rows,list):
        raise ValueError("local_observations must be a list")
    seen = set()
    channels = {k:[] for k in LOCAL}
    for row in rows:
        if not isinstance(row,dict):
            raise ValueError("local observation must be an object")
        key = tuple(row.get(k) for k in ("channel","query","point","date","device","run_id"))
        if not all(isinstance(x,str) and x.strip() for x in key) or key in seen or key[0] not in LOCAL:
            raise ValueError("unique local observation context required")
        seen.add(key)
        if row.get("kind") not in ("direct","proxy","failed"):
            raise ValueError("invalid observation kind")
        if row["kind"] != "direct" or row.get("state") == "not_observed":
            continue
        if not row.get("evidence_ref"):
            raise ValueError("direct local observation requires evidence")
        state = row.get("state")
        if state not in ("present","absent"):
            raise ValueError("invalid local state")
        channels[key[0]].append(state == "present")
    rates = {k:sum(v)/len(v) if v else None for k,v in channels.items()}
    return {"score":round(sum(LOCAL[k]*rates[k] for k in LOCAL)) if all(v is not None for v in rates.values()) else None,
            "rates":rates,"observed":{k:len(v) for k,v in channels.items()},
            "coverage_pct":sum(LOCAL[k] for k,v in rates.items() if v is not None),
            "note":"Maps top 3 and organic top 10 presence on fixed unbranded queries; operator verifies."}

def aio_visibility(captures, readiness):
    overall = summarize({"captures":captures})
    if any(r["engine"] not in ENGINES for r in captures):
        raise ValueError("unsupported engine; use canonical engine IDs")
    engines = {e:summarize({"captures":[r for r in captures if r["engine"]==e]}) for e in ENGINES}
    covered = [v for v in engines.values() if v["observed"]]
    visibility = sum(v["visibility_rate"]*10 for v in covered)
    citations = sum(v["citation_rate"]*5 for v in covered)
    # evidence_score expects 100 total weight; use normalized readiness weights
    ready = evidence_score(readiness,{"entity":37.5,"content":37.5,"accessibility":25})
    readiness_points = ready["observed_points"]*0.4
    complete = len(covered)==4 and ready["coverage_pct"]==100
    return {"score":round(visibility+citations+readiness_points) if complete else None,
            "visibility_points":round(visibility,2),"citation_points":round(citations,2),
            "readiness_points":round(readiness_points,2),"coverage_pct":len(covered)*15+ready["coverage_pct"]*0.4,
            "engines":engines,"overall":overall,"readiness":ready,
            "note":"40 observed mention points + 20 observed citation points + 40 readiness points; equal engine weighting; unknowns not zeros."}

def master_audit(data):
    result = three_score(data)
    result["schema_version"]="2.1"
    result["local_search_visibility"]=local_visibility(data.get("local_observations",[]))
    result["aio_geo"]=aio_visibility(data.get("captures",[]),data.get("aio_readiness",{}))
    result["competitors"]=compare_competitors({"observations":data.get("competitor_observations",[])})
    result["audit_complete"]=all(x is not None for x in (
        result["gbp_health"],result["website_health"]["score"],result["sales_opportunity"]["score"],
        result["local_search_visibility"]["score"],result["aio_geo"]["score"]))
    if not result["audit_complete"]:
        result["priority"]="hold"
    return result
