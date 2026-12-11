"""Compare owner-supplied equal-length periods, without imputing missing values."""
def compare(data):
    if not isinstance(data, dict):
        raise ValueError("metrics input must be an object")
    days = data.get("days_per_period")
    if type(days) is not int or days < 1:
        raise ValueError("days_per_period must be a positive integer")
    current, previous = data.get("current"), data.get("previous")
    if not isinstance(current, dict) or not isinstance(previous, dict):
        raise ValueError("current and previous must be objects")
    out = {}
    for key in ("website_clicks","call_clicks","direction_requests","qualified_enquiries"):
        a, b = current.get(key), previous.get(key)
        for n in (a,b):
            if n is not None and (type(n) is not int or n < 0):
                raise ValueError("metric values must be nonnegative integers or null")
        out[key] = {"current":a,"previous":b,"delta":None if a is None or b is None else a-b,"percent_change":None if a is None or b in (None,0) else round(100*(a-b)/b,2)}
    return {"days_per_period":days,"metrics":out,"note":"Clicks are not completed calls or sales. Qualified enquiries must be deduplicated and attributed externally."}
