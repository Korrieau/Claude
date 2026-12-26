"""IP and marketability analyses.

M1 IP portfolio: size, share, lifespan, growth, star concentration, hit rate, adult share, IP type.
M2 IP lifecycle by media: share curve after reaching 0.5% of top-1000 posts; survival by media (log-rank).
M3 Market concentration across IPs over time (HHI, IPs needed for 50% of posts).
M4 Character marketability: per-source percentiles, source correlation, two main axes (PCA).
M5 Regional reach (Google Trends JP / KR / US / TW / world) for the top-200 characters and their IPs.
M6 Adult demand by media and its link to staying power.
M7 Speed of decline after peak by media.
out: data/csv/market-*.csv, data/raw/market.json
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
from common import CSV, RAW, load_json, save_json  # noqa: E402

M, MI, DM = bo.M, bo.MI, bo.DM
have = sorted(MI[m] for m in DM)
first, last = have[0], have[-1]
meta = bo.meta
ipof = lambda c: bo.ip.get(c, "")  # noqa: E731
media = lambda k: meta.get(k, {}).get("media", "unknown")  # noqa: E731
ctry = lambda k: meta.get(k, {}).get("country", "unknown")  # noqa: E731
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


def r4(x):
    if x is None:
        return None
    x = float(x)
    return None if math.isnan(x) or math.isinf(x) else round(x, 4)


def mgroup(k):
    m = media(k)
    return "game" if m == "game" else "anime/manga/novel" if m in ("anime", "manga", "novel") else "vtuber" if m == "vtuber" else "other"


# ---------------- monthly IP shares (top 1000 posts)
ipm = collections.defaultdict(lambda: np.zeros(len(M)))
tot = np.zeros(len(M))
for i in have:
    for c, n in posts[i].items():
        if rank[c].get(i, 9999) <= 1000:
            ipm[ipof(c) or "(none)"][i] += n
            tot[i] += n
share = {k: np.where(tot > 0, v / np.maximum(tot, 1), np.nan) for k, v in ipm.items()}
hv = np.array([i in set(have) for i in range(len(M))])

# ---------------- M1 portfolio
inb = lambda c, lo, hi: [i for i, r in rank[c].items() if lo <= r <= hi]  # noqa: E731
chars_of = collections.defaultdict(list)
for c in rank:
    chars_of[ipof(c) or "(none)"].append(c)
W, LONG = 24, 12
rows1 = []
for k, cs in chars_of.items():
    s = share.get(k)
    if s is None or np.nansum(s) == 0:
        continue
    top200 = [c for c in cs if inb(c, 1, 200)]
    if not top200:
        continue
    act = [i for i in have if s[i] >= 0.005]
    li = have[-1]
    r12 = np.nanmean(s[li - 11:li + 1])
    p12 = np.nanmean(s[li - 23:li - 11])
    growth = (r12 / p12 - 1) if p12 > 0 else None
    pk = int(np.nanargmax(s))
    by_c = collections.Counter()
    ad = n_all = 0
    for i in have:
        for c in cs:
            n = posts[i].get(c, 0)
            if n and rank[c].get(i, 9999) <= 1000:
                by_c[c] += n
                ad += adult[i].get(c, 0)
                n_all += n
    tt = sum(by_c.values())
    hhi = sum((v / tt) ** 2 for v in by_c.values()) if tt else None
    star, star_n = by_c.most_common(1)[0] if by_c else ("", 0)
    # hit rate among top-50 entrants with full follow-up
    ent = longn = 0
    for c in cs:
        idx = sorted(inb(c, 1, 50))
        if not idx:
            continue
        e = idx[0]
        if e < first + 12 or e + W - 1 > last:
            continue
        ent += 1
        longn += sum(1 for i in idx if i < e + W) >= LONG
    ever50 = sum(1 for c in cs if inb(c, 1, 50))
    years = len(act) / 12
    first_act = M[act[0]] if act else ""
    # IP type (rule based, documented in dashboard)
    if not act:
        typ = "소형"
    elif years <= 2 and np.nanmax(s) >= 0.01:
        typ = "반짝형"
    elif star_n / max(1, tt) >= 0.5:
        typ = "단일 스타형"
    elif years >= 6 and (hhi or 1) < 0.2:
        typ = "장수 앙상블형"
    elif growth is not None and growth >= 0.3 and act and act[0] >= li - 36:
        typ = "신흥 성장형"
    elif growth is not None and growth <= -0.3:
        typ = "하락형"
    else:
        typ = "안정형"
    rows1.append([k, media(k), ctry(k), typ, len(top200), ever50, r4(np.nansum(s * hv) / hv.sum()), r4(np.nanmax(s)), M[pk],
                  first_act, r4(years), r4(r12), r4(growth), r4(hhi), star, r4(star_n / max(1, tt)), ent, longn,
                  r4(longn / ent) if ent else None, r4(ad / n_all) if n_all else None])
rows1.sort(key=lambda r: -(r[6] or 0))
H1 = ["ip", "media", "country", "type", "chars_top200", "chars_top50", "avg_share", "peak_share", "peak_month", "first_month_0_5pct",
      "years_above_0_5pct", "share_last12", "growth_vs_prev12", "star_concentration_hhi", "top_character", "top_char_share",
      "top50_entrants_followed", "long_stayers", "hit_rate", "adult_share"]
write("market-ip-portfolio.csv", H1, rows1)
# hit rate tests by media group
grp = collections.defaultdict(lambda: [0, 0])
for r in rows1:
    if r[16]:
        g = mgroup(r[0])
        grp[g][0] += r[16]
        grp[g][1] += r[17]
tab = [[v[1], v[0] - v[1]] for v in grp.values()]
p_hit = stats.chi2_contingency(tab)[1] if len(tab) > 1 and all(sum(x) for x in tab) else None
OUT["market-ip-portfolio"]["hit_by_media"] = [[g, v[0], v[1], r4(v[1] / v[0])] for g, v in grp.items()]
OUT["market-ip-portfolio"]["p_hit_by_media"] = r4(p_hit)
OUT["market-ip-portfolio"]["type_counts"] = collections.Counter(r[3] for r in rows1).most_common()
# does an IP with more characters in top-200 keep its share longer? spearman size vs years
big = [r for r in rows1 if r[9]]
if len(big) > 10:
    sp = stats.spearmanr([r[4] for r in big], [r[10] for r in big])
    sp2 = stats.spearmanr([r[13] for r in big], [r[10] for r in big])
    OUT["market-ip-portfolio"]["size_vs_years"] = [r4(sp.statistic), r4(sp.pvalue)]
    OUT["market-ip-portfolio"]["hhi_vs_years"] = [r4(sp2.statistic), r4(sp2.pvalue)]

# ---------------- M2 lifecycle by media
curves = collections.defaultdict(list)
surv = collections.defaultdict(list)
for k, s in share.items():
    act = [i for i in have if s[i] >= 0.005]
    if not act or act[0] < first + 6 or k == "(none)":
        continue
    e = act[0]
    pk = np.nanmax(s[e:])
    curves[mgroup(k)].append([s[e + t] / pk if e + t <= last and not np.isnan(s[e + t]) else None for t in range(61)])
    # duration of first run above 0.25% (allow 2-month gaps)
    j, gap = e, 0
    while j + 1 <= last:
        j += 1
        if s[j] >= 0.0025:
            gap = 0
        else:
            gap += 1
            if gap > 2:
                break
    dur = j - gap - e + 1
    surv[mgroup(k)].append((dur, j < last))
rows2 = []
for g, cv in curves.items():
    for t in range(61):
        v = [x[t] for x in cv if x[t] is not None]
        if len(v) >= 3:
            rows2.append([g, t, len(v), r4(np.median(v)), r4(np.mean(v))])
lr = {}
for a, b in [("game", "anime/manga/novel"), ("vtuber", "anime/manga/novel"), ("game", "vtuber")]:
    if len(surv[a]) > 3 and len(surv[b]) > 3:
        try:
            ca = stats.CensoredData(uncensored=[d for d, ev in surv[a] if ev], right=[d for d, ev in surv[a] if not ev])
            cb = stats.CensoredData(uncensored=[d for d, ev in surv[b] if ev], right=[d for d, ev in surv[b] if not ev])
            lr[f"{a} vs {b}"] = r4(stats.logrank(ca, cb).pvalue)
        except Exception as e:  # noqa: BLE001
            lr[f"{a} vs {b}"] = str(e)[:60]
med = {g: [len(v), r4(np.median([d for d, _ in v]))] for g, v in surv.items()}
write("market-ip-lifecycle.csv", ["media_group", "months_after_entry", "ips", "median_share_vs_peak", "mean_share_vs_peak"], rows2,
      logrank=lr, median_run=med)

# ---------------- M3 concentration
rows3 = []
for i in have:
    sh = sorted((s[i] for s in share.values() if not np.isnan(s[i]) and s[i] > 0), reverse=True)
    if not sh:
        continue
    cum, n50 = 0, 0
    for x in sh:
        cum += x
        n50 += 1
        if cum >= 0.5:
            break
    top = sorted(((s[i], k) for k, s in share.items() if not np.isnan(s[i])), reverse=True)[:5]
    rows3.append([M[i], r4(sum(x * x for x in sh)), n50, len([x for x in sh if x >= 0.005]), "; ".join(f"{k} {x:.1%}" for x, k in top)])
yy = collections.defaultdict(list)
for r in rows3:
    yy[r[0][:4]].append(r)
ys = [y for y in sorted(yy) if len(yy[y]) == 12]
tr3 = {}
if len(ys) > 3:
    for j, nm in [(1, "hhi"), (2, "ips_for_half"), (3, "ips_above_0_5pct")]:
        v = [np.mean([r[j] for r in yy[y]]) for y in ys]
        sl = stats.linregress(range(len(v)), v)
        tr3[nm] = {"first": r4(v[0]), "last": r4(v[-1]), "slope": r4(sl.slope), "p": r4(sl.pvalue)}
write("market-ip-concentration.csv", ["month", "hhi", "ips_for_half_of_posts", "ips_above_0_5pct", "top5"], rows3, trend=tr3)

# ---------------- M4 character marketability
SRC = ["danbooru", "pixiv", "pixiv_novel", "dlsite", "nico", "bilibili", "pixiv_ranking", "trends_jp_web", "trends_jp_youtube",
       "trends_kr_web", "trends_us_web", "trends_tw_web", "trends_world_web"]
pct = collections.defaultdict(lambda: collections.defaultdict(list))
for s in SRC:
    for m in (DM if s == "danbooru" else sorted(bo.src.get(s, {}))):
        d = {c: n for c, n, *_ in bo.dan[m] if rank[c].get(MI[m], 9999) <= 200} if s == "danbooru" else bo.src[s][m]
        items = [(v, c) for c, v in d.items() if v is not None]
        if len(items) < 10:
            continue
        vals = np.array([v for v, _ in items], float)
        rk = stats.rankdata(vals) / len(vals)
        for (v, c), p in zip(items, rk):
            pct[c][s].append(p)
fav = load_json(os.path.join(RAW, "anilist.json"), {})
chars = [c for c in pct if sum(1 for s in SRC if pct[c][s]) >= 4]
mat = np.array([[np.mean(pct[c][s]) if pct[c][s] else np.nan for s in SRC] for c in chars])
use = [j for j, s in enumerate(SRC) if np.sum(~np.isnan(mat[:, j])) >= 30]
corr = []
for a in use:
    row = []
    for b in use:
        ok = ~np.isnan(mat[:, a]) & ~np.isnan(mat[:, b])
        row.append(r4(stats.spearmanr(mat[ok, a], mat[ok, b]).statistic) if ok.sum() >= 20 else None)
    corr.append(row)
# PCA on column-mean-imputed standardized matrix
X = mat[:, use].copy()
cm = np.nanmean(X, 0)
X = np.where(np.isnan(X), cm, X)
Z = (X - X.mean(0)) / (X.std(0) + 1e-9)
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
ev = (S ** 2) / (S ** 2).sum()
sc = Z @ Vt[:2].T
if Vt[0][0] < 0:  # make PC1 point the same way as Danbooru
    Vt[0] *= -1
    sc[:, 0] *= -1
rows4 = []
for n, c in enumerate(chars):
    months50 = len(inb(c, 1, 50))
    tp = sum(posts[i].get(c, 0) for i in have)
    ta = sum(adult[i].get(c, 0) for i in have)
    f = fav.get(c, {}).get("anilist_fav")
    rows4.append([c, ipof(c), media(ipof(c)), r4(sc[n, 0]), r4(sc[n, 1])] + [r4(mat[n, j]) for j in use] +
                 [months50, r4(ta / tp) if tp else None, f if f != "" else None])
rows4.sort(key=lambda r: -(r[3] or 0))
write("market-character-index.csv", ["tag", "ip", "media", "axis1", "axis2"] + [SRC[j] for j in use] +
      ["months_in_top50", "adult_share", "anilist_favourites"], rows4,
      sources=[SRC[j] for j in use], corr=corr, explained=[r4(x) for x in ev[:3]],
      loadings=[[SRC[j], r4(Vt[0][k]), r4(Vt[1][k])] for k, j in enumerate(use)])
# which source percentile predicts staying power?
pred = []
for j in use:
    ok = ~np.isnan(mat[:, j])
    if ok.sum() >= 30:
        r = stats.spearmanr(mat[ok, j], [len(inb(chars[n], 1, 50)) for n in np.where(ok)[0]])
        pred.append([SRC[j], int(ok.sum()), r4(r.statistic), r4(r.pvalue)])
OUT["market-character-index"]["stay_corr"] = pred

# ---------------- M5 regional reach
G = ["jp", "kr", "us", "tw", "world"]
tops = load_json(os.path.join(RAW, "trends_top200.json"), [])
rows5 = []
for c in tops:
    v = []
    for g in G:
        s = bo.src.get(f"trends_{g}_web", {})
        x = [s[m].get(c) for m in s if s[m].get(c) is not None]
        v.append(sum(x) if x else 0.0)
    rows5.append([c, ipof(c), media(ipof(c))] + v)
rk5 = {}
for j, g in enumerate(G):
    vals = [r[3 + j] for r in rows5]
    pr = stats.rankdata(vals) / len(vals) if vals else []
    for r, p in zip(rows5, pr):
        rk5.setdefault(r[0], {})[g] = p
rows5b = []
for r in rows5:
    p = rk5[r[0]]
    over = np.mean([p["kr"], p["us"], p["tw"]])
    nz = sum(1 for j in range(5) if r[3 + j] > 0)
    rows5b.append([r[0], r[1], r[2]] + [r4(p[g]) for g in G] + [r4(over - p["jp"]), nz])
rows5b.sort(key=lambda r: -(r[-2] or 0))
ipreach = collections.defaultdict(list)
for r in rows5b:
    ipreach[r[1]].append(r)
ipr = [[k, len(v)] + [r4(np.mean([x[3 + j] for x in v])) for j in range(5)] + [r4(np.mean([x[8] for x in v]))] for k, v in ipreach.items() if len(v) >= 2]
ipr.sort(key=lambda r: -r[-1])
write("market-regional-reach.csv", ["tag", "ip", "media"] + [f"pct_{g}" for g in G] + ["overseas_minus_jp", "geos_with_signal"], rows5b, ip=ipr)

# ---------------- M6 adult demand
rows6 = []
for c in rank:
    tp = sum(posts[i].get(c, 0) for i in have if rank[c].get(i, 9999) <= 200)
    if tp < 200:
        continue
    ta = sum(adult[i].get(c, 0) for i in have if rank[c].get(i, 9999) <= 200)
    rows6.append([c, ipof(c), mgroup(ipof(c)), r4(ta / tp), len(inb(c, 1, 200))])
bym = collections.defaultdict(list)
for r in rows6:
    bym[r[2]].append(r[3])
kw = stats.kruskal(*[v for v in bym.values() if len(v) > 5]) if len([v for v in bym.values() if len(v) > 5]) > 1 else None
sp6 = stats.spearmanr([r[3] for r in rows6], [r[4] for r in rows6]) if len(rows6) > 10 else None
write("market-adult-demand.csv", ["tag", "ip", "media_group", "adult_share_in_top200", "months_in_top200"],
      sorted(rows6, key=lambda r: -r[3]),
      by_media=[[g, len(v), r4(np.median(v))] for g, v in bym.items()], p_media=r4(kw.pvalue) if kw else None,
      stay_corr=[r4(sp6.statistic), r4(sp6.pvalue)] if sp6 else None)

# ---------------- M7 decline speed after peak by media
dec = collections.defaultdict(list)
for c in rank:
    idx = inb(c, 1, 50)
    if not idx:
        continue
    pk = max(idx, key=lambda i: posts[i].get(c, 0))
    pv = posts[pk].get(c, 0)
    if pk + 1 > last or pv < 50:
        continue
    t = None
    for j in range(pk + 1, last + 1):
        if posts.get(j, {}).get(c, 0) <= pv / 2:
            t = j - pk
            break
    if t is not None:
        dec[mgroup(ipof(c))].append(t)
rows7 = [[g, len(v), r4(np.median(v)), r4(np.mean(v)), r4(np.mean([x <= 1 for x in v]))] for g, v in dec.items()]
mw = {}
for a, b in [("game", "anime/manga/novel"), ("vtuber", "anime/manga/novel"), ("game", "vtuber")]:
    if len(dec[a]) > 5 and len(dec[b]) > 5:
        mw[f"{a} vs {b}"] = r4(stats.mannwhitneyu(dec[a], dec[b]).pvalue)
write("market-decline-speed.csv", ["media_group", "characters", "median_months_to_half", "mean", "share_halved_next_month"], rows7, tests=mw)

save_json(os.path.join(RAW, "market.json"), OUT)
for k, v in OUT.items():
    print(k, {kk: vv for kk, vv in v.items() if kk not in ("rows", "header", "corr", "ip")})
    for r in v["rows"][:6]:
        print("  ", r)
