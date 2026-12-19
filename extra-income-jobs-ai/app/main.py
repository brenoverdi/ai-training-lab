"""Refresh public job boards and build the local and Pages catalog."""

import argparse
import json
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

from app.clients import alerts, jobicy
from app.services.catalog import clean, refresh
from app.services.schedules import activity, classify, fold

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "boards.json"
ASSETS = ("index.html", "style.css", "app.js", "jobs.js", "collected.js")


def as_job(row, checked, error, now):
    source = row["url"]
    if row.get("end") and datetime.fromisoformat(row["end"].replace("Z", "+00:00")) <= now:
        return None
    eligibility = {"Brasil": "br", "Global": "global"}.get(row["area"], "unknown")
    checked = row.get("checkedAt") or checked
    stale = bool(error) or not checked or now - datetime.fromisoformat(checked) > timedelta(hours=48)
    schedule = row.get("schedule") or "Consulte o anúncio para carga e modalidade"
    inferred, maximum, _ = classify(schedule)
    status = row.get("status") or ("stale" if stale or row.get("sourcePending") else "listed")
    return {
        "id": "feed:" + source,
        "company": row["name"],
        "via": row.get("via"),
        "title": row["title"],
        "track": row.get("track", "ia"),
        "location": {"br": "Brasil indicado na fonte", "global": "Global · confirmar Brasil na fonte",
                     "unknown": "Localização a verificar"}[eligibility],
        "eligibility": eligibility,
        "schedule": schedule,
        "workload": row.get("workload", inferred),
        "hoursMax": row.get("hoursMax", maximum),
        "activity": row.get("activity") or activity(row["title"]),
        "pay": row.get("pay") or None,
        "tags": [],
        "source": source,
        "apply": row.get("apply") or source,
        "requirements": [],
        "summary": row.get("note") or "Consulte a descrição completa na fonte.",
        "checkedAt": checked,
        "status": status,
    }


def listing_key(job):
    employer = re.sub(r"[^a-z0-9]+", " ", fold(job["company"])).strip()
    if employer in {"welo data", "welo global", "welocalize"}:
        employer = "welo"
    title = re.sub(r"[^a-z0-9]+", " ", fold(job["title"])).strip()
    return employer, title, job["eligibility"]


def build(boards, now):
    jobs = {}
    sources = []
    for board in boards.values():
        items = board["items"]
        sources.append({key: board[key] for key in ("name", "url", "checked", "total")} |
                       {"kept": len(items), "error": board.get("error", "")})
        for item in items:
            job = as_job(item, board["checked"], board.get("error"), now)
            if not job:
                continue
            url = urlparse(job["source"])
            key = (url.hostname, url.path.rstrip("/"))
            previous = jobs.get(key)
            if previous is None or (previous["status"] == "stale" and job["status"] == "listed"):
                jobs[key] = job
    direct = {listing_key(job) for job in jobs.values()
              if job["status"] == "listed" and not job["via"]}
    distinct = [job for job in jobs.values() if
                not (job["via"] == "Jobicy" and listing_key(job) in direct)]
    rows = sorted(distinct, key=lambda job: (
        job["status"] == "stale", job["eligibility"] != "br", job["company"], job["title"]
    ))
    return {"checkTime": now.isoformat(), "jobs": rows, "sources": sources}


def write_atomic(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Build from the last local snapshot")
    parser.add_argument("--pages", action="store_true", help="Prepare site/ for GitHub Pages")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    boards = previous if args.offline else refresh(previous, now.isoformat(timespec="seconds"))
    if not args.offline:
        prior_jobicy = previous.get("jobicy", {})
        try:
            boards["jobicy"] = jobicy.fetch(prior_jobicy, now.isoformat(), clean)
        except Exception as exc:
            boards["jobicy"] = dict(
                prior_jobicy or dict(name="Jobicy", url=jobicy.BASE, checked="", total=0, items=[]),
                error=type(exc).__name__)
        allow_alerts = not args.pages or os.getenv("JOBS_PUBLISH_ALERTS") == "true"
        boards.update(alerts.collect(previous, now, enabled=allow_alerts))
    data = build(boards, now)
    for source in data["sources"]:
        print(f'{source["name"]}: {source["kept"]}/{source["total"]} {source["error"]}')
    print(f'{len(data["jobs"])} anúncios únicos dos painéis, '
          f'{sum(job["status"] == "listed" for job in data["jobs"])} com coleta recente.')
    if args.pages and not any(job["status"] == "listed" for job in data["jobs"]):
        raise SystemExit("Nenhum anúncio recém-verificado. Publicação anterior preservada.")
    if not args.offline:
        write_atomic(SNAPSHOT, json.dumps(boards, ensure_ascii=False, indent=2) + "\n")
    write_atomic(ROOT / "collected.js", "window.collectedOpportunities = " +
                 json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    if args.pages:
        site = ROOT / "site"
        site.mkdir(exist_ok=True)
        for name in ASSETS:
            shutil.copyfile(ROOT / name, site / name)


if __name__ == "__main__":
    main()
