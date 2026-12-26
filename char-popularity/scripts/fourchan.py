"""4chan boards via FoolFuuka archive search APIs: /a/ (desuarchive), /v/ /vg/ (arch.b4k.dev).

Two steps, so that ranks come from exact counts, not from a sample:
  1. sample:  every day of the month, the posts of one hour (hour rotates by day so all hours are covered),
              first PAGES pages (25 posts each). Names are recognised with namematch.en_hits.
              -> candidates = characters seen >= 2 times in the month's sample (or in a neighbouring month).
  2. count:   for every candidate, the exact number of posts in the whole month whose text contains the
              name (meta.total_found of a text search). Also the month's total posts.
Months are UTC; FoolFuuka takes US Eastern time strings, so boundaries are converted.
Output: data/raw/fourchan/<board>.json
  {"total": {month: n}, "sample": {month: {"posts": n, "hours": [...], "hits": {tag: n}}},
   "count": {month: {tag: [n, query]}}, "meta": {...}}
usage: python fourchan.py a|v|vg [sample|count|all] [--from YYYY-MM --to YYYY-MM] [--pages 4] [--cand 100] [--smoke]
Parallel runs: each --from/--to range writes its own file (<board>_<from>_<to>.json; the range starting at the
board's first month keeps <board>.json). Candidates look at neighbouring months across all range files.
2026-12-20: sample pages per hour 8 -> 4 and candidates 200 -> 100 to finish in time; months sampled earlier
with 8 pages keep their larger sample (candidates only; counts are exact either way).
"""
import collections
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from common import BROWSER_UA, RAW, Guarded, load_json, months, run_guarded, save_json

BOARD = sys.argv[1]
STEP = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "all"
SMOKE = "--smoke" in sys.argv
HOST = {"a": "https://desuarchive.org", "v": "https://arch.b4k.dev", "vg": "https://arch.b4k.dev"}[BOARD]
API = HOST + "/_/api/chan/search/"
PAGES = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 4
MAX_CAND = int(sys.argv[sys.argv.index("--cand") + 1]) if "--cand" in sys.argv else 100
ET = ZoneInfo("America/New_York")
FROM = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else None
TO = sys.argv[sys.argv.index("--to") + 1] if "--to" in sys.argv else None
# a range that starts at the board's first month keeps the original file (earlier progress); others get their own
OUT = os.path.join(RAW, "fourchan", f"{BOARD}.json" if FROM in (None, "2014-12", "2015-10", "2019-08") else f"{BOARD}_{FROM}_{TO}.json")
http = Guarded(f"fourchan_{BOARD}", min_interval=2.0, ua=BROWSER_UA)
FIRST = {"a": "2014-12", "v": "2015-10", "vg": "2019-08"}[BOARD]


def et(dt_utc):
    return dt_utc.astimezone(ET).strftime("%Y-%m-%d %H:%M:%S")


def search(start, end, page=1, text=None):
    p = {"boards": BOARD, "start": et(start), "end": et(end), "page": page}
    if text:
        p["text"] = text
    j = http.get(API, p).json()
    if "error" in j:
        return 0, []
    posts = []
    for k, v in j.items():
        if k != "meta" and isinstance(v, dict):
            posts += v.get("posts", [])
    return int(j.get("meta", {}).get("total_found", 0)), posts


def month_dt(m):
    y, mo = map(int, m.split("-"))
    return datetime(y, mo, 1, tzinfo=timezone.utc), datetime(y + (mo == 12), mo % 12 + 1, 1, tzinfo=timezone.utc)


def do_sample(st, m):
    from namematch import en_hits
    a, b = month_dt(m)
    hits, n, hours = collections.Counter(), 0, []
    day, i = a, 0
    while day < b and (not SMOKE or i < 2):
        h = (i * 7) % 24
        s = day + timedelta(hours=h)
        for page in range(1, PAGES + 1):
            _, posts = search(s, s + timedelta(hours=1), page)
            for p in posts:
                n += 1
                hits.update(en_hits(f"{p.get('title') or ''} {p.get('comment') or ''}"))
            if len(posts) < 25:
                break
        hours.append(s.strftime("%Y-%m-%dT%H"))
        day += timedelta(days=1)
        i += 1
    st["sample"][m] = {"posts": n, "hours": hours, "hits": dict(hits)}


def query_for(tag):
    from namematch import BASE, QUAL
    name = BASE.get(tag)
    q = QUAL.get(tag) or set()
    return f'"{name}"' + (" " + sorted(q, key=len)[-1] if q else "")


def all_samples(st):
    """Samples from every range file of this board, so a range's first and last month see their neighbours."""
    import glob
    out = {}
    for f in glob.glob(os.path.join(RAW, "fourchan", f"{BOARD}*.json")):
        if os.path.basename(f) in (f"{BOARD}.json",) or os.path.basename(f).startswith(f"{BOARD}_"):
            out.update(load_json(f, {}).get("sample", {}))
    out.update(st["sample"])
    return out


def candidates(st, m, ms):
    allm = months()
    i = allm.index(m)
    samp = all_samples(st)
    c = collections.Counter()
    for mm in allm[max(0, i - 1): i + 2]:
        for t, n in samp.get(mm, {}).get("hits", {}).items():
            if n >= 2:
                c[t] += n if mm == m else 0.5 * n
    return [t for t, _ in c.most_common(MAX_CAND)]


def main():
    st = load_json(OUT, {"total": {}, "sample": {}, "count": {}, "meta": {
        "board": BOARD, "host": HOST, "pages_per_hour": PAGES, "max_candidates": MAX_CAND, "tz": "UTC months"}})
    ms = [m for m in months() if m >= FIRST and (FROM is None or m >= FROM) and (TO is None or m <= TO)]
    if SMOKE:
        ms = ["2020-01"]
    if STEP in ("sample", "all"):
        for m in ms:
            if m not in st["total"]:
                a, b = month_dt(m)
                st["total"][m] = search(a, b)[0]
            if m not in st["sample"] or SMOKE:
                do_sample(st, m)
                print(m, "total", st["total"][m], "sample", st["sample"][m]["posts"],
                      "names", len(st["sample"][m]["hits"]), flush=True)
                if not SMOKE:
                    save_json(OUT, st)
                    http.log.save()
    if STEP in ("count", "all"):
        for m in ms:
            a, b = month_dt(m)
            done = st["count"].setdefault(m, {})
            cands = candidates(st, m, ms)[: (5 if SMOKE else MAX_CAND)]
            for t in cands:
                if t in done:
                    continue
                q = query_for(t)
                done[t] = [search(a, b, text=q)[0], q]
            if not SMOKE:
                save_json(OUT, st)
                http.log.save()
            top = sorted(done.items(), key=lambda x: -x[1][0])[:5]
            print(m, "counted", len(done), top, flush=True)
    if SMOKE:
        # phrase check: quoted name should not exceed its first word alone
        a, b = month_dt("2020-01")
        print("phrase check", search(a, b, text='"hatsune miku"')[0], "<=", search(a, b, text="hatsune")[0])
    print("done", http.log.requests, "requests")


run_guarded(main)
