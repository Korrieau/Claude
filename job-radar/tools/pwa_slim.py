#!/usr/bin/env python3
"""Keep job-radar/pwa/data/jobs.json small so the phone app keeps opening fast as postings pile up.

The phone app reads the full posting text from data/body/<id>.json when a posting is opened, so jobs.json
does not need to carry it twice:
  1. `bx` (posting text copied in for the detail screen) is dropped when data/body/<id>.json exists.
  2. Postings closed more than CLOSED_DAYS ago also drop raw/duties/quals/prefs when the body file exists
     (open postings keep them: scoring and filters read them).
Nothing is deleted: every posting stays in the list (saved postings keep working).

usage: python3 job-radar/tools/pwa_slim.py      (rewrites pwa/data/jobs.json in place)
Called by tools/collect/actions_collect.py and tools/export_pwa.py before they write jobs.json.
"""
import datetime, json, re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
DATA = R / "pwa" / "data"
CLOSED_DAYS = 30
HEAVY = ("raw", "duties", "quals", "prefs")


def closed_on(j):
    for v in (j.get("deadline_date"), j.get("checked"), j.get("deadline")):
        m = re.search(r"\d{4}-\d{2}-\d{2}", str(v or ""))
        if m:
            return m.group(0)
    return ""


def slim(jobs, body_dir=DATA / "body", today=None):
    have = {p.stem for p in Path(body_dir).glob("*.json")}
    cut = ((today and datetime.date.fromisoformat(today)) or datetime.date.today()) - datetime.timedelta(days=CLOSED_DAYS)
    n_bx = n_old = 0
    for j in jobs:
        if j.get("id") not in have:
            continue
        if j.pop("bx", None) is not None:
            n_bx += 1
        if j.get("closed") and closed_on(j) and closed_on(j) < cut.isoformat():
            if any(j.pop(k, None) for k in HEAVY):
                n_old += 1
    return {"bx_dropped": n_bx, "old_closed_slimmed": n_old}


def main():
    f = DATA / "jobs.json"
    jobs = json.loads(f.read_text("utf-8"))
    before = f.stat().st_size
    info = slim(jobs)
    f.write_text(json.dumps(jobs, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(json.dumps({**info, "kb_before": before // 1024, "kb_after": f.stat().st_size // 1024}))


if __name__ == "__main__":
    main()
