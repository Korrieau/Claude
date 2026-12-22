"""H1 recounted on every Danbooru character (no top-1,000 cut), after outside feedback (2026-12-22).

Question raised: counting seats by SHARE hides growth, because shares always add up to 100%.
A. Characters above an absolute number of works a year (5/10/30/100/300), the same thresholds raised in
   proportion to total volume, and the effective number of characters over ALL characters.
B. The no-limit market of analysis_rigor.py, repeated without the top-1,000 cut. Same rule:
   partial = below the simulated 95% range but still growing; support = below it and not growing.
   A second no-limit market (key "chars") drops the assumption that supply grows only by new characters: it has
   as many characters as were really drawn that month, and existing characters may grow too (shares do not
   depend on a common growth factor). It is reported beside the verdict and does not decide it.
C. Works stand in for artists: artist names were not stored when the data was collected.
Output: report/data/breadth.json
"""
import glob
import json
import os
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis_rigor import effn, elasticity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
IMPL = json.load(open(os.path.join(RAW, "danbooru_implications.json"), encoding="utf-8"))
CUTS = (5, 10, 30, 100, 300)
NSIM = 100


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    c = Counter()
    for part in ("safe", "adult"):
        for tag, n in d[part].items():
            if tag not in IMPL:  # posts of a costume variant already carry the parent tag
                c[tag] += n
    return os.path.basename(path)[:7], d["posts"], c


def main():
    with ProcessPoolExecutor(4) as ex:
        data = [m for m in ex.map(load, sorted(glob.glob(os.path.join(RAW, "danbooru", "20*.json")))) if m[0] <= "2026-11"]
    months = [m[0] for m in data]
    moy = np.array([m[5:] for m in months])
    lists = [np.sort(np.array(list(c.values()), float))[::-1] for _, _, c in data]
    vol = np.array([v.sum() for v in lists])
    full = np.array([effn(v) for v in lists])
    top = np.array([effn(v[:1000]) for v in lists])
    t0 = months.index("2020-05")
    r3 = lambda a: [round(float(x), 3) for x in a]
    out = {"months": months, "eff_all": np.round(full).tolist(), "eff_top": np.round(top).tolist(),
           "top_share": round(float(np.mean([v[:1000].sum() / v.sum() for v in lists[-12:]])), 3),
           "top_share_first": round(float(np.mean([v[:1000].sum() / v.sum() for v in lists[:12]])), 3)}
    span = lambda y: [round(float(y[:12].mean()), 1), round(float(y[-12:].mean()), 1)]
    out["obs"] = {k: dict(e=r3(elasticity(y, vol, moy)), span=span(y), recent=r3(elasticity(y[t0:], vol[t0:], moy[t0:])),
                          recent_span=[round(float(y[t0:t0 + 12].mean()), 1), round(float(y[-12:].mean()), 1)])
                  for k, y in {"all": full, "top1000": top}.items()}
    out["supply"] = span(vol)
    out["supply_recent"] = round(float(vol[-12:].mean() / vol[t0:t0 + 12].mean()), 2)

    rng = np.random.default_rng(20261222)
    out["null"] = {}
    for label, idx in {"first": range(12), "2019": [i for i, m in enumerate(months) if m[:4] == "2019"]}.items():
        base = np.concatenate([lists[i] for i in idx])
        n = np.round(vol / base.mean()).astype(int)
        E, L = [], []
        for _ in range(NSIM):
            sims = [rng.choice(base, k) for k in n]
            y = np.array([effn(s) for s in sims])
            E.append(elasticity(y, np.array([s.sum() for s in sims]), moy, hac=False))
            L.append([y[:12].mean(), y[-12:].mean()])
        out["null"][label] = dict(e=r3([np.mean(E), *np.percentile(E, [2.5, 97.5])]), span=[round(float(x)) for x in np.mean(L, 0)])
    nchar = np.array([len(v) for v in lists])
    out["nchar"] = span(nchar)
    out["null_chars"] = {}
    for label, idx in {"first": range(12), "2019": [i for i, m in enumerate(months) if m[:4] == "2019"]}.items():
        base = np.concatenate([lists[i] for i in idx])
        E, L = [], []
        for _ in range(NSIM):
            y = np.array([effn(rng.choice(base, k)) for k in nchar])
            E.append(elasticity(y, vol, moy, hac=False))
            L.append([y[:12].mean(), y[-12:].mean()])
        out["null_chars"][label] = dict(e=r3([np.mean(E), *np.percentile(E, [2.5, 97.5])]), span=[round(float(x)) for x in np.mean(L, 0)])
    seat = lambda v, tot: int((v / tot >= 0.001).sum())
    yr = np.array([m[:4] for m in months])
    out["seats"] = [dict(y=str(y), top=round(float(np.mean([seat(v, v[:1000].sum()) for v, q in zip(lists, yr) if q == y])), 1),
                         all=round(float(np.mean([seat(v, v.sum()) for v, q in zip(lists, yr) if q == y])), 1),
                         eff=round(float(full[yr == y].mean())), eff_top=round(float(top[yr == y].mean()))) for y in sorted(set(yr)) if y != "2014"]
    o = out["obs"]["all"]["e"]
    below = all(o[2] < b["e"][1] for b in out["null"].values())
    out["verdict"] = "support" if below and o[1] <= 0 <= o[2] else "partial" if below else "inconclusive"

    years, posts = defaultdict(Counter), Counter()
    for m, p, c in data:
        if m >= "2015":
            years[m[:4]].update(c)
            posts[m[:4]] += p
    ref = sum(years["2015"].values())
    out["years"] = []
    for y, c in sorted(years.items()):
        v = np.array(list(c.values()))
        k = v.sum() / ref
        out["years"].append(dict(y=y, posts=posts[y], tags=int(v.sum()), chars=len(v), abs=[int((v >= t).sum()) for t in CUTS],
                                 prop=[int((v >= t * k).sum()) for t in CUTS]))
    json.dump(out, open(os.path.join(ROOT, "report", "data", "breadth.json"), "w"), ensure_ascii=False)
    for k in ("top_share_first", "top_share", "supply", "supply_recent", "obs", "null", "nchar", "null_chars", "seats", "verdict"):
        print(k, out[k])
    a, b = out["years"][0], next(r for r in out["years"] if r["y"] == "2025")
    print("posts x", round(b["posts"] / a["posts"], 2), {q: [round(j / i, 2) for i, j in zip(a[q], b[q])] for q in ("abs", "prop")})


if __name__ == "__main__":
    main()
