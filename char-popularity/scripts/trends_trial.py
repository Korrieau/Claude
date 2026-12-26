"""Trends trial: top-N characters, topic-id lookup, anchor-chained batches.
usage: python trends_trial.py 2024-01 20
"""
import os
import sys
import time

from common import RAW, load_json, save_json
from trends import Trends

ym, N = sys.argv[1], int(sys.argv[2])
T = os.path.join(RAW, "trial")
mp = load_json(os.path.join(T, "mapping.json"), {})
d = load_json(os.path.join(RAW, "danbooru", f"{ym}.json"), None)
tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0) for c in set(d["safe"]) | set(d["adult"])}
top = sorted(tot, key=lambda c: -tot[c])[:N]
out_path = os.path.join(T, "trends.json")
out = load_json(out_path, {"topics": {}, "series": {}})
tr = Trends(min_interval=8.0)

def choose(q, cands):
    for x in cands:
        if "character" in x[2].lower():
            return x
    for x in cands:
        if x[1].lower() == q.lower() and x[2] in ("Topic", "Musical artist", "Virtual YouTuber"):
            return x
    return None


for c in list(out["topics"]):
    v = out["topics"][c]
    v["pick"] = choose(v["query"], [tuple(x) for x in v["cands"]])

for c in top:
    if c in out["topics"]:
        continue
    q = mp.get(c, {}).get("name_en_guess") or c
    try:
        cands = tr.autocomplete(q)
    except Exception as e:
        print("autocomplete fail", c, e)
        cands = []
    pick = choose(q, cands)
    out["topics"][c] = {"query": q, "pick": pick, "cands": cands[:5]}
    save_json(out_path, out)
    print(c, "->", pick)

ANCHOR = "/m/02r1mfv"  # placeholder; replaced by Hatsune Miku topic below
hm = out["topics"].get("hatsune_miku", {}).get("pick")
ANCHOR = hm[0] if hm else "Hatsune Miku"
terms = [(c, out["topics"][c]["pick"][0]) for c in top
         if out["topics"][c]["pick"] and c != "hatsune_miku"]
batches = [terms[i:i + 4] for i in range(0, len(terms), 4)]
t0 = time.time()
for geo in ["", "KR", "JP", "US", "TW"]:
    for gprop in ["", "youtube"]:
        for bi, b in enumerate(batches):
            key = f"{geo or 'WORLD'}|{gprop or 'web'}|{bi}"
            if key in out["series"]:
                continue
            kws = [ANCHOR] + [m for _, m in b]
            try:
                s = tr.series(kws, geo=geo, gprop=gprop)
            except Exception as e:
                print("series fail", key, e)
                continue
            out["series"][key] = {"chars": ["hatsune_miku"] + [c for c, _ in b], "data": s}
            save_json(out_path, out)
            print(key, "ok", f"{time.time()-t0:.0f}s")
print("trends trial done", f"{time.time()-t0:.0f}s")
