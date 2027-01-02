"""More statistical angles on the hypothesis (Danbooru ranks).

S1 Who becomes long-lived: logistic regression on entry features (top-50 entrants).
S2 Band transitions as a Markov chain: yearly transition probabilities, homogeneity test.
S3 Unusual years: per entry year, binomial test of the long-stay share vs the pooled share.
S4 Year-over-year turnover of the December top 50 (Jaccard, Kendall tau).
S5 Popularity concentration: Zipf exponent of monthly posts by rank (1-1000).
S6 Change points in the monthly number of settled characters.
S7 Long-stayer counts vs new IPs entering the top 50 the same year.
S8 Lead-lag between Danbooru posts and Google Trends per country.
out: data/csv/stats-*.csv, data/raw/stats.json
"""
import collections
import csv
import math
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import build_outputs as bo  # noqa: E402
from common import CSV, RAW, save_json  # noqa: E402

M, MI, DM = bo.M, bo.MI, bo.DM
have = sorted(MI[m] for m in DM)
first, last = have[0], have[-1]
W, LONG, SHORT = 24, 12, 2
meta = bo.meta
ipof = lambda c: bo.ip.get(c, "")  # noqa: E731
media = lambda c: meta.get(ipof(c), {}).get("media", "unknown")  # noqa: E731
country = lambda c: meta.get(ipof(c), {}).get("country", "unknown")  # noqa: E731
rank = {c: {MI[m]: r for m, r in d.items()} for c, d in bo.rank.items()}
posts = {MI[m]: {c: n for c, n, *_ in bo.dan[m]} for m in DM}
adult = {MI[m]: {c: a for c, n, s, a in bo.dan[m]} for m in DM}
OUT = {}


def write(name, header, rows, **extra):
    with open(os.path.join(CSV, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    OUT[name[:-4]] = {"header": header, "rows": rows, **extra}
    print(name, len(rows))


def year_ok(y):
    return all(i in have and first + 12 <= i and i + W - 1 <= last for i in range(len(M)) if M[i][:4] == y)


def r4(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 4)


inb = {c: sorted(i for i, r in d.items() if r <= 50) for c, d in rank.items()}
inb = {c: v for c, v in inb.items() if v}

# ---------------- S1 logistic regression
rows, X, y, names = [], [], [], []
ip_hist = collections.defaultdict(list)  # ip -> months where any char of the ip was in band
for c, idx in inb.items():
    for i in idx:
        ip_hist[ipof(c)].append(i)
for c, idx in inb.items():
    e = idx[0]
    if not year_ok(M[e][:4]):
        continue
    t = sum(1 for i in idx if i < e + W)
    best3 = min(rank[c].get(i, 1001) for i in range(e, e + 3))
    pre = sum(1 for i in range(e - 6, e) if rank[c].get(i, 9999) <= 1000)  # months in top 1000 before entry
    ipm = len({i for i in ip_hist[ipof(c)] if e - 12 <= i < e}) if ipof(c) else 0
    p0 = posts[e].get(c, 0)
    ad = adult[e].get(c, 0) / p0 if p0 else 0
    med, ctry = media(c), country(c)
    feats = [math.log(best3), pre / 6, math.log1p(ipm), ad, 1.0 if med == "game" else 0.0,
             1.0 if med == "vtuber" else 0.0, 1.0 if ctry in ("CN", "KR") else 0.0]
    X.append([1.0] + feats)
    y.append(1.0 if t >= LONG else 0.0)
    names.append(c)
FEAT = ["(intercept)", "log best rank in first 3 months", "share of prior 6 months in top 1000",
        "log(1 + months the IP had a top-50 character in the prior year)", "adult share of posts at entry",
        "game IP", "VTuber", "Chinese or Korean IP"]
X, y = np.array(X), np.array(y)


def logit(X, y, l2=1e-6):
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        Wd = p * (1 - p)
        H = X.T @ (X * Wd[:, None]) + l2 * np.eye(X.shape[1])
        g = X.T @ (y - p) - l2 * b
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    p = 1 / (1 + np.exp(-X @ b))
    cov = np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]) + l2 * np.eye(X.shape[1]))
    return b, np.sqrt(np.diag(cov)), p


s1 = []
if len(y) > 30 and 0 < y.sum() < len(y):
    # drop constant columns
    keep = [0] + [j for j in range(1, X.shape[1]) if X[:, j].std() > 0]
    b, se, p = logit(X[:, keep], y)
    for k, j in enumerate(keep):
        z = b[k] / se[k]
        s1.append([FEAT[j], r4(b[k]), r4(se[k]), r4(math.exp(b[k])) if j else None, r4(2 * stats.norm.sf(abs(z)))])
    order = np.argsort(p)
    auc = stats.mannwhitneyu(p[y == 1], p[y == 0]).statistic / (y.sum() * (len(y) - y.sum()))
    top_pred = [[names[i], r4(p[i]), int(y[i])] for i in order[::-1][:25]]
    surprise = [[names[i], r4(p[i]), int(y[i])] for i in order if y[i] == 1][:15]
    write("stats-long-stay-logit.csv", ["feature", "coef", "se", "odds_ratio", "p"], s1,
          n=int(len(y)), n_long=int(y.sum()), auc=r4(auc), top_pred=top_pred, surprise=surprise,
          base_rate=r4(y.mean()))

# ---------------- S2 Markov transitions
def state(r):
    return "A" if r <= 50 else "B" if r <= 200 else "C" if r <= 1000 else "O"


ST = ["A", "B", "C", "O"]
trans = collections.defaultdict(lambda: collections.Counter())  # (year, from) -> Counter(to)
for c, d in rank.items():
    for i in have:
        if i + 1 not in have:
            continue
        a, b2 = d.get(i), d.get(i + 1)
        if a is None:
            continue
        trans[(M[i][:4], state(a))][state(b2) if b2 else "O"] += 1
yrs = sorted({k[0] for k in trans if all(i in have for i in range(len(M)) if M[i][:4] == k[0] and i + 1 <= last)})
s2, s2tests = [], []
for fr in ["A", "B", "C"]:
    tab = []
    for yv in yrs:
        cnt = trans[(yv, fr)]
        n = sum(cnt.values())
        if n:
            s2.append([fr, yv, n] + [r4(cnt[t] / n) for t in ST])
            tab.append([cnt[t] for t in ST])
    tab = np.array(tab)
    tab = tab[:, tab.sum(0) > 0]
    if len(tab) > 2:
        chi, p, dof, _ = stats.chi2_contingency(tab)
        stay = [row[3 + ST.index(fr)] for row in s2 if row[0] == fr]
        m, sd = np.mean(stay), np.std(stay, ddof=1)
        sl = stats.linregress(range(len(stay)), stay)
        cr = np.sqrt(chi / (tab.sum() * (min(tab.shape) - 1)))
        s2tests.append([fr, len(stay), r4(m), r4(sd / m), r4(sl.slope / m * 100), r4(sl.pvalue), r4(p), r4(cr)])
write("stats-transitions.csv", ["from", "year", "n"] + [f"to_{t}" for t in ST], s2)
write("stats-transition-tests.csv", ["from", "years", "mean_stay_prob", "cv", "slope_pct_per_year", "p_trend",
                                    "p_homogeneity", "cramers_v"], s2tests)

# ---------------- S3 unusual entry years
coh = collections.defaultdict(list)
for c, idx in inb.items():
    e = idx[0]
    if year_ok(M[e][:4]):
        coh[M[e][:4]].append((sum(1 for i in idx if i < e + W), c))
tot_n = sum(len(v) for v in coh.values())
pool_long = sum(1 for v in coh.values() for t, _ in v if t >= LONG) / max(1, tot_n)
pool_short = sum(1 for v in coh.values() for t, _ in v if t <= SHORT) / max(1, tot_n)
s3 = []
for yv in sorted(coh):
    v = coh[yv]
    n, kl, ks = len(v), sum(1 for t, _ in v if t >= LONG), sum(1 for t, _ in v if t <= SHORT)
    pl = stats.binomtest(kl, n, pool_long).pvalue
    ps = stats.binomtest(ks, n, pool_short).pvalue
    ips = collections.Counter(ipof(c) for t, c in v if t >= LONG)
    s3.append([yv, n, kl, r4(kl / n), r4(pl), ks, r4(ks / n), r4(ps),
               "; ".join(f"{k or '-'} {n2}" for k, n2 in ips.most_common(4))])
kw = stats.kruskal(*[[t for t, _ in coh[yv]] for yv in sorted(coh)]) if len(coh) > 2 else None
write("stats-unusual-years.csv", ["year", "entrants", "long", "long_share", "p_long_vs_pooled", "short", "short_share",
                                 "p_short_vs_pooled", "long_by_ip"], s3,
      pool_long=r4(pool_long), pool_short=r4(pool_short), bonferroni=r4(0.05 / max(1, len(s3))),
      kruskal_p=r4(kw.pvalue) if kw else None)

# ---------------- S4 December turnover
s4 = []
dec = [i for i in have if M[i].endswith("-12")]
for a, b2 in zip(dec, dec[1:]):
    ta = {c for c, d in rank.items() if d.get(a, 9999) <= 50}
    tb = {c for c, d in rank.items() if d.get(b2, 9999) <= 50}
    both = sorted(ta & tb)
    tau = stats.kendalltau([rank[c][a] for c in both], [rank[c][b2] for c in both]).statistic if len(both) > 3 else None
    s4.append([M[a][:4] + "→" + M[b2][:4], len(ta & tb), r4(len(ta & tb) / len(ta | tb)), r4(tau),
               "; ".join(sorted(ta & tb, key=lambda c: rank[c][b2])[:10])])
if len(s4) > 3:
    sl = stats.linregress(range(len(s4)), [r[1] for r in s4])
    s4trend = {"slope": r4(sl.slope), "p": r4(sl.pvalue), "mean": r4(np.mean([r[1] for r in s4])),
               "cv": r4(np.std([r[1] for r in s4], ddof=1) / np.mean([r[1] for r in s4]))}
else:
    s4trend = {}
write("stats-december-turnover.csv", ["years", "kept_in_top50", "jaccard", "kendall_tau_kept", "kept_names"], s4, trend=s4trend)

# ---------------- S5 Zipf exponent
s5 = []
for i in have:
    v = sorted(posts[i].values(), reverse=True)[:1000]
    v = [x for x in v if x > 0]
    if len(v) < 100:
        continue
    sl = stats.linregress(np.log(np.arange(1, len(v) + 1)), np.log(v))
    s5.append([M[i], r4(-sl.slope), r4(sl.rvalue ** 2), v[0], v[49], v[-1]])
yz = collections.defaultdict(list)
for r in s5:
    yz[r[0][:4]].append(r[1])
ys5 = sorted(y2 for y2 in yz if len(yz[y2]) == 12)
sl = stats.linregress(range(len(ys5)), [np.mean(yz[y2]) for y2 in ys5]) if len(ys5) > 3 else None
write("stats-zipf.csv", ["month", "zipf_exponent", "r2", "posts_rank1", "posts_rank50", "posts_rank1000"], s5,
      yearly=[[y2, r4(np.mean(yz[y2]))] for y2 in ys5], trend_slope=r4(sl.slope) if sl else None, trend_p=r4(sl.pvalue) if sl else None)

# ---------------- S6 change points in settled count (top 50, >=9 of last 12 months)
ser = []
for i in have:
    if i - 11 < first:
        continue
    n = sum(1 for c, idx in inb.items() if sum(1 for k in range(i - 11, i + 1) if rank[c].get(k, 999) <= 50) >= 9)
    ser.append((i, n))
xs = np.array([n for _, n in ser], float)


def segcost(a):
    return ((a - a.mean()) ** 2).sum() if len(a) else 0.0


def binseg(lo, hi, out, minlen=12):
    seg = xs[lo:hi]
    if len(seg) < 2 * minlen:
        return
    base = segcost(seg)
    best, bk = 0, None
    for k in range(lo + minlen, hi - minlen):
        g = base - segcost(xs[lo:k]) - segcost(xs[k:hi])
        if g > best:
            best, bk = g, k
    var = np.var(np.diff(xs)) / 2 or 1.0
    if bk is not None and best / var > 2 * math.log(len(xs)) * 2:  # BIC-like penalty
        out.append(bk)
        binseg(lo, bk, out, minlen)
        binseg(bk, hi, out, minlen)


cps = []
binseg(0, len(xs), cps)
cps = sorted(cps)
bounds = [0] + cps + [len(xs)]
s6 = [[M[ser[a][0]], M[ser[b2 - 1][0]], r4(xs[a:b2].mean()), b2 - a] for a, b2 in zip(bounds, bounds[1:])]
write("stats-settled-changepoints.csv", ["from", "to", "mean_settled", "months"], s6,
      series=[[M[i], n] for i, n in ser])

# ---------------- S7 long-stayers vs new IPs per year
s7 = []
for yv in sorted(coh):
    new_ips = set()
    for c, idx in inb.items():
        ipv = ipof(c)
        if ipv and M[idx[0]][:4] == yv:
            first_ip = min(i for c2, idx2 in inb.items() if ipof(c2) == ipv for i in idx2[:1])
            if M[first_ip][:4] == yv:
                new_ips.add(ipv)
    kl = sum(1 for t, _ in coh[yv] if t >= LONG)
    kl_new = sum(1 for t, c in coh[yv] if t >= LONG and ipof(c) in new_ips)
    s7.append([yv, len(new_ips), kl, kl_new, "; ".join(sorted(new_ips))[:300]])
if len(s7) > 3:
    rho = stats.spearmanr([r[1] for r in s7], [r[2] for r in s7])
    pr = stats.pearsonr([r[1] for r in s7], [r[2] for r in s7])
    rel = {"spearman": r4(rho.statistic), "p_spearman": r4(rho.pvalue), "pearson": r4(pr.statistic), "p_pearson": r4(pr.pvalue),
           "share_long_from_new_ips": r4(sum(r[3] for r in s7) / max(1, sum(r[2] for r in s7)))}
else:
    rel = {}
write("stats-long-vs-new-ips.csv", ["year", "new_ips_in_top50", "long_stayers", "long_from_new_ips", "new_ips"], s7, rel=rel)

# ---------------- S8 lead-lag Danbooru vs Trends
s8 = []
for geo in ["jp", "kr", "us", "tw", "world"]:
    src = bo.src.get(f"trends_{geo}_web")
    if not src:
        continue
    chars = collections.defaultdict(dict)
    for m, d in src.items():
        for c, v in d.items():
            chars[c][MI[m]] = v
    best = []
    for c, tv in chars.items():
        idx = [i for i in have if i in tv and posts[i].get(c)]
        if len(idx) < 36:
            continue
        a = np.array([math.log1p(posts[i].get(c, 0)) for i in have])
        b2 = np.array([math.log1p(tv.get(i, 0) or 0) for i in have])
        da, db = np.diff(a), np.diff(b2)
        if da.std() == 0 or db.std() == 0:
            continue
        cc = {}
        for lag in range(-3, 4):  # lag>0: trends moves first
            x1 = db[:len(db) - lag] if lag > 0 else db[-lag:]
            x2 = da[lag:] if lag > 0 else da[:len(da) + lag]
            cc[lag] = np.corrcoef(x1, x2)[0, 1]
        L = max(cc, key=lambda k: cc[k])
        best.append((L, cc[0], cc[L]))
    if best:
        cnt = collections.Counter(b[0] for b in best)
        s8.append([geo, len(best), r4(np.median([b[1] for b in best])), r4(np.mean([b[0] for b in best])),
                   cnt.get(-1, 0) + cnt.get(-2, 0) + cnt.get(-3, 0), cnt.get(0, 0), cnt.get(1, 0) + cnt.get(2, 0) + cnt.get(3, 0)])
write("stats-lead-lag.csv", ["geo", "characters", "median_same_month_corr", "mean_best_lag",
                             "danbooru_first", "same_month", "trends_first"], s8)

save_json(os.path.join(RAW, "stats.json"), OUT)
for k, v in OUT.items():
    print(k, {kk: vv for kk, vv in v.items() if kk not in ("rows", "header", "series", "top_pred", "surprise")})
    for r in v["rows"][:8]:
        print("  ", r)
