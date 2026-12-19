"""Jobicy public feed with attribution and explicit closure checks."""
from urllib.parse import urlencode, urlsplit

from app.clients.boards import get
from app.services.schedules import activity, classify

BASE = "https://jobicy.com/api/jobs"
QUERY = {"geo": "brazil", "type": "part-time,contract", "count": 100}


def fetch(previous, now, clean):
    current = {}
    cursor = None
    seen = set()
    total = 0
    for _ in range(10):
        params = dict(QUERY, cursor=cursor) if cursor else QUERY
        page = get(BASE + "?" + urlencode(params))
        if page.get("success") is False or not isinstance(page.get("jobs"), list):
            raise ValueError("Invalid Jobicy feed")
        for row in page["jobs"]:
            total += 1
            item = normalize(row, clean, now)
            if item:
                current[item["externalId"]] = item
        cursor = page.get("nextCursor")
        if not page.get("hasMore"):
            break
        if not cursor or cursor in seen:
            raise ValueError("Invalid Jobicy cursor")
        seen.add(cursor)
    else:
        raise ValueError("Incomplete Jobicy pagination")

    older = {row["externalId"]: row for row in previous.get("items", [])
             if row.get("externalId") and row["externalId"] not in current}
    ids = list(older)
    for start in range(0, len(ids), 100):
        chunk = ids[start:start + 100]
        try:
            response = get(BASE + "/status?" + urlencode({"ids": ",".join(chunk)}))
            if response.get("success") is False or not isinstance(response.get("jobs"), list):
                raise ValueError("Invalid Jobicy status")
            states = {str(item["id"]): item["status"] for item in response["jobs"]}
        except Exception:
            states = {}
        for ident in chunk:
            state = states.get(ident)
            if state == "closed":
                continue
            row = older[ident]
            current[ident] = dict(row, checkedAt=now if state == "active" else row.get("checkedAt", ""),
                                  sourcePending=state != "active")
    return dict(name="Jobicy", url=BASE, checked=now, total=total, items=list(current.values()))


def normalize(row, clean, now):
    url = urlsplit(row.get("url", ""))
    if url.scheme != "https" or url.netloc != "jobicy.com" or not url.path.startswith("/jobs/"):
        return None
    title = clean(row.get("jobTitle"))
    body = clean(row.get("jobDescription"))
    category = activity(title)
    if category == "other":
        return None
    label = ", ".join(row.get("jobType", []))
    workload, limit, evidence = classify(body, label)
    if workload == "full_time":
        return None
    geo = clean(row.get("jobGeo"))
    brazil = any(place.strip().casefold() in ("brazil", "brasil") for place in geo.split(","))
    return dict(externalId=str(row["id"]), name=clean(row.get("companyName")) or "Jobicy",
                via="Jobicy", title=title, url=url.geturl(), area="Brasil" if brazil else "Global",
                activity=category, track="part-time", workload=workload, hoursMax=limit,
                schedule=evidence or (label + " · carga não informada"), pay="",
                note=clean(row.get("jobExcerpt"))[:220], end=row.get("expiryDate") or "", checkedAt=now)
