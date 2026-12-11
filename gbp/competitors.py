"""Compare manually supplied or permitted local search observations."""
from statistics import median

def compare_competitors(data):
    if not isinstance(data,dict) or not isinstance(data.get("observations"),list):
        raise ValueError("observations must be a list")
    results=[]
    seen=set()
    for row in data["observations"]:
        if not isinstance(row,dict):
            raise ValueError("observation must be an object")
        key=tuple(row.get(k) for k in ("query","point","date","device"))
        if not all(isinstance(v,str) and v.strip() for v in key) or key in seen:
            raise ValueError("unique query, point, date, device required")
        seen.add(key)
        peers=row.get("top_three")
        own=row.get("own")
        if not isinstance(peers,list) or len(peers)!=3 or not isinstance(own,dict):
            raise ValueError("own profile and three observed profiles required")
        if not all(isinstance(p,dict) for p in peers):
            raise ValueError("invalid competitor")
        names=[p.get("name") for p in peers]
        if not all(isinstance(n,str) and n.strip() for n in names) or len(set(names))!=3:
            raise ValueError("three distinct competitor names required")
        gaps={}
        for metric in ("review_count","reviews_last_30_days","reply_rate"):
            vals=[p.get(metric) for p in peers]
            mine=own.get(metric)
            for v in vals+[mine]:
                if v is None:
                    continue
                if type(v) not in (int,float) or not 0<=v or v==float("inf") or (metric=="reply_rate" and v>1) or (metric!="reply_rate" and type(v)!=int):
                    raise ValueError("invalid metric "+metric)
            benchmark=median(vals) if all(v is not None for v in vals) else None
            gaps[metric]={"own":mine,"peer_median":benchmark,"gap":None if mine is None or benchmark is None else benchmark-mine}
        results.append({"query":key[0],"point":key[1],"date":key[2],"device":key[3],"gaps":gaps,"peer_categories":[p.get("primary_category") for p in peers],"own_category":own.get("primary_category")})
    return {"observations":results,"note":"Compare observations at identical search context. Category gaps require relevance review; distance is not a controllable optimization."}
