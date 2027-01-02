"""Fixed character traits (gender, hair, eyes, ears, outfit, ...) without Danbooru: one lookup per character.

A character's look does not change by month, so one sample of its pictures is enough. For each character tag used
in the report (report/data/explore-*.json), fetch up to 100 recent "solo" posts from Safebooru (a Gelbooru-family
booru that uses the same tag names as Danbooru, safe-rated only) and count the general tags. A tag's share = posts
carrying it / posts sampled. If fewer than 20 solo posts exist, the sample is filled with non-solo posts.

Output (shared): /mnt/project-files/char-popularity-raw/char_traits.json
  {tag: {"n": posts sampled, "solo": bool, "tags": [[name, share], ...share >= 0.1], "src": "safebooru", "fetched": iso}}
Runs in chunks (--minutes, default 10) and resumes from the saved file.
usage: python char_traits.py [--minutes 10] [--smoke]
"""
import glob
import json
import os
import sys
import time
from collections import Counter

from common import Guarded, load_json, now_utc, run_guarded, save_json

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = "/mnt/project-files/char-popularity-raw"
OUT = os.path.join(SHARED, "char_traits.json")
SMOKE = "--smoke" in sys.argv
MINUTES = float(sys.argv[sys.argv.index("--minutes") + 1]) if "--minutes" in sys.argv else 10.0
API = "https://safebooru.org/index.php"
http = Guarded("char_traits", min_interval=1.0)


def wanted():
    tags = set()
    for f in glob.glob(os.path.join(HERE, "..", "report", "data", "explore-*.json")):
        with open(f, encoding="utf-8") as fh:
            tags |= {r[0] for r in json.load(fh)["chars"]}
    if not tags:
        raise SystemExit("no character list: run analysis_lifecycle.py first (report/data/explore-*.json missing)")
    return tags


def posts(q):
    r = http.get(API, {"page": "dapi", "s": "post", "q": "index", "json": 1, "limit": 100, "tags": q})
    try:
        d = r.json()
    except ValueError:
        return []
    return d if isinstance(d, list) else []


def fetch(tag):
    ps = posts(f"{tag} solo")
    solo = len(ps) >= 20
    if not solo:
        seen = {p.get("id") for p in ps}
        ps += [p for p in posts(tag) if p.get("id") not in seen][: 100 - len(ps)]
    cnt = Counter()
    for p in ps:
        cnt.update(set(str(p.get("tags", "")).split()) - {tag})
    n = len(ps)
    tags = [[t, round(c / n, 3)] for t, c in cnt.most_common() if n and c / n >= 0.1]
    return {"n": n, "solo": solo, "tags": tags, "src": "safebooru", "fetched": now_utc()}


def main():
    os.makedirs(SHARED, exist_ok=True)
    st = load_json(OUT, {})
    todo = ["frieren", "shiroko_(blue_archive)", "hatsune_miku"] if SMOKE else sorted(wanted() - set(st))
    print("to fetch", len(todo), "done", len(st), flush=True)
    t0 = time.time()
    for i, t in enumerate(todo):
        st[t] = fetch(t)
        if SMOKE:
            print(t, st[t]["n"], st[t]["solo"], st[t]["tags"][:15])
        elif i % 100 == 99:
            save_json(OUT, st)
            http.log.save()
        if not SMOKE and time.time() - t0 > MINUTES * 60:
            break
    if not SMOKE:
        save_json(OUT, st)
        http.log.save()
        left = len(wanted() - set(st))
        print("saved", len(st), "left", left, flush=True)
        if left == 0:
            print("ALL DONE", flush=True)


run_guarded(main)
