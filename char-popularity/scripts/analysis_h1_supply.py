"""H1 supply-relative test (adopted 2026-12-21 as the primary H1 criterion; the earlier
flat-last-segment rule is kept and reported as the original criterion).

For each site and depth K: monthly effective number of characters (1/HHI of item shares
within the top K), month-of-year adjusted, regressed in logs on log supply over the full
period with Newey-West (12 lags) errors. Supply = items in the collected list, and for Pixiv
also the number of distinct ranked characters (Danbooru's list is fixed at 1,000 names).
Elasticity e: supply +1% -> seats +e%. Verdict: support if the 95% upper bound of e < 1
(seats grow significantly slower than supply); 'no growth' flag if the interval covers 0.
Output: report/data/h1supply.json
"""
import json, os
import numpy as np, pandas as pd, statsmodels.api as sm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = {"danbooru": (50, 100, 300, 999), "pixiv_ranking": (50, 100, 186)}


def effn(g):
    p = g / g.sum(); return 1 / (p ** 2).sum()


def fit(y, x):
    r = sm.OLS(np.log(y), sm.add_constant(np.log(x))).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    lo, hi = r.conf_int()[1]
    return round(float(r.params[1]), 3), round(float(lo), 3), round(float(hi), 3)


def main():
    out = {}
    for s, Ks in CFG.items():
        d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{s}.csv"), low_memory=False)
        items_all = d.groupby("month")["items"].sum(); chars_all = d.groupby("month").character.nunique()
        res = []
        for K in Ks:
            x = d[d["rank"] <= K].groupby("month")["items"].apply(effn)
            moy = x.index.str[5:]; xs = x - x.groupby(moy).transform("mean") + x.mean()
            row = dict(K=K, mean=round(float(x.mean()), 1), first_year=round(float(x[:12].mean()), 1), last_year=round(float(x[-12:].mean()), 1))
            row["items"] = fit(xs.values, items_all.reindex(x.index).values)
            if s == "pixiv_ranking":
                row["chars"] = fit(xs.values, chars_all.reindex(x.index).values)
            e = row["items"] if s == "danbooru" else row["chars"]
            row["verdict"] = "support" if e[2] < 1 else "inconclusive" if e[1] < 1 else "against"
            row["no_growth"] = bool(e[1] <= 0 <= e[2])
            res.append(row)
        out[s] = dict(rows=res, items_growth=round(float(items_all[-12:].mean() / items_all[:12].mean()), 2),
                      chars_growth=round(float(chars_all[-12:].mean() / chars_all[:12].mean()), 2))
        print(s, json.dumps(out[s], ensure_ascii=False))
    json.dump(out, open(os.path.join(ROOT, "report", "data", "h1supply.json"), "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
