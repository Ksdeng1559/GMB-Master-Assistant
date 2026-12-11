"""Offline semantic clustering of supplied embeddings and search evidence."""
import math
import unicodedata
from urllib.parse import urlsplit

WEIGHTS = {"commercial":25,"evidence":20,"competition":15,"demand":15,"aio":15,"local":10}

def normalized(s):
    if not isinstance(s,str) or not s.strip():
        raise ValueError("expected nonempty string")
    return " ".join(unicodedata.normalize("NFKC",s).casefold().split())

def vector(v):
    if not isinstance(v,list) or not v or any(type(x) not in (int,float) or not math.isfinite(x) for x in v):
        raise ValueError("embedding must be a finite nonempty numeric vector")
    norm=math.hypot(*v)
    if not norm or not math.isfinite(norm):
        raise ValueError("invalid embedding norm")
    return [x/norm for x in v]

def urlset(values):
    if not isinstance(values,list):
        raise ValueError("serp_urls must be a list")
    out=set()
    for u in values:
        if not isinstance(u,str):
            raise ValueError("invalid URL")
        p=urlsplit(u)
        if p.scheme not in ("http","https") or not p.hostname or p.username or p.password:
            raise ValueError("invalid URL")
        out.add((p.hostname.lower(),p.path.rstrip("/") or "/"))
    return out

def cluster(data):
    if not isinstance(data,dict) or not isinstance(data.get("queries"),list):
        raise ValueError("queries must be a list")
    model=data.get("embedding_model")
    normalized(model)
    threshold=data.get("similarity_threshold",.85)
    if type(threshold) not in (int,float) or not 0<threshold<=1:
        raise ValueError("similarity_threshold must be in (0,1]")
    rows=[]
    seen=set()
    dimension=None
    for raw in data["queries"]:
        if not isinstance(raw,dict):
            raise ValueError("query must be an object")
        q=normalized(raw.get("query"))
        intent=normalized(raw.get("intent"))
        if intent not in ("informational","commercial","transactional","navigational","urgent"):
            raise ValueError("unknown intent")
        market=normalized(raw.get("market"))
        key=(q,intent,market)
        v=vector(raw.get("embedding"))
        if dimension is None:
            dimension=len(v)
        if len(v)!=dimension:
            raise ValueError("embedding dimension mismatch")
        urls=urlset(raw.get("serp_urls",[]))
        scores=raw.get("scores",{})
        if not isinstance(scores,dict) or any(k not in WEIGHTS or type(x) not in (int,float) or not 0<=x<=1 for k,x in scores.items()):
            raise ValueError("scores must use known dimensions and values in [0,1]")
        evidence=raw.get("evidence_ref")
        if scores and (not isinstance(evidence,str) or not evidence.strip()):
            raise ValueError("scores require an evidence reference")
        if key in seen:
            raise ValueError("duplicate normalized query; consolidate evidence upstream")
        seen.add(key)
        rows.append({"key":key,"query":raw["query"],"v":v,"urls":urls,"scores":scores,"evidence_ref":evidence})
    rows.sort(key=lambda r:r["key"])
    groups=[]
    def compatible(a,b):
        if a["key"][1:]!=b["key"][1:]:
            return False
        sim=sum(x*y for x,y in zip(a["v"],b["v"]))
        if sim+1e-12<threshold:
            return False
        if a["urls"] and b["urls"]:
            return len(a["urls"]&b["urls"])/len(a["urls"]|b["urls"])>=.25
        return True
    for row in rows:
        for group in groups:
            if all(compatible(row,other) for other in group):
                group.append(row)
                break
        else:
            groups.append([row])
    out=[]
    for i,g in enumerate(groups,1):
        complete=all(set(r["scores"])==set(WEIGHTS) for r in g)
        priority=round(sum(sum(WEIGHTS[k]*r["scores"][k] for k in WEIGHTS) for r in g)/len(g),2) if complete else None
        evidence_gate=all(r["scores"].get("evidence",0)>0 for r in g)
        out.append({"cluster_id":f"SEM-{i:03d}","representative_query":g[0]["query"],"intent":g[0]["key"][1],"market":g[0]["key"][2],"queries":[r["query"] for r in g],"evidence_refs":sorted({r["evidence_ref"] for r in g if isinstance(r["evidence_ref"],str)}),"priority_score":priority,"serp_evidence_complete":all(bool(r["urls"]) for r in g),"page_decision":"review_existing_pages" if evidence_gate else "hold_for_capability_evidence","publication_state":"pending_human_review"})
    return {"embedding_model":model,"similarity_threshold":threshold,"clusters":out,"query_count":len(rows),"note":"Deterministic greedy complete-link grouping; not a ranking prediction. IDs are run-local. Scores are supplied judgments, not measured demand."}
