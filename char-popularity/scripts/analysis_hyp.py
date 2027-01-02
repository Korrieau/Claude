"""Direct tests for H1 (seat count by share), H2 (entry-exit balance) and H5 (big IP launches and settled characters).

H1 seats  per month, characters whose share of the site's ranked posts is >= 0.1 / 0.2 / 0.5 %, against
          characters with >= 50 / 100 / 200 posts (absolute counts grow with volume, share-based seats do not
          if H1 holds). Yearly means. Danbooru (depth 999) and Pixiv ranking (186, share thresholds 0.2/0.5/1 %
          because its depth is smaller).
H2        seat set S_t = characters with share >= 0.1 % (Pixiv 0.2 %). Entries E_t = |S_t - S_t-1|, exits
          X_t = |S_t-1 - S_t|. If the number of seats is fixed, entries and exits move together month by month.
          Pearson r(E, X) with a block-bootstrap 95% CI. Also: month-to-month change of log posts of new
          characters (first 6 months in the list) vs incumbents (absolute crowding-out).
H5        settled characters (explore json, top-100 band) by entry year; big IP = yearly share >= 5% in some
          year; "new big IP" = a big IP whose first ranked month is in the entry year or the year before
          (IPs present at the start of observation excluded). Spearman over entry years between the number of
          new big IPs and the number of settled characters.
Output: report/data/hyp.json
"""
import json
import os
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RD = os.path.join(ROOT, "report", "data")
COLS = ["tag", "name", "ip", "ip_name", "media", "country", "enter", "settle", "peak", "decline", "last", "months",
        "best_rank", "peak_share", "status"]
CFG = {"danbooru": dict(share=[0.001, 0.002, 0.005], posts=[50, 100, 200], seat=0.001),
       "pixiv_ranking": dict(share=[0.002, 0.005, 0.01], posts=[20, 50, 100], seat=0.002)}


def load(site):
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False)
    d = d[d.unit == "character"]
    d = d[d["rank"] <= int(d.depth.iloc[0])].copy()
    d["sh"] = d["items"] / d.groupby("month")["items"].transform("sum")
    return d


def block_ci(a, b, rng, n=4000, L=12):
    T = len(a); rs = []
    for _ in range(n):
        idx = np.concatenate([np.arange(s, s + L) for s in rng.integers(0, T - L, T // L + 1)])[:T]
        rs.append(pearsonr(a[idx], b[idx])[0])
    return [round(float(np.percentile(rs, 2.5)), 3), round(float(np.percentile(rs, 97.5)), 3)]


def run(site, rng):
    d = load(site); c = CFG[site]
    M = sorted(d.month.unique()); Y = sorted({m[:4] for m in M})
    out = dict(months=M, years=Y)
    yr = lambda s: [round(float(s[[m for m in M if m[:4] == y]].mean()), 1) for y in Y]
    out["seats"] = {f"share{t}": yr(d[d.sh >= t].groupby("month").size().reindex(M, fill_value=0)) for t in c["share"]}
    out["posts"] = {f"posts{t}": yr(d[d["items"] >= t].groupby("month").size().reindex(M, fill_value=0)) for t in c["posts"]}
    out["total"] = yr(d.groupby("month")["items"].sum())
    S = {m: set(d[(d.month == m) & (d.sh >= c["seat"])].character) for m in M}
    n = np.array([len(S[m]) for m in M])
    E = np.array([len(S[b] - S[a]) for a, b in zip(M, M[1:])]); X = np.array([len(S[a] - S[b]) for a, b in zip(M, M[1:])])
    r, p = pearsonr(E, X)
    first = d.groupby("character").month.min(); mi = {m: i for i, m in enumerate(M)}
    d["age"] = d.month.map(mi) - d.character.map(first).map(mi)
    new = d[d.age < 6].groupby("month")["items"].sum().reindex(M, fill_value=0).values[7:]
    inc = d[d.age >= 6].groupby("month")["items"].sum().reindex(M, fill_value=0).values[7:]
    r2, p2 = pearsonr(np.diff(np.log(new + 1)), np.diff(np.log(inc + 1)))
    out["h2"] = dict(seat=c["seat"], seats=n.tolist(), entries=E.tolist(), exits=X.tolist(),
                     seats_mean=round(float(n.mean()), 1), seats_cv=round(float(n.std() / n.mean() * 100), 1),
                     e_mean=round(float(E.mean()), 1), x_mean=round(float(X.mean()), 1),
                     r=round(float(r), 3), p=float(p), ci=block_ci(E.astype(float), X.astype(float), rng),
                     abs_r=round(float(r2), 3), abs_p=float(p2))
    # H5
    Xj = json.load(open(os.path.join(RD, f"explore-{site}.json"), encoding="utf-8")); MM = Xj["months"]
    rows = [dict(zip(COLS, r)) for r in Xj["chars"]]
    ys = d.assign(y=d.month.str[:4]).groupby(["ip", "y"])["items"].sum().unstack(fill_value=0)
    ysh = ys.div(ys.sum(0), axis=1) * 100
    ipfirst = d.groupby("ip").month.min()
    big = {ip for ip in ysh.index if ysh.loc[ip].max() >= 5 and ipfirst[ip] > M[0]}
    launch = Counter(ipfirst[ip][:4] for ip in big)
    names = d.dropna(subset=["ip_name_ko"]).groupby("ip").ip_name_ko.last().to_dict()
    ent, st, fromnew = Counter(), Counter(), Counter()
    for r_ in rows:
        if r_["enter"] is None or r_["enter"] <= 0:
            continue
        y = MM[r_["enter"]][:4]; ent[y] += 1
        if r_["settle"] is not None:
            st[y] += 1
            if r_["ip"] in big and ipfirst[r_["ip"]][:4] in (y, str(int(y) - 1)):
                fromnew[y] += 1
    YY = [y for y in Y if y >= "2015"]
    nb = [launch[y] + launch[str(int(y) - 1)] for y in YY]
    rho, pr = spearmanr(nb, [st[y] for y in YY])
    out["h5"] = dict(years=YY, entered=[ent[y] for y in YY], settled=[st[y] for y in YY], from_new=[fromnew[y] for y in YY],
                     launches={y: [names.get(ip, ip) for ip in sorted(big) if ipfirst[ip][:4] == y] for y in YY},
                     rho=round(float(rho), 3), p=round(float(pr), 4))
    print(site, "seats", out["seats"], "\n  posts", out["posts"], "\n  h2", {k: v for k, v in out["h2"].items() if not isinstance(v, list)},
          "\n  h5", {k: v for k, v in out["h5"].items() if k != "launches"})
    return out


def main():
    rng = np.random.default_rng(20261221)
    res = {s: run(s, rng) for s in CFG}
    json.dump(res, open(os.path.join(RD, "hyp.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
