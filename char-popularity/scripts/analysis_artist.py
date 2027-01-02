"""One artist's range of characters, measured on the Pixiv daily ranking (outside feedback, 2026-12-22).

Artist ids exist only for ranks 101-200 (added in collection v2), so this covers artists who reached the
ranking, not every artist. Characters are recognised by unambiguous Japanese names, as in build_pixiv_native.py.
A. Characters drawn by at least 2/3/5/10/20 different artists a year, against the number of artists.
B. Distinct characters per artist and year. The raw number depends on how many works an artist has, so it is
   also taken at a fixed number of works: artists with >= 5 works, expected distinct characters in 5 works.
C. Chance that two works of one artist in a year share a character, against two works of different artists.
Output: report/data/artist.json
"""
import collections
import glob
import json
import os
import re
from math import comb

import numpy as np
from scipy.stats import spearmanr

from cleaning import excluded
from common import RAW, load_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
CUTS = (2, 3, 5, 10, 20)
FIX = 5
NBOOT = 1000


def name_map():
    names = load_json(os.path.join(RAW, "danbooru_char_names_all.json"), {}).get("names", {})
    for t, v in load_json(os.path.join(RAW, "names_jp.json"), {}).items():
        names[t] = list(dict.fromkeys(names.get(t, []) + v))
    alias = collections.defaultdict(set)
    for tag, ns in names.items():
        for n in ns:
            n = n.strip()
            if len(n) >= 2 and JP.search(n) and not re.search(r"\d{4}|誕生祭|users入り", n):
                alias[n].add(tag)
    return {n: next(iter(t)) for n, t in alias.items() if len(t) == 1}


def expected_distinct(works, k):
    """Expected number of distinct characters in k works drawn without replacement."""
    cnt = collections.Counter(c for w in works for c in w)
    n = len(works)
    return sum(1 - comb(n - m, k) / comb(n, k) for m in cnt.values())


def main():
    amap = name_map()
    seen, by = set(), collections.defaultdict(lambda: collections.defaultdict(list))
    rows = with_id = 0
    for f in sorted(glob.glob(os.path.join(RAW, "pixiv_ranking", "*.json"))):
        ym = os.path.basename(f)[:7]
        if not "2014-12" <= ym <= "2026-11":
            continue
        # research years run December to November, so that all twelve are complete
        y = str(int(ym[:4]) + (ym[5:] == "12"))
        for day, items in load_json(f, {}).items():
            if not day.isdigit():
                continue
            for it in items:
                rows += 1
                if len(it) < 5 or not it[4]:
                    continue
                with_id += 1
                if (y, it[1]) in seen:  # one work can rank on several days
                    continue
                seen.add((y, it[1]))
                hit = {amap[t] for t in it[2] if t in amap}
                by[y][it[4]].append(frozenset(c for c in hit if not excluded("pixiv_ranking", c)))
    rng = np.random.default_rng(20261222)
    out = {"rows": rows, "with_id": with_id, "years": []}
    for y in sorted(by):
        A = {a: [w for w in ws if w] for a, ws in by[y].items()}
        A = {a: ws for a, ws in A.items() if ws}
        drawn = collections.Counter(c for ws in A.values() for c in set().union(*ws))
        nw = np.array([len(ws) for ws in A.values()])
        nd = np.array([len(set().union(*ws)) for ws in A.values()])
        reg = [ws for ws in A.values() if len(ws) >= FIX]
        fx = np.array([expected_distinct(ws, FIX) for ws in reg])
        one = np.array([np.mean([bool(ws[i] & ws[j]) for i in range(len(ws)) for j in range(i)]) for ws in reg])
        chars_per_work = np.mean([len(w) for ws in reg for w in ws])
        flat = [(a, w) for a, ws in A.items() for w in ws]
        i, j = rng.integers(len(flat), size=(2, 200000))
        cross = np.mean([bool(flat[p][1] & flat[q][1]) for p, q in zip(i, j) if flat[p][0] != flat[q][0]])
        ci = lambda v: [round(float(x), 3) for x in np.percentile([rng.choice(v, len(v)).mean() for _ in range(NBOOT)], [2.5, 97.5])]
        out["years"].append(dict(
            y=y, artists=len(A), works=int(nw.sum()), chars=len(drawn), cuts=[sum(n >= k for n in drawn.values()) for k in CUTS],
            works_mean=round(float(nw.mean()), 2), works_med=float(np.median(nw)), dist_mean=round(float(nd.mean()), 2),
            dist_med=float(np.median(nd)), reg=len(reg), reg_works=round(float(np.mean([len(w) for w in reg])), 1),
            reg_dist=round(float(np.mean([len(set().union(*w)) for w in reg])), 2), cpw=round(float(chars_per_work), 2),
            fixed=round(float(fx.mean()), 2), fixed_ci=ci(fx), same=round(float(one.mean()), 3), same_ci=ci(one),
            cross=round(float(cross), 4), rho=round(float(spearmanr(nw, nd)[0]), 2),
            rho_reg=round(float(spearmanr([len(w) for w in reg], [len(set().union(*w)) for w in reg])[0]), 2)))
    x = np.array([int(r["y"]) for r in out["years"]], float)
    out["trend"] = {k: round(float(np.polyfit(x, [r[k] for r in out["years"]], 1)[0]), 4) for k in ("fixed", "same", "dist_mean")}
    json.dump(out, open(os.path.join(ROOT, "report", "data", "artist.json"), "w"), ensure_ascii=False)
    print(rows, with_id, out["trend"])
    for r in out["years"]:
        print(r)


if __name__ == "__main__":
    main()
