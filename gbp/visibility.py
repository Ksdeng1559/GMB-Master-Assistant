"""Offline analysis of captured AI answers; proxies never count as observations."""
from collections import Counter

def summarize(data):
    if not isinstance(data, dict) or not isinstance(data.get("captures"), list):
        raise ValueError("captures must be a list")
    counts = Counter({s:0 for s in ("cited","mentioned","absent","not_observed")})
    seen = set()
    for row in data["captures"]:
        if not isinstance(row, dict):
            raise ValueError("capture must be an object")
        key = tuple(row.get(k) for k in ("engine","query","location","date","run_id"))
        if not all(isinstance(x,str) and x.strip() for x in key) or key in seen:
            raise ValueError("capture keys must be unique nonempty strings")
        seen.add(key)
        state = row.get("state")
        if state not in counts:
            raise ValueError("invalid capture state")
        kind = row.get("kind")
        if kind not in ("direct","proxy","failed"):
            raise ValueError("invalid capture kind")
        if kind != "direct":
            state = "not_observed"
        elif state != "not_observed" and not row.get("evidence_ref"):
            raise ValueError("direct observed answers require evidence_ref")
        counts[state] += 1
    observed = counts["cited"] + counts["mentioned"] + counts["absent"]
    return {"counts":dict(counts),"observed":observed,"visibility_rate":round((counts["cited"]+counts["mentioned"])/observed,4) if observed else None,"citation_rate":round(counts["cited"]/observed,4) if observed else None,"note":"Sample of captured answers only; no ranking guarantee."}
