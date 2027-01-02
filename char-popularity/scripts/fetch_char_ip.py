"""Character -> work (IP) for every character that appears in any site ranking.

Known: data/csv/character-master.csv (v1, 15.6k characters). Others: Danbooru related tags of category
copyright (top one; its parent from danbooru_copyright_parents.json is the IP).
Output: data/raw/char_ip.json {tag: {"copyright": c, "ip": parent, "source": "master"|"danbooru_related"}}
usage: python fetch_char_ip.py [--smoke]
"""
import csv
import glob
import os
import sys

from common import CSV, RAW, Guarded, load_json, run_guarded, save_json

OUT = os.path.join(RAW, "char_ip.json")
SMOKE = "--smoke" in sys.argv
http = Guarded("danbooru_ip", min_interval=1.0)


def wanted():
    tags = set()
    for f in glob.glob(os.path.join(os.path.dirname(RAW), "standard", "*.csv")):
        with open(f, encoding="utf-8") as fh:
            tags |= {r["character"] for r in csv.DictReader(fh) if r.get("character")}
    return tags


def main():
    st = load_json(OUT, {})
    with open(os.path.join(CSV, "character-master.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            st.setdefault(r["tag"], {"copyright": r["copyright"], "ip": r["ip"], "source": "master"})
    parents = load_json(os.path.join(RAW, "danbooru_copyright_parents.json"), {})
    todo = sorted(t for t in wanted() if t not in st)
    if SMOKE:
        todo = ["frieren", "shiroko_(blue_archive)"]
    print("to fetch", len(todo), flush=True)
    for i, t in enumerate(todo):
        r = http.get("https://danbooru.donmai.us/related_tag.json", {"query": t, "category": "copyright"})
        rel = (r.json() or {}).get("related_tags") or []
        c = rel[0]["tag"]["name"] if rel else None
        p = (parents.get(c) or [c])[-1] if c else None
        st[t] = {"copyright": c, "ip": p, "source": "danbooru_related"}
        if SMOKE:
            print(t, st[t])
        elif i % 200 == 0:
            save_json(OUT, st)
            http.log.save()
    if not SMOKE:
        save_json(OUT, st)
    print("done", len(st))


run_guarded(main)
