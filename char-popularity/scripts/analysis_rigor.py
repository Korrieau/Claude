"""Stricter re-tests of H1, H3 and H4 (2026-12-22). Verdict rules below were written before running.

H1  Compare the observed supply elasticity of the effective number of characters with a simulated
    market WITHOUT a capacity limit: characters do not compete, each one's volume is drawn from the
    size distribution of a base year, and supply grows only by adding characters. The simulated top-K
    lists go through the same estimator, so the ceiling that top-K truncation puts on eff_n is in the
    benchmark. The number of characters holding >= 0.1% of the list is compared in the same way.
    Rule per site (full depth): support = below the simulated 95% range AND the elasticity interval
    covers 0 (no growth); partial = below the range but still growing; otherwise inconclusive.
H3  Yearly counts of long stayers (>= 12 of 24 months in band) and short stayers (<= 2 of 24).
    Counting noise (Poisson) is removed: excess CV = sqrt(max(0, var - mean)) / mean. Likelihood-ratio
    test of a common vs separate excess CV (gamma-Poisson), null distribution simulated.
    Rule: support = long > short with p < 0.05 on both sites; partial = one site; else inconclusive.
H4  Predictors use months 1-3 after entry, the outcome uses months 4-15 only (>= 9 of those 12 in the
    top K), so the windows cannot overlap. Each rule is fitted only on entries whose outcome was already
    complete when the test year began.
    Rule: support = lower 95% bound of pooled AUC > 0.6 on both sites; partial = one site; else inconclusive.
Output: report/data/rigor.json
"""
import json
import os

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.optimize import minimize_scalar
from scipy.special import gammaln
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RD = os.path.join(ROOT, "report", "data")
DEPTHS = {"danbooru": (50, 100, 300, 999), "pixiv_ranking": (50, 100, 186)}
NSIM = 300


def load(site):
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False,
                    usecols=["month", "rank", "character", "items", "ip"])
    months = sorted(d.month.unique())
    return d, months


# ---------------------------------------------------------------- H1
def effn(v):
    return v.sum() ** 2 / (v ** 2).sum()


def elasticity(y, x, moy, hac=True):
    y = np.asarray(y, float)
    adj = y - np.array([y[moy == m].mean() for m in moy]) + y.mean()
    X = sm.add_constant(np.log(x))
    if not hac:
        return float(np.linalg.lstsq(X, np.log(adj), rcond=None)[0][1])
    r = sm.OLS(np.log(adj), X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    return [float(r.params[1]), *map(float, r.conf_int()[1])]


def metrics(v, Ks):
    """v: volumes, descending."""
    out = {f"eff{K}": effn(v[:K]) for K in Ks}
    out["seats"] = float((v / v.sum() >= 0.001).sum())
    return out


def h1(site, rng):
    d, months = load(site)
    Ks = DEPTHS[site]
    lists = [np.sort(g["items"].values.astype(float))[::-1] for _, g in d.groupby("month")]
    moy = np.array([m[5:] for m in months])
    items = np.array([v.sum() for v in lists])
    nchar = np.array([len(v) for v in lists])
    supply = items if site == "danbooru" else nchar.astype(float)
    obs = pd.DataFrame([metrics(v, Ks) for v in lists])
    keys = list(obs.columns)
    res = {"supply": "items" if site == "danbooru" else "chars", "bases": {}}
    res["observed"] = {k: dict(e=[round(x, 3) for x in elasticity(obs[k], supply, moy)],
                               first=round(obs[k][:12].mean(), 1), last=round(obs[k][-12:].mean(), 1)) for k in keys}
    for label, sel in {"first": slice(0, 12), "2019": [i for i, m in enumerate(months) if m[:4] == "2019"]}.items():
        idx = range(len(months))[sel] if isinstance(sel, slice) else sel
        base = np.concatenate([lists[i] for i in idx])
        n0 = len(base) / len(idx)
        L = 1000 if site == "danbooru" else None
        if site == "danbooru":
            # characters needed so that the simulated top-1,000 list carries the observed volume
            grid = np.unique(np.round(n0 * np.geomspace(1, 200, 60)).astype(int))
            vol = np.array([np.mean([np.sort(rng.choice(base, n))[::-1][:L].sum() for _ in range(6)]) for n in grid])
            vol = np.maximum.accumulate(vol)
            need = np.interp(items, vol, grid)
            res.setdefault("reach", {})[label] = round(float((items <= vol[-1]).mean()), 3)
        else:
            need = nchar
        E = {k: [] for k in keys}
        first, last = {k: [] for k in keys}, {k: [] for k in keys}
        for _ in range(NSIM):
            sims = [np.sort(rng.choice(base, int(n)))[::-1][:L] for n in need]
            S = pd.DataFrame([metrics(v, Ks) for v in sims])
            sx = np.array([v.sum() for v in sims]) if site == "danbooru" else supply
            for k in keys:
                E[k].append(elasticity(S[k], sx, moy, hac=False))
                first[k].append(S[k][:12].mean()); last[k].append(S[k][-12:].mean())
        res["bases"][label] = dict(chars_growth=round(float(np.mean(need[-12:]) / np.mean(need[:12])), 2), null={
            k: dict(e=round(float(np.mean(E[k])), 3), lo=round(float(np.percentile(E[k], 2.5)), 3), hi=round(float(np.percentile(E[k], 97.5)), 3),
                    first=round(float(np.mean(first[k])), 1), last=round(float(np.mean(last[k])), 1)) for k in keys})
    k = f"eff{Ks[-1]}"
    o = res["observed"][k]["e"]
    below = all(o[2] < b["null"][k]["lo"] for b in res["bases"].values())
    res["verdict"] = "support" if below and o[1] <= 0 <= o[2] else "partial" if below else "inconclusive"
    # after the last structural break found earlier (Danbooru 2020-05, Pixiv 2023-04)
    t0 = months.index("2020-05" if site == "danbooru" else "2023-04")
    res["recent"] = dict(since=months[t0], supply_growth=round(float(supply[-12:].mean() / supply[t0:t0 + 12].mean()), 2),
                         e=[round(x, 3) for x in elasticity(obs[k][t0:].values, supply[t0:], moy[t0:])])
    return res


# ---------------------------------------------------------------- H3
def nb_ll(x, mu, c2):
    if c2 < 1e-9:
        return float((x * np.log(mu) - mu - gammaln(x + 1)).sum())
    r = 1 / c2
    return float((gammaln(x + r) - gammaln(r) - gammaln(x + 1) + r * np.log(r / (r + mu)) + x * np.log(mu / (r + mu))).sum())


def best_ll(groups):
    f = lambda c2: -sum(nb_ll(x, x.mean(), c2) for x in groups)
    r = minimize_scalar(f, bounds=(0, 3), method="bounded", options={"xatol": 1e-5})
    return (-r.fun, float(r.x)) if -r.fun > -f(0) else (-f(0), 0.0)


def lrt(a, b):
    lj, c2 = best_ll([a, b])
    return 2 * (best_ll([a])[0] + best_ll([b])[0] - lj), c2


def draw(rng, mu, c2, n):
    lam = np.full(n, mu) if c2 < 1e-9 else rng.gamma(1 / c2, mu * c2, n)
    return rng.poisson(lam).astype(float)


def noise(x):
    m, v = x.mean(), x.var(ddof=1)
    return dict(values=[int(i) for i in x], mean=round(float(m), 1), cv=round(100 * float(np.sqrt(v) / m), 1),
                poisson_cv=round(100 / float(np.sqrt(m)), 1), excess_cv=round(100 * float(np.sqrt(max(0, v - m)) / m), 1),
                dispersion=round(float(v / m), 2))


def h3(site, rng, K=50, W=24, short=2, long=12):
    d, months = load(site)
    T = len(months); ix = {m: i for i, m in enumerate(months)}
    b = d[d["rank"] <= K]
    pres = {c: np.unique([ix[m] for m in g]) for c, g in b.groupby("character")["month"]}
    ip = d.dropna(subset=["ip"]).groupby("character")["ip"].last().to_dict()
    years = [str(y) for y in range(2016, 2025)]  # 2015 is left-censored; later entrants lack 24 months
    S, L, A, ips = {y: 0 for y in years}, {y: 0 for y in years}, {y: 0 for y in years}, {y: [] for y in years}
    for c, t in pres.items():
        e = t[0]; y = months[e][:4]
        if y not in S or e + W > T:
            continue
        n = int((t < e + W).sum()); A[y] += 1
        S[y] += n <= short
        if n >= long:
            L[y] += 1; ips[y].append(ip.get(c, c))
    s, l, a = (np.array([X[y] for y in years], float) for X in (S, L, A))
    obs, c2 = lrt(l, s)
    null = np.array([lrt(draw(rng, l.mean(), c2, len(l)), draw(rng, s.mean(), c2, len(s)))[0] for _ in range(2000)])
    p = float((null >= obs - 1e-9).mean())
    # does the share of entrants that stay long differ by year?
    pr = l.sum() / a.sum()
    chi = ((l - a * pr) ** 2 / (a * pr * (1 - pr))).sum()
    sim = rng.binomial(a.astype(int), pr, (20000, len(a)))
    q = sim.sum(1) / a.sum(); q = np.clip(q, 1e-9, 1)
    chis = ((sim - a * q[:, None]) ** 2 / (a * q[:, None] * (1 - q[:, None]))).sum(1)
    # leave one entry year out: does a single year carry the difference?
    r1, loo = np.random.default_rng(1), {}
    for i, y in enumerate(years):
        k = np.arange(len(years)) != i
        o, c = lrt(l[k], s[k]); n = int(k.sum())
        nul = [lrt(draw(r1, l[k].mean(), c, n), draw(r1, s[k].mean(), c, n))[0] for _ in range(1000)]
        loo[y] = dict(long=noise(l[k])["excess_cv"], short=noise(s[k])["excess_cv"], p=round(float((np.array(nul) >= o - 1e-9).mean()), 4))
    return dict(years=years, K=K, loo=loo, long=noise(l), short=noise(s), entrants=noise(a), p_diff=round(p, 4),
                p_share=round(float((chis >= chi).mean()), 4), long_higher=bool(noise(l)["excess_cv"] > noise(s)["excess_cv"]),
                long_works=[len(set(ips[y])) for y in years], long_works_noise=noise(np.array([len(set(ips[y])) for y in years], float)))


# ---------------------------------------------------------------- H4
def h4(site, rng):
    X = json.load(open(os.path.join(RD, f"explore-{site}.json")))
    M, K = X["months"], X["K"]; T = len(M)
    C = []
    for r in X["chars"]:
        rk = X["rank"].get(r[0]); e = r[6]
        if not rk or M[e] < "2015-01" or e + 15 > T:
            continue
        inb = np.array([0 < v <= K for v in rk])
        w = [v for v in rk[e:e + 3] if v]
        C.append(dict(e=e, best=min(w), n3=int(inb[e:e + 3].sum()), last3=int(inb[e + 2]), game=int(r[4] == "game"), ip=r[2],
                      new=int(inb[e + 3:e + 15].sum() >= 9), old=int(r[7] is not None), settle=r[7],
                      overlap=int(r[7] is not None and r[7] - 11 < e + 3)))
    settled = {}
    for c in C:
        if c["settle"] is not None:
            settled.setdefault(c["ip"], []).append(c["settle"])
    f = lambda c: [np.log10(c["best"]), c["n3"], int(any(s < c["e"] for s in settled.get(c["ip"], []))), c["game"]]
    rows, P, Y, B, N, yrs = C, [], [], [], [], []
    for y in range(2018, 2025):
        t0 = M.index(f"{y}-01")
        tr = [c for c in rows if t0 - 15 - 36 < c["e"] <= t0 - 15]; te = [c for c in rows if M[c["e"]][:4] == str(y)]
        ytr, yte = np.array([c["new"] for c in tr]), np.array([c["new"] for c in te])
        m = LogisticRegression(max_iter=1000).fit([f(c) for c in tr], ytr)
        p = m.predict_proba([f(c) for c in te])[:, 1]
        P += list(p); Y += list(yte); B += [c["best"] for c in te]; N += [c["n3"] for c in te]
        yrs.append(dict(year=y, n_train=len(tr), n_test=len(te), base=round(100 * yte.mean(), 1), auc=round(roc_auc_score(yte, p), 3),
                        coef_game=round(float(m.coef_[0][3]), 2),
                        top20=round(100 * yte[np.array([c["best"] for c in te]) <= 20].mean(), 1)))
    P, Y, B, N = map(np.array, (P, Y, B, N))
    boots = []
    for _ in range(2000):
        i = rng.integers(0, len(Y), len(Y)); boots.append(roc_auc_score(Y[i], P[i]))
    o = np.argsort(-P, kind="stable")[: len(P) // 10]
    band = lambda lo, hi: dict(n=int(((B >= lo) & (B <= hi)).sum()), rate=round(100 * float(Y[(B >= lo) & (B <= hi)].mean()), 1))
    st = [c for c in C if c["old"]]
    return dict(K=K, n=len(Y), base=round(100 * float(Y.mean()), 1), auc=round(roc_auc_score(Y, P), 3), auc_ci=[round(float(x), 3) for x in np.percentile(boots, [2.5, 97.5])],
                top10=round(100 * float(Y[o].mean()), 1), lift=round(float(Y[o].mean() / Y.mean()), 2),
                bands={"1-10": band(1, 10), "11-30": band(11, 30), "31-60": band(31, 60), "61+": band(61, 10 ** 6)},
                by_months={str(k): dict(n=int((N == k).sum()), rate=round(100 * float(Y[N == k].mean()), 1)) for k in (1, 2, 3)},
                recall20=round(100 * float((B[Y == 1] <= 20).mean()), 1), missed_low=round(100 * float((P[Y == 1] < np.median(P)).mean()), 1), years=yrs,
                old_settled=len(st), old_overlap=round(100 * float(np.mean([c["overlap"] for c in st])), 1))


def main():
    rng = np.random.default_rng(20261222)
    out = {k: {} for k in ("h1", "h3", "h4")}
    for s in DEPTHS:
        out["h1"][s] = h1(s, rng); out["h3"][s] = h3(s, rng); out["h4"][s] = h4(s, rng)
        out["h3"][s]["alt"] = {f"{K}/{lo}/{hi}": {k: v for k, v in h3(s, rng, K, 24, lo, hi).items() if k in ("p_diff", "long", "short", "long_higher")}
                               for K, lo, hi in ((50, 3, 9), (50, 2, 6), (50, 6, 18), (100, 2, 12), (100, 3, 9))}
    v3 = [out["h3"][s]["p_diff"] < 0.05 and out["h3"][s]["long_higher"] for s in DEPTHS]
    v4 = [out["h4"][s]["auc_ci"][0] > 0.6 for s in DEPTHS]
    lab = lambda v: "support" if all(v) else "partial" if any(v) else "inconclusive"
    out["verdict"] = dict(h1={s: out["h1"][s]["verdict"] for s in DEPTHS}, h3=lab(v3), h4=lab(v4))
    json.dump(out, open(os.path.join(RD, "rigor.json"), "w"), ensure_ascii=False)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
