"""Pixiv search counts (AI excluded) for Pixiv's OWN top characters each month.

Candidates per month = top N characters of the Pixiv daily ranking that month (pixiv_native.json),
not Danbooru. Search word = the Japanese tag Pixiv users actually used in the ranking
(pixiv_native_alias.json), or the word already chosen for the Danbooru cross-check.
Works in rank tiers (1-50, then 51-100, then 101-N) so the most useful data lands first.
Reuses counts already collected in cross_jp_top50.json. Resumable.
Output: data/raw/pixiv_native_counts.json {month: {tag: count}}
"""
import os
import sys

import count_sources as cs
from common import RAW, load_json, save_json

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
OUT = os.path.join(RAW, "pixiv_native_counts.json")
native = load_json(os.path.join(RAW, "pixiv_native.json"), {})
alias = load_json(os.path.join(RAW, "pixiv_native_alias.json"), {})
chosen = load_json(os.path.join(RAW, "chosen_jp.json"), {})
jp = load_json(os.path.join(RAW, "cross_jp_top50.json"), {})
res = load_json(OUT, {})
cs.px.min_interval = 1.5  # no 429/403 seen at 2.0s; a little faster

def word(c):
    w = chosen.get(c)
    if isinstance(w, (list, tuple)):
        w = w[0]
    return w or alias.get(c)

for lo, hi in ((0, 50), (50, 100), (100, N)):
    for m in sorted(native, reverse=True):
        r = res.setdefault(m, {})
        todo = [row[0] for row in native[m][lo:hi]]
        for c in todo:
            if c in r:
                continue
            old = jp.get(m, {}).get(c)
            if isinstance(old, dict) and old.get("pixiv") is not None and chosen.get(c):
                r[c] = old["pixiv"]
                continue
            w = word(c)
            if not w:
                continue
            v = cs.pixiv_count(w, m)
            if v is None:
                continue
            r[c] = v
            save_json(OUT, res)
        save_json(OUT, res)
        print(f"tier {lo+1}-{hi} {m} done ({sum(1 for c in todo if c in r)}/{len(todo)})", flush=True)
print("all done")
