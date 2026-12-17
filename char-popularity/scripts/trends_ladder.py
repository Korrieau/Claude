"""Google Trends ladder collection for the top-200 characters.

Per (geo, property) the 200 local-language keywords are queried in batches of
1 anchor + 4 new terms. The anchor of the next batch is the member of the
current batch whose total is closest to the batch median (so it stays on a
measurable scale). Raw batch series are saved; scaling onto one common scale
is done in the analysis step (ratio of the anchor's totals in both batches).

out: data/raw/trends/{geo}_{prop}.json
     {"batches": [{"tags": [...], "terms": [...], "series": {ym: [v...]}}]}
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, load_json, save_json
from trends import Trends

ROOT = os.path.dirname(RAW)
LANG = {"KR": "ko", "JP": "ja", "TW": "zh_tw", "US": "en", "": "en"}
JOBS = [(g, p) for p in ("", "youtube") for g in ("JP", "KR", "US", "TW", "")]

kw = {r["tag"]: r for r in csv.DictReader(open(os.path.join(ROOT, "trends_keywords.tsv"), encoding="utf-8"), delimiter="\t")}
order = [t for t in load_json(os.path.join(RAW, "trends_top200.json"), []) if t in kw]
os.makedirs(os.path.join(RAW, "trends"), exist_ok=True)
tr = Trends(min_interval=12.0)


def pick_anchor(batch):
    tot = {t: sum(v[i] for v in batch["series"].values()) for i, t in enumerate(batch["tags"])}
    nz = sorted((s, t) for t, s in tot.items() if s > 0)
    if not nz:
        return batch["tags"][0]
    return nz[len(nz) // 2][1]


for geo, prop in JOBS:
    path = os.path.join(RAW, "trends", f"{geo or 'WORLD'}_{prop or 'web'}.json")
    st = load_json(path, {"batches": []})
    done = {t for b in st["batches"] for t in b["tags"]}
    todo = [t for t in order if t not in done]
    lang = LANG[geo]
    while todo:
        anchor = pick_anchor(st["batches"][-1]) if st["batches"] else None
        new, todo = todo[:4 if anchor else 5], todo[4 if anchor else 5:]
        tags = ([anchor] if anchor else []) + new
        terms = [kw[t][lang] for t in tags]
        series = tr.series(terms, geo=geo, gprop=prop)
        st["batches"].append({"tags": tags, "terms": terms, "anchor": anchor, "series": series})
        save_json(path, st)
        print(geo or "WORLD", prop or "web", len(st["batches"]), terms, flush=True)
    print("done", geo or "WORLD", prop or "web", flush=True)
print("trends all done")
