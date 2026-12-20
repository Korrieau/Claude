"""Character attributes from Danbooru general tags, for every character in any site ranking.

For each character tag, Danbooru's related_tag endpoint (category=general) returns the general tags that
co-occur most with it, with frequency = share of the character's posts carrying that tag. This gives
gender (1girl/1boy), hair and eye colour, animal ears, outfit, body and archetype tags without hand labels.

Output (shared, survives container stops): /mnt/project-files/char-popularity-raw/danbooru_attrs.json
  {tag: {"post_count": n, "tags": [[name, frequency], ...top 80], "fetched": iso}}
Runs in chunks: stops after --minutes (default 10) and resumes from the saved file.
usage: python danbooru_attrs.py [--minutes 10] [--smoke]
"""
import csv
import glob
import os
import sys
import time

from common import RAW, Guarded, load_json, now_utc, run_guarded, save_json

SHARED = "/mnt/project-files/char-popularity-raw"
OUT = os.path.join(SHARED, "danbooru_attrs.json")
SMOKE = "--smoke" in sys.argv
MINUTES = float(sys.argv[sys.argv.index("--minutes") + 1]) if "--minutes" in sys.argv else 10.0
TOP = 80
http = Guarded("danbooru_attrs", min_interval=1.0)


def wanted():
    tags = set()
    for f in glob.glob(os.path.join(os.path.dirname(RAW), "standard", "*.csv")):
        with open(f, encoding="utf-8") as fh:
            tags |= {r["character"] for r in csv.DictReader(fh) if r.get("character")}
    master = os.path.join(os.path.dirname(RAW), "csv", "character-master.csv")
    if os.path.exists(master):
        with open(master, encoding="utf-8") as fh:
            tags |= {r["tag"] for r in csv.DictReader(fh) if r.get("tag")}
    if not tags:
        raise SystemExit("no character list: run build_standard.py first (data/standard/*.csv missing)")
    return tags


def fetch(tag):
    r = http.get("https://danbooru.donmai.us/related_tag.json",
                 {"query": tag, "category": "general", "limit": TOP})
    d = r.json() or {}
    rel = d.get("related_tags") or []
    tags = [[x["tag"]["name"], round(float(x.get("frequency") or 0), 4)] for x in rel[:TOP]]
    pc = (d.get("post_count") if isinstance(d.get("post_count"), int) else None)
    return {"post_count": pc, "tags": tags, "fetched": now_utc()}


def main():
    os.makedirs(SHARED, exist_ok=True)
    st = load_json(OUT, {})
    todo = ["frieren", "shiroko_(blue_archive)", "hatsune_miku"] if SMOKE else sorted(wanted() - set(st))
    print("to fetch", len(todo), "done", len(st), flush=True)
    t0 = time.time()
    for i, t in enumerate(todo):
        st[t] = fetch(t)
        if SMOKE:
            print(t, st[t]["post_count"], st[t]["tags"][:12])
        elif i % 100 == 99:
            save_json(OUT, st)
            http.log.save()
        if not SMOKE and time.time() - t0 > MINUTES * 60:
            break
    if not SMOKE:
        save_json(OUT, st)
        http.log.save()
    left = len(wanted() - set(st)) if not SMOKE else 0
    print("saved", len(st), "left", left, flush=True)
    if left == 0 and not SMOKE:
        print("ALL DONE", flush=True)


run_guarded(main)
