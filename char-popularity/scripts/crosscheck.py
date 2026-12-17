"""Cross-check worker: per month, Danbooru top-N base characters -> Pixiv or Gelbooru.

Waits for Danbooru month files; resumable.
usage: python crosscheck.py pixiv|gelbooru [N=50]
"""
import os
import sys
import time

import count_sources as cs
from build_mapping import danbooru_wiki, ja_candidates
from common import RAW, load_json, months, save_json

src = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 50
IMPL = load_json(os.path.join(RAW, "danbooru_implications.json"), {})
NAMES = os.path.join(RAW, "names.json")        # tag -> other_names
PXTAG = os.path.join(RAW, "pixiv_tags.json")    # tag -> chosen pixiv tag
OUT = os.path.join(RAW, f"{src}_top{N}.json")   # month -> {tag: count}


def top_base(ym):
    d = load_json(os.path.join(RAW, "danbooru", f"{ym}.json"), None)
    if not d or not d.get("done"):
        return None
    tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0)
           for c in set(d["safe"]) | set(d["adult"]) if c not in IMPL}
    return sorted(tot, key=lambda c: -tot[c])[:N]


def pixiv_tag(c, ym):
    tags = load_json(PXTAG, {})
    if c in tags:
        return tags[c]
    names = load_json(NAMES, {})
    if c not in names:
        names[c] = danbooru_wiki(c)[0]
        save_json(NAMES, names)
    cands = ja_candidates(names[c])
    best = None
    if cands:
        got = {n: cs.pixiv_count(n, ym) or 0 for n in cands}
        best = max(got, key=got.get)
    tags = load_json(PXTAG, {})
    tags[c] = best
    save_json(PXTAG, tags)
    return best


def count(c, ym):
    if src == "gelbooru":
        return cs.gelbooru_count(c, ym)
    t = pixiv_tag(c, ym)
    return cs.pixiv_count(t, ym) if t else None


res = load_json(OUT, {})
todo = list(reversed(months()))  # newest first
while todo:
    progressed = False
    for ym in list(todo):
        top = top_base(ym)
        if top is None:
            continue
        r = res.setdefault(ym, {})
        for c in top:
            if c not in r:
                try:
                    r[c] = count(c, ym)
                except Exception as e:
                    print(f"  {ym} {c} error {e!r}", flush=True)
                    r[c] = None
                save_json(OUT, res)
        todo.remove(ym)
        progressed = True
        print(f"{src} {ym} done ({len(todo)} left)", flush=True)
    if not progressed:
        time.sleep(120)
print(f"{src} all done")
