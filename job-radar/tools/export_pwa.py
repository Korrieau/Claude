#!/usr/bin/env python3
"""Export a Job Radar DB dump (ArtifactData list out_dir layout) to static JSON for the PWA.

usage: python3 export_pwa.py EXPORT_DIR [OUT_DIR]
       python3 export_pwa.py --fill-bodies BODYPACKS_DIR [OUT_DIR]   (only add posting text to an existing jobs.json)
  EXPORT_DIR has jobs/ jobpacks/ watch/ watchpacks/ news/ meta/ (companies/ and bodypacks/ optional)
  Postings whose text lives only in bodypacks (rb) get their 600-char excerpt and duties/quals/prefs from there,
  so the PWA detail screen is never empty.
  OUT_DIR defaults to ../pwa/data
Never reads profile/status. Drops closed postings older than 30 days and keeps
only a 600-char excerpt of each posting's raw text.
"""
import json, re, sys, datetime
from pathlib import Path

RAW_MAX = 600
CLOSED_DAYS = 30
BIG_DROP = ("body", "bodies", "html")


def docs(root, name):
    d = Path(root) / name
    out = []
    if d.is_dir():
        for f in sorted(d.glob("*.json")):
            try:
                out.append((f.stem, json.loads(f.read_text("utf-8"))))
            except Exception as e:
                print("skip", f, e, file=sys.stderr)
    return out


def merge(root, single, packs):
    m = {}
    for _, p in docs(root, packs):
        for k, v in (p.get("items") or {}).items():
            m[k] = {"id": k, **v}
    for k, v in docs(root, single):
        m[k] = {"id": k, **v}
    return list(m.values())


LIST_MAX, ITEM_MAX = 10, 200


def bodies_of(d):
    m = {}
    for f in sorted(Path(d).glob("*.json")):
        try:
            x = json.loads(f.read_text("utf-8"))
        except Exception as e:
            print("skip", f, e, file=sys.stderr); continue
        m.update((x.get("data", x).get("items") or {}))
    return m


def fill_body(j, b):
    """Posting text for the detail screen only, kept in its own field `bx` so scoring and filters
    (which read raw/quals) give the same results as before."""
    if not b:
        return
    bx = {}
    if not j.get("raw") and isinstance(b.get("raw"), str):
        bx["raw"] = b["raw"][:RAW_MAX]
    for k in ("duties", "quals", "prefs"):
        if not j.get(k) and b.get(k):
            bx[k] = [str(x)[:ITEM_MAX] for x in b[k][:LIST_MAX]]
    if bx:
        j["bx"] = bx


def fill_only(bdir, out):
    bodies = bodies_of(bdir)
    f = out / "jobs.json"
    jobs = json.loads(f.read_text("utf-8"))
    for j in jobs:
        fill_body(j, bodies.get(j["id"]))
    f.write_text(json.dumps(jobs, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print("jobs", len(jobs), f.stat().st_size // 1024, "KB", "bodies", len(bodies))


def main():
    if sys.argv[1] == "--fill-bodies":
        out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parent.parent / "pwa" / "data"
        return fill_only(sys.argv[2], out)
    root = sys.argv[1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "pwa" / "data"
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today()
    cutoff = (today - datetime.timedelta(days=CLOSED_DAYS)).isoformat()

    bodies = bodies_of(Path(root) / "bodypacks") if (Path(root) / "bodypacks").is_dir() else {}
    jobs = []
    for j in merge(root, "jobs", "jobpacks"):
        if j.get("closed") and str(j.get("checked") or j.get("deadline_date") or "0000") < cutoff:
            continue
        for k in BIG_DROP:
            j.pop(k, None)
        # privacy: reqs[].reason/status and needs[].detail are judgments about the user's own career
        j["reqs"] = [{k: v for k, v in r.items() if k not in ("reason", "status")} for r in j.get("reqs") or []]
        for n in j.get("needs") or []:
            n["detail"] = ""
            n["title"] = re.sub(r"\s*\(현재[^)]*\)", "", n.get("title") or "")
        if isinstance(j.get("raw"), str):
            j["raw"] = j["raw"][:RAW_MAX]
        fill_body(j, bodies.get(j["id"]))
        jobs.append(j)

    # keep postings found by the GitHub Actions collector that the DB does not have yet (same id or url -> DB wins)
    prev = out / "jobs.json"
    if prev.exists():
        ids = {j["id"] for j in jobs}
        urls = {(j.get("url") or "").rstrip("/") for j in jobs}
        for j in json.loads(prev.read_text("utf-8")):
            if j.get("via") == "actions" and j["id"] not in ids and (j.get("url") or "").rstrip("/") not in urls:
                jobs.append(j)

    watch = merge(root, "watch", "watchpacks")
    news = [{"id": k, **v} for k, v in docs(root, "news")]
    companies = [{"id": k, **v} for k, v in docs(root, "companies")]
    meta = dict(next((v for k, v in docs(root, "meta") if k == "collect"), {}))
    for k in ("queued_at", "stage", "pct"):
        meta.pop(k, None)
    meta["exported_at"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    import pwa_slim  # same folder: drop text the phone app already has in data/body
    print("slim", pwa_slim.slim(jobs, out / "body"))
    for name, val in (("jobs", jobs), ("watch", watch), ("news", news), ("companies", companies), ("meta", meta)):
        (out / f"{name}.json").write_text(json.dumps(val, ensure_ascii=False, separators=(",", ":")), "utf-8")
        print(name, len(val) if isinstance(val, list) else 1, (out / f"{name}.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
