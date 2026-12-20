"""Multi-angle market analysis (beyond H1). Input: data/standard/<site>.csv. Output: data/analysis/market-<site>.json
and data/analysis/market-cross.json.

Units: rows inside the site's reliable depth (rank <= depth). One row = one character in one month ("seat").

A. Characters
  survival   Spells (all of the depth; also entry into the top 100 where depth >= 100): consecutive months inside the depth, gaps of <= 2 months bridged. Characters already inside
             in the first month are left-censored and left out. Kaplan-Meier by entry-year cohort.
  hazard     Cox proportional hazards on the first spell: media, IP country, entry rank, IP seats at entry,
             same-IP peers at entry, adult share (if the site has it), entry year.
  shapes     K-means on the first 36 months of each spell (share / own peak), k chosen by silhouette (3..7).
  comeback   Return after a gap of >= 6 months. Share of returns that coincide with an IP surge
             (IP seats share in the return month >= 1.5x its mean over the 6 months before).
B. IPs
  ip_conc    Effective number of IPs (1/sum s^2 over IP shares), top-5 IP share, IPs inside the depth.
  lifecycle  Debut = first month the 3-month mean reaches 5% of the IP's own peak. IPs debuting after the first 6 months and reaching the IP top 50: months debut->peak,
             months peak->half (share below half the peak for 3 months running).
  spread     Characters inside the depth per IP-month; elasticity of IP character count to IP share;
             max concurrent characters by media.
  substitute Correlation of month-to-month changes (3-month smoothed shares) between the top 25 IPs.
C. Structure
  media / country  monthly share and per-year slope (Newey-West CI) on the deseasonalised series.
  turnover   entries and exits per month (rate over depth), Spearman rank correlation month to month,
             top-100 overlap year over year.
E. Events
  surges     IP surge = IP share >= 2x its 6-month mean before (and the IP had >= 0.3% before).
             Average share path from -6 to +24 months, months until back below 1.25x baseline.
  season     Calendar-month index (share / that year's mean) by media.
D. Cross-site (market-cross.json)
  overlap    Monthly Jaccard of top-50 lists and Spearman on shared characters, per site pair.
  leadlag    For characters entering the same depth K (the smaller depth) on two sites, entry month difference.
  profile    Mean media and country mix per site.
usage: python analysis_market.py [site ...]
"""
import json
import math
import os
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from statsmodels.duration.hazard_regression import PHReg
from statsmodels.duration.survfunc import SurvfuncRight
from statsmodels.tsa.seasonal import STL

from common import RAW

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(RAW)
STD = os.path.join(ROOT, "standard")
OUT = os.path.join(ROOT, "analysis")
GAP = 2
REF = {"media": "game", "ip_country": "JP"}


def load(site):
    d = pd.read_csv(os.path.join(STD, f"{site}.csv"), low_memory=False)
    d = d[d["rank"] <= d["depth"]].copy()
    months = sorted(d.month.unique())
    d["t"] = d.month.map({m: i for i, m in enumerate(months)})
    d["share"] = d["items"] / d.groupby("month")["items"].transform("sum")
    d["media"] = d["media"].fillna("unknown")
    d["ip_country"] = d["ip_country"].fillna("unknown")
    d["ip"] = d["ip"].fillna("unknown")
    return d, months


def r(x, n=3):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), n)


def nw_slope(y):
    y = np.asarray(y, float)
    X = sm.add_constant(np.arange(len(y)) / 12)
    f = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    lo, hi = f.conf_int()[1]
    return f.params[1], lo, hi, f.pvalues[1]


def deseason(y):
    y = np.asarray(y, float)
    if len(y) < 36:
        return y
    s = STL(y, period=12, robust=True).fit()
    return y - s.seasonal


# ---------- A. characters ----------
def spells(d, T):
    out = []
    for ch, g in d.groupby("character"):
        ts = sorted(g.t.unique())
        start = prev = ts[0]
        for t in ts[1:]:
            if t - prev > GAP + 1:
                out.append((ch, start, prev))
                start = t
            prev = t
        out.append((ch, start, prev))
    s = pd.DataFrame(out, columns=["character", "start", "end"])
    s["dur"] = s.end - s.start + 1
    s["event"] = (s.end < T - 1 - GAP).astype(int)
    s["n"] = s.groupby("character").cumcount()
    return s


def km(sp, months):
    first = sp[(sp.n == 0) & (sp.start > 0)].copy()
    T = len(months)
    first["year"] = [months[t][:4] for t in first.start]
    res = {}
    for y, g in first.groupby("year"):
        if len(g) < 30:
            continue
        sf = SurvfuncRight(g.dur.values, g.event.values)
        tt, ss = sf.surv_times, sf.surv_prob

        def at(k):
            i = np.searchsorted(tt, k, side="right") - 1
            return float(ss[i]) if i >= 0 else 1.0
        follow = T - int(g.start.min())
        curve = [r(at(k)) if k <= follow else None for k in range(1, 61)]
        med = next((k for k in range(1, min(61, follow + 1)) if at(k) <= 0.5), None)
        res[y] = {"n": int(len(g)), "s3": r(at(3)), "s6": r(at(6)) if follow >= 6 else None,
                  "s12": r(at(12)) if follow >= 12 else None, "s24": r(at(24)) if follow >= 24 else None,
                  "median": med, "curve": curve}
    return res


def hazard(d, sp, months, adult):
    first = sp[(sp.n == 0) & (sp.start > 0)].merge(
        d[["character", "t", "rank", "media", "ip_country", "ip", "items", "adult_items"]],
        left_on=["character", "start"], right_on=["character", "t"])
    ipseats = d.groupby(["ip", "t"]).size().rename("ip_seats").reset_index()
    first = first.merge(ipseats, left_on=["ip", "start"], right_on=["ip", "t"], how="left", suffixes=("", "_y"))
    first = first[first.media != "unknown"]
    X = pd.DataFrame({"log_entry_rank": np.log(first["rank"]),
                      "log_ip_peers": np.log1p(first.ip_seats - 1),
                      "entry_year": [(t / 12) for t in first.start]})
    if adult:
        X["adult_share"] = (first.adult_items / first["items"].clip(lower=1)).clip(0, 1)
    for col in ["media", "ip_country"]:
        top = first[col].value_counts()
        keep = [v for v in top.index if top[v] >= 40 and v != REF[col]]
        for v in keep:
            X[f"{col}={v}"] = (first[col] == v).astype(float)
    m = PHReg(first.dur.values, X.values, status=first.event.values, ties="efron").fit()
    ci = m.conf_int()
    out = []
    for i, c in enumerate(X.columns):
        out.append({"var": c, "hr": r(math.exp(m.params[i])), "lo": r(math.exp(ci[i][0])),
                    "hi": r(math.exp(ci[i][1])), "p": r(m.pvalues[i], 4)})
    return {"n": int(len(first)), "events": int(first.event.sum()), "terms": out,
            "ref": "media=game, ip_country=JP"}


def shapes(d, sp, months):
    L = 36
    piv = d.pivot_table(index="character", columns="t", values="share", aggfunc="sum").fillna(0)
    rows, keys = [], []
    for _, s in sp[(sp.dur >= 6) & (sp.start > 0) & (sp.start <= len(months) - 24)].iterrows():
        v = piv.loc[s.character].reindex(range(s.start, s.start + L), fill_value=0).values.astype(float)
        if v.max() <= 0:
            continue
        rows.append(v / v.max())
        keys.append((s.character, int(s.start), int(s.dur)))
    X = np.array(rows)
    best = None
    for k in range(3, 8):
        km_ = KMeans(n_clusters=k, n_init=10, random_state=0).fit(X)
        sc = silhouette_score(X, km_.labels_, sample_size=min(4000, len(X)), random_state=0)
        if best is None or sc > best[0]:
            best = (sc, k, km_)
    sc, k, model = best
    lab = model.labels_
    clusters = []
    names = d.drop_duplicates("character").set_index("character")
    for c in range(k):
        idx = np.where(lab == c)[0]
        cen = model.cluster_centers_[c]
        mem = sorted(idx, key=lambda i: np.linalg.norm(X[i] - cen))  # all members, closest to centroid first
        ex = []
        for i in mem:
            ch = keys[i][0]
            ex.append({"c": ch, "name": names.at[ch, "name_en"], "ko": names.at[ch, "name_ko"]
                       if isinstance(names.at[ch, "name_ko"], str) else None,
                       "ip": names.at[ch, "ip_name_ko"] if isinstance(names.at[ch, "ip_name_ko"], str) else names.at[ch, "ip"],
                       "from": months[keys[i][1]]})
        durs = [keys[i][2] for i in idx]
        clusters.append({"id": c, "n": int(len(idx)), "centroid": [r(x) for x in cen],
                         "peak_month": int(np.argmax(cen)) + 1, "at12": r(cen[11]), "at36": r(cen[35]),
                         "median_dur": int(np.median(durs)), "examples": ex,
                         "media_mix": {m: r(v) for m, v in names.loc[[keys[i][0] for i in idx], "media"]
                                       .value_counts(normalize=True).items()}})
    return {"k": k, "silhouette": r(sc), "n": int(len(X)), "clusters": clusters}


def comeback(d, sp, months):
    multi = sp[sp.n >= 1].copy()
    prev_end = sp.groupby("character").end.shift(1)
    multi["gap"] = (sp.start - prev_end)[multi.index] - 1
    multi = multi[multi.gap >= 6]
    ipshare = d.groupby(["ip", "t"]).share.sum().unstack(fill_value=0)
    ipof = d.drop_duplicates("character").set_index("character").ip
    hit = 0
    for _, s in multi.iterrows():
        ip = ipof[s.character]
        row = ipshare.loc[ip] if ip in ipshare.index else None
        if row is None or s.start < 6:
            continue
        base = row.reindex(range(s.start - 6, s.start), fill_value=0).mean()
        now = row.get(s.start, 0)
        if base > 0 and now >= 1.5 * base:
            hit += 1
    chars = sp[(sp.start > 0) | (sp.n > 0)].character.nunique()
    return {"returns": int(len(multi)), "chars_with_return": int(multi.character.nunique()),
            "chars": int(chars), "rate": r(multi.character.nunique() / max(chars, 1)),
            "with_ip_surge": r(hit / max(len(multi), 1)),
            "gap_median": r(multi.gap.median(), 1), "second_dur_median": r(multi.dur.median(), 1)}


# ---------- B. IPs ----------
def ip_conc(d, months):
    ip = d[d.ip != "unknown"].groupby(["t", "ip"]).share.sum()
    eff, top5, nip = [], [], []
    for t in range(len(months)):
        s = ip.loc[t].values if t in ip.index.get_level_values(0) else np.array([0])
        s = s / s.sum()
        eff.append(r(1 / np.sum(s ** 2), 2))
        top5.append(r(np.sort(s)[::-1][:5].sum()))
        nip.append(int(len(s)))
    out = {"eff_ip": eff, "top5": top5, "n_ip": nip}
    for k in ("eff_ip", "top5", "n_ip"):
        y = deseason(out[k])
        n = len(y)
        a = nw_slope(y[: n // 2]); b = nw_slope(y[n // 2:])
        out[k + "_slope"] = {"first": [r(v) for v in a], "second": [r(v) for v in b]}
    return out


def lifecycle(d, months):
    ip = d[d.ip != "unknown"].groupby(["ip", "t"]).share.sum().unstack(fill_value=0)
    ip = ip.reindex(columns=range(len(months)), fill_value=0)
    rank = ip.rank(axis=0, ascending=False)
    top = ip.index[(rank <= 50).any(axis=1)]
    names = d.drop_duplicates("ip").set_index("ip")
    rows = []
    for k in top:
        v = ip.loc[k].values
        sm3 = pd.Series(v).rolling(3, center=True, min_periods=1).mean().values
        pk = int(np.argmax(sm3))
        debut = int(np.nonzero(sm3 >= 0.05 * sm3[pk])[0][0])
        half = None
        below = sm3 < sm3[pk] / 2
        for t in range(pk + 1, len(v) - 2):
            if below[t] and below[t + 1] and below[t + 2]:
                half = t - pk
                break
        rows.append({"ip": k, "ko": names.at[k, "ip_name_ko"] if isinstance(names.at[k, "ip_name_ko"], str) else k,
                     "media": names.at[k, "media"], "country": names.at[k, "ip_country"],
                     "debut": months[debut], "censored_debut": debut < 6, "peak": months[pk],
                     "to_peak": pk - debut, "to_half": half, "peak_share": r(sm3[pk], 4),
                     "series": [r(x, 4) for x in sm3]})
    new = [x for x in rows if not x["censored_debut"]]
    halfs = [x["to_half"] for x in rows if x["to_half"] is not None]
    return {"ips": sorted(rows, key=lambda x: -x["peak_share"]),
            "new_n": len(new), "to_peak_median": r(np.median([x["to_peak"] for x in new]), 1) if new else None,
            "to_half_median": r(np.median(halfs), 1) if halfs else None,
            "never_half": int(sum(1 for x in rows if x["to_half"] is None))}


def spread(d):
    g = d[d.ip != "unknown"].groupby(["ip", "t"]).agg(n=("character", "size"), s=("share", "sum")).reset_index()
    g = g[g.n >= 1]
    f = sm.OLS(np.log(g.n), sm.add_constant(np.log(g.s))).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(g.ip)[0]})
    med = d.drop_duplicates("ip").set_index("ip").media
    mx = g.groupby("ip").n.max()
    by = {}
    for m, v in mx.groupby(med.reindex(mx.index)):
        if len(v) >= 10:
            by[m] = {"ips": int(len(v)), "median": r(v.median(), 1), "p90": r(v.quantile(.9), 1), "max": int(v.max())}
    top = mx.sort_values(ascending=False)
    names = d.drop_duplicates("ip").set_index("ip").ip_name_ko
    return {"beta": r(f.params.iloc[1]), "ci": [r(x) for x in f.conf_int().iloc[1]],
            "by_media": by, "top": [{"ip": k, "ko": names.get(k) if isinstance(names.get(k), str) else k,
                                     "max": int(v)} for k, v in top.items()]}


def substitute(d, months):
    ip = d[d.ip != "unknown"].groupby(["ip", "t"]).share.sum().unstack(fill_value=0)
    ip = ip.reindex(columns=range(len(months)), fill_value=0)
    pres = (ip > 0).sum(axis=1)
    top = ip[pres >= 24].sum(axis=1).sort_values(ascending=False).index  # every IP present in 24+ months
    x = ip.loc[top].T.rolling(3, min_periods=1).mean().diff().dropna()
    c = x.corr(method="spearman")
    names = d.drop_duplicates("ip").set_index("ip").ip_name_ko
    lab = [names.get(k) if isinstance(names.get(k), str) else k for k in top]
    pairs = []
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            pairs.append((c.iloc[i, j], lab[i], lab[j]))
    pairs.sort()
    return {"labels": lab, "matrix": [[r(v, 2) for v in row] for row in c.values],
            "most_negative": [{"a": a, "b": b, "rho": r(v, 2)} for v, a, b in pairs[:8]],
            "most_positive": [{"a": a, "b": b, "rho": r(v, 2)} for v, a, b in pairs[::-1][:8]],
            "rho_hist": np.histogram([p[0] for p in pairs], bins=np.linspace(-1, 1, 41))[0].tolist(), "pairs": len(pairs),
            "mean_rho": r(np.mean([p[0] for p in pairs]))}


# ---------- C. structure ----------
def mix(d, months, col):
    s = d.groupby(["t", col]).share.sum().unstack(fill_value=0).reindex(range(len(months)), fill_value=0)
    keep = [c for c in s.columns if s[c].mean() >= 0.01 and c != "unknown"]
    out = {}
    for c in keep:
        y = deseason(s[c].values)
        b, lo, hi, p = nw_slope(y)
        n = len(y)
        b2 = nw_slope(y[-60:])
        out[c] = {"series": [r(v, 4) for v in s[c].values], "mean": r(s[c].mean()),
                  "first12": r(s[c].values[:12].mean()), "last12": r(s[c].values[-12:].mean()),
                  "slope": [r(b * 100, 2), r(lo * 100, 2), r(hi * 100, 2), r(p, 4)],
                  "slope_last5y": [r(b2[0] * 100, 2), r(b2[1] * 100, 2), r(b2[2] * 100, 2), r(b2[3], 4)]}
    return out


def turnover(d, months):
    sets = {t: set(g.character) for t, g in d.groupby("t")}
    ranks = {t: g.set_index("character")["rank"] for t, g in d.groupby("t")}
    ent, ext, rho = [None], [None], [None]
    for t in range(1, len(months)):
        a, b = sets[t - 1], sets[t]
        ent.append(r(len(b - a) / len(b)))
        ext.append(r(len(a - b) / len(a)))
        common = list(a & b)
        rho.append(r(stats.spearmanr(ranks[t - 1][common], ranks[t][common])[0]) if len(common) > 10 else None)
    yo = {}
    top100 = {t: set(g.nsmallest(100, "rank").character) for t, g in d.groupby("t")}
    for t in range(12, len(months)):
        if months[t].endswith("-11"):
            yo[months[t][:4]] = r(len(top100[t] & top100[t - 12]) / max(len(top100[t]), 1))
    out = {"entry_rate": ent, "exit_rate": ext, "rank_rho": rho, "top100_yoy": yo}
    for k in ("entry_rate", "rank_rho"):
        y = np.array([v for v in out[k][1:]], float)
        b = nw_slope(deseason(y))
        out[k + "_slope"] = [r(b[0], 4), r(b[1], 4), r(b[2], 4), r(b[3], 4)]
    return out


# ---------- E. events ----------
def surges(d, months):
    ip = d[d.ip != "unknown"].groupby(["ip", "t"]).share.sum().unstack(fill_value=0)
    ip = ip.reindex(columns=range(len(months)), fill_value=0)
    names = d.drop_duplicates("ip").set_index("ip").ip_name_ko
    paths, ev, back = [], [], []
    for k, row in ip.iterrows():
        v = row.values
        last = -99
        for t in range(6, len(v) - 6):
            base = v[t - 6:t].mean()
            if base >= 0.003 and v[t] >= 2 * base and t - last > 12:
                last = t
                seg = [v[t + i] / base if 0 <= t + i < len(v) else np.nan for i in range(-6, 25)]
                paths.append(seg)
                bk = next((i for i in range(1, 25) if t + i < len(v) and v[t + i] < 1.25 * base), None)
                back.append(bk)
                ev.append({"ip": names.get(k) if isinstance(names.get(k), str) else k, "month": months[t],
                           "x": r(v[t] / base, 2), "back": bk})
    P = np.array(paths, float)
    med = [r(np.nanmedian(P[:, i]), 3) for i in range(P.shape[1])] if len(P) else []
    q1 = [r(np.nanpercentile(P[:, i], 25), 3) for i in range(P.shape[1])] if len(P) else []
    q3 = [r(np.nanpercentile(P[:, i], 75), 3) for i in range(P.shape[1])] if len(P) else []
    bk = [b for b in back if b is not None]
    return {"n": len(ev), "median_path": med, "q1": q1, "q3": q3,
            "back_median": r(np.median(bk), 1) if bk else None, "never_back24": int(sum(b is None for b in back)),
            "top": sorted(ev, key=lambda e: -e["x"])}


def season(d, months):
    s = d.groupby(["t", "media"]).share.sum().unstack(fill_value=0).reindex(range(len(months)), fill_value=0)
    out = {}
    cal = np.array([int(m[5:]) for m in months])
    yr = np.array([m[:4] for m in months])
    for c in s.columns:
        if s[c].mean() < 0.01 or c == "unknown":
            continue
        y = s[c].values
        idx = np.zeros(12); cnt = np.zeros(12)
        for Y in set(yr):
            mk = yr == Y
            if mk.sum() < 12:
                continue
            for mm, v in zip(cal[mk], y[mk] / y[mk].mean()):
                idx[mm - 1] += v; cnt[mm - 1] += 1
        out[c] = [r(a / b, 3) if b else None for a, b in zip(idx, cnt)]
    return out


def run(site):
    d, months = load(site)
    T = len(months)
    sp = spells(d, T)
    adult = d.adult_items.notna().any() and d.adult_items.sum() > 0
    res = {"site": site, "months": months, "depth": int(d.depth.iloc[0]),
           "survival": km(sp, months), "hazard": hazard(d, sp, months, adult),
           "survival_top100": km(spells(d[d["rank"] <= 100], T), months) if int(d.depth.iloc[0]) >= 100 else None,
           "shapes": shapes(d, sp, months), "comeback": comeback(d, sp, months),
           "ip_conc": ip_conc(d, months), "lifecycle": lifecycle(d, months), "spread": spread(d),
           "substitute": substitute(d, months), "media": mix(d, months, "media"),
           "country": mix(d, months, "ip_country"), "turnover": turnover(d, months),
           "surges": surges(d, months), "season": season(d, months)}
    if adult:
        a = d.groupby("t").apply(lambda g: g.adult_items.sum() / max(g["items"].sum(), 1)).values
        b = nw_slope(deseason(a))
        res["adult"] = {"series": [r(x, 4) for x in a], "slope": [r(b[0] * 100, 3), r(b[1] * 100, 3), r(b[2] * 100, 3), r(b[3], 4)]}
    with open(os.path.join(OUT, f"market-{site}.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False)
    return d


def cross(ds):
    sites = list(ds)
    out = {"overlap": {}, "leadlag": {}, "profile": {}}
    for s in sites:
        d = ds[s]
        out["profile"][s] = {"media": {k: r(v) for k, v in d.groupby("media").share.sum().div(d.share.sum()).items() if v >= 0.005},
                             "country": {k: r(v) for k, v in d.groupby("ip_country").share.sum().div(d.share.sum()).items() if v >= 0.005}}
    for i in range(len(sites)):
        for j in range(i + 1, len(sites)):
            a, b = ds[sites[i]], ds[sites[j]]
            K = min(50, int(a.depth.iloc[0]), int(b.depth.iloc[0]))
            jac, rho = {}, {}
            for m in sorted(set(a.month) & set(b.month)):
                ta = a[a.month == m].nsmallest(K, "rank").set_index("character")["rank"]
                tb = b[b.month == m].nsmallest(K, "rank").set_index("character")["rank"]
                jac[m] = r(len(set(ta.index) & set(tb.index)) / len(set(ta.index) | set(tb.index)))
                fa = a[a.month == m].set_index("character")["rank"]
                fb = b[b.month == m].set_index("character")["rank"]
                com = fa.index.intersection(fb.index)
                rho[m] = r(stats.spearmanr(fa[com], fb[com])[0]) if len(com) >= 10 else None
            ea = a[a["rank"] <= K].groupby("character").t.min(); eb = b[b["rank"] <= K].groupby("character").t.min()
            com = ea.index.intersection(eb.index)
            com = [c for c in com if ea[c] > 0 and eb[c] > 0]
            diff = (eb[com] - ea[com]).values
            key = f"{sites[i]}|{sites[j]}"
            out["overlap"][key] = {"K": K, "jaccard": jac, "rho": rho,
                                   "jac_mean": r(np.mean(list(jac.values()))),
                                   "rho_mean": r(np.nanmean([v for v in rho.values() if v is not None]))}
            out["leadlag"][key] = {"K": K, "n": int(len(diff)), "median": r(np.median(diff), 1) if len(diff) else None,
                                   "a_first": r(np.mean(diff > 0)) if len(diff) else None,
                                   "same": r(np.mean(diff == 0)) if len(diff) else None,
                                   "b_first": r(np.mean(diff < 0)) if len(diff) else None,
                                   "hist": {int(k): int(v) for k, v in zip(*np.unique(np.clip(diff, -24, 24), return_counts=True))}}
    with open(os.path.join(OUT, "market-cross.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)


if __name__ == "__main__":
    sites = sys.argv[1:] or ["danbooru", "pixiv_ranking", "nico"]
    ds = {}
    for s in sites:
        print("site", s, flush=True)
        ds[s] = run(s)
    if len(ds) >= 2:
        cross(ds)
    print("done")
