"""H2 robustness: does the entry/exit correlation survive when characters that merely
flicker around the seat threshold are removed?

Strict entry = holds a seat this month, none in the previous `gap` months.
Strict exit  = held a seat last month, none in the following `gap` months.
Output: report/data/h2strict.json
"""
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK, REPS = 12, 5000


def boot_ci(a, b, rng):
    n = len(a)
    out = []
    for _ in range(REPS):
        starts = rng.integers(0, n, int(np.ceil(n / BLOCK)))
        idx = np.concatenate([np.arange(s, s + BLOCK) % n for s in starts])[:n]
        out.append(np.corrcoef(a[idx], b[idx])[0, 1])
    return [round(float(v), 3) for v in np.percentile(out, [2.5, 97.5])]


def main():
    d = pd.read_csv(os.path.join(ROOT, "data/standard/danbooru.csv"), usecols=["month", "character", "items"])
    p = d.pivot_table(index="character", columns="month", values="items", aggfunc="sum").fillna(0)
    share = (p / p.sum()).values
    res = []
    for seat in (0.001, 0.002):
        held = share >= seat
        for gap in (1, 3, 6):
            t = range(gap, held.shape[1] - gap + 1)
            e = np.array([(held[:, i] & ~held[:, i - gap:i].any(1)).sum() for i in t], float)
            x = np.array([(held[:, i - 1] & ~held[:, i:i + gap].any(1)).sum() for i in t], float)
            res.append({"seat": seat, "gap": gap, "entries": round(e.mean(), 1), "exits": round(x.mean(), 1),
                        "r": round(float(np.corrcoef(e, x)[0, 1]), 3), "ci": boot_ci(e, x, np.random.default_rng(1))})
            print(res[-1])
    json.dump(res, open(os.path.join(ROOT, "report/data/h2strict.json"), "w"))


if __name__ == "__main__":
    main()
