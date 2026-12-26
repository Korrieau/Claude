"""Numerical tests of the hypothesis:
"the number of short-term and long-term popular characters is roughly constant every year".

Approaches
A. Entry cohorts with a fixed 24-month follow-up (removes right-censoring):
   per entry year, entrants split by months in band within 24 months of entry.
B. Calendar-year stock: average monthly number of characters in band by tenure-to-date.
C. Turnover: month-to-month retention and December-to-December overlap.
D. Attention concentration: share of band posts held by settled (>=12 months) characters.
Each yearly series gets: mean, SD, CV, Poisson dispersion test (constant-rate check),
linear trend (slope, % of mean per year, p), Spearman rho, and for A a chi-square
homogeneity test of the short/mid/long mix.
Robustness: gap 1 month, safe-only ranking, Pixiv daily-ranking based ranks.
out: data/csv/hypothesis-tests.csv, hypothesis-yearly.csv, data/raw/hypothesis.json
"""
import collections
import json
import os
import statistics
import sys

from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import build_outputs as bo  # noqa: E402
from common import CSV, RAW, load_json, save_json  # noqa: E402

M, MI, DM = bo.M, bo.MI, bo.DM
W = 24            # follow-up window (months)
SHORT, LONG = 2, 12
BANDS = [("1-50", 1, 50), ("51-200", 51, 200), ("201-1000", 201, 1000)]


def ranks_from(rows_by_month):
    """{month: [tag,...] sorted} -> {tag: {month_idx: rank}}"""
    rk = collections.defaultdict(dict)
    for m, tags in rows_by_month.items():
        for r, c in enumerate(tags, 1):
            rk[c][MI[m]] = r
    return rk


def series_stats(name, ys, vals):
    k = len(vals)
    mean = statistics.mean(vals)
    sd = statistics.stdev(vals) if k > 1 else 0
    disp = (k - 1) * sd ** 2 / mean if mean else 0
    p_disp = stats.chi2.sf(disp, k - 1) if mean else 1
    lr = stats.linregress([int(y) for y in ys], vals)
    rho = stats.spearmanr([int(y) for y in ys], vals)[0] if len(set(vals)) > 1 else 0.0
    if not all(float(v).is_integer() for v in vals) or max(vals) <= 1:
        p_disp = None  # dispersion test only applies to counts
    return {"series": name, "years": f"{ys[0]}-{ys[-1]}", "n_years": k, "mean": round(mean, 2), "sd": round(sd, 2),
            "cv": round(sd / mean, 3) if mean else None, "dispersion_index": round(disp / (k - 1), 2) if k > 1 else None,
            "p_constant_rate": round(p_disp, 4) if p_disp is not None else None, "slope_per_year": round(lr.slope, 3),
            "slope_pct_of_mean": round(100 * lr.slope / mean, 1) if mean else None, "p_trend": round(lr.pvalue, 4),
            "spearman_rho": round(rho, 3), "verdict": verdict(sd / mean if mean else 0, lr.pvalue, lr.slope / mean if mean else 0)}


def verdict(cv, p_trend, rel_slope):
    if p_trend < 0.05 and abs(rel_slope) >= 0.03:
        return "trend " + ("up" if rel_slope > 0 else "down")
    if cv <= 0.15:
        return "roughly constant"
    if cv <= 0.30:
        return "moderate variation"
    return "large variation"


def analyze(label, rk, months_avail, gap=0):
    have = set(months_avail)
    first, last = min(have), max(have)
    out_tests, out_year, detail = [], [], {}
    for band, lo, hi in BANDS:
        inb = {c: sorted(i for i, r in d.items() if lo <= r <= hi) for c, d in rk.items()}
        inb = {c: v for c, v in inb.items() if v}
        # ---- A. cohorts, fixed window
        coh = collections.defaultdict(lambda: collections.Counter())
        coh_first = collections.defaultdict(lambda: collections.Counter())
        dist = collections.defaultdict(list)
        spl = collections.defaultdict(list)
        who = collections.defaultdict(list)
        for c, idx in inb.items():
            e = idx[0]
            if e < first + 12 or e + W - 1 > last:  # skip left-censored first year and incomplete follow-up
                continue
            t = sum(1 for i in idx if i < e + W)
            # first continuous spell (gap allowed)
            L, prev = 1, e
            for i in idx[1:]:
                if i - prev - 1 <= gap:
                    L += 1 if i - prev == 1 else (i - prev)
                    prev = i
                else:
                    break
            y = M[e][:4]
            dist[y].append(t)
            spl[y].append((min(L, W), L < W))  # (duration, event observed within window)
            coh[y]["n"] += 1
            coh[y]["short" if t <= SHORT else "long" if t >= LONG else "mid"] += 1
            coh_first[y]["long_first_spell"] += L >= LONG
            who[y].append((t, c))
        ys = sorted(y for y in coh if all(i in have and i >= first + 12 and i + W - 1 <= last for i in range(len(M)) if M[i][:4] == y))
        if len(ys) >= 3:
            for key, nm in (("n", "entrants"), ("short", f"short(<= {SHORT} of first {W}m)"),
                            ("mid", "mid"), ("long", f"long(>= {LONG} of first {W}m)")):
                out_tests.append({"basis": label, "band": band, "approach": "A cohort", **series_stats(nm, ys, [coh[y][key] for y in ys])})
            out_tests.append({"basis": label, "band": band, "approach": "A cohort",
                              **series_stats(f"long first spell(>= {LONG}m)", ys, [coh_first[y]["long_first_spell"] for y in ys])})
            tab = [[coh[y]["short"], coh[y]["mid"], coh[y]["long"]] for y in ys]
            tab = [r for r in tab if sum(r)]
            cols = [j for j in range(3) if any(r[j] for r in tab)]   # drop an all-zero column
            tab = [[r[j] for j in cols] for r in tab]
            if len(tab) < 2 or len(cols) < 2:
                continue
            chi2, p, dof, _ = stats.chi2_contingency(tab)
            out_tests.append({"basis": label, "band": band, "approach": "A cohort", "series": "mix short/mid/long",
                              "years": f"{ys[0]}-{ys[-1]}", "n_years": len(ys), "p_constant_rate": round(p, 4),
                              "verdict": "same mix every year" if p >= 0.05 else "mix differs between years",
                              "chi2": round(chi2, 1)})
            # E. distribution shape: each cohort's months-in-band distribution vs all other cohorts (KS),
            # F. survival of the first spell: each cohort vs all others (log-rank)
            ks_p, lr_p = [], []
            for y in ys:
                rest = [v for z in ys if z != y for v in dist[z]]
                ks_p.append(stats.ks_2samp(dist[y], rest).pvalue)
                a = stats.CensoredData(uncensored=[d for d, ev in spl[y] if ev], right=[d for d, ev in spl[y] if not ev])
                b = stats.CensoredData(uncensored=[d for z in ys if z != y for d, ev in spl[z] if ev],
                                       right=[d for z in ys if z != y for d, ev in spl[z] if not ev])
                lr_p.append(stats.logrank(a, b).pvalue)
            nyrs = len(ys)
            for nm, ps in (("tenure distribution vs other years (KS)", ks_p), ("first-spell survival vs other years (log-rank)", lr_p)):
                bad = [y for y, p in zip(ys, ps) if p < 0.05 / nyrs]
                out_tests.append({"basis": label, "band": band, "approach": "E/F distribution", "series": nm,
                                  "years": f"{ys[0]}-{ys[-1]}", "n_years": nyrs, "p_constant_rate": round(min(ps), 4),
                                  "verdict": "same every year" if not bad else "differs: " + ",".join(bad)})
            for y in ys:
                out_year.append({"basis": label, "band": band, "approach": "A cohort", "year": y, "entrants": coh[y]["n"],
                                 "short": coh[y]["short"], "mid": coh[y]["mid"], "long": coh[y]["long"],
                                 "long_first_spell": coh_first[y]["long_first_spell"],
                                 "long_names": [c for t, c in sorted(who[y], reverse=True) if t >= LONG][:12]})
        # ---- B. stock by tenure, C. turnover, D. concentration
        cum = collections.Counter()
        year = collections.defaultdict(lambda: collections.defaultdict(list))
        prev = None
        mem_by_month = {}
        for i in sorted(have):
            cur = {c for c, d in rk.items() if lo <= d.get(i, 0) <= hi}
            mem_by_month[i] = cur
            y = M[i][:4]
            fresh = sum(1 for c in cur if cum[c] < 3)
            settled = sum(1 for c in cur if cum[c] >= 12)
            year[y]["fresh"].append(fresh)
            year[y]["settled"].append(settled)
            if prev is not None and prev:
                year[y]["retention"].append(len(cur & prev) / len(prev))
            if label == "danbooru" and M[i] in bo.dan:
                posts = {c: n for c, n, *_ in bo.dan[M[i]]}
                tot = sum(posts.get(c, 0) for c in cur)
                year[y]["settled_share"].append(sum(posts.get(c, 0) for c in cur if cum[c] >= 12) / tot if tot else 0)
            for c in cur:
                cum[c] += 1
            prev = cur
        full = [y for y in sorted(year) if len(year[y]["fresh"]) == 12 and int(y) >= int(M[first][:4]) + 2]  # settled needs >= 12 months of history
        if len(full) >= 3:
            for key, nm in (("fresh", "stock: in band < 3 months so far"), ("settled", "stock: in band >= 12 months so far"),
                            ("retention", "month-to-month retention"), ("settled_share", "posts share of settled chars")):
                vals = [statistics.mean(year[y][key]) for y in full if year[y][key]]
                if len(vals) == len(full):
                    out_tests.append({"basis": label, "band": band, "approach": "B/C/D yearly", **series_stats(nm, full, vals)})
            dec = [i for i in sorted(have) if M[i].endswith("-12")]
            ov = [(M[a][:4], len(mem_by_month[a] & mem_by_month[b]) / max(len(mem_by_month[a]), 1)) for a, b in zip(dec, dec[1:]) if b - a == 12]
            if len(ov) >= 3:
                out_tests.append({"basis": label, "band": band, "approach": "B/C/D yearly",
                                  **series_stats("Dec-to-Dec overlap", [y for y, _ in ov], [v for _, v in ov])})
            for y in full:
                out_year.append({"basis": label, "band": band, "approach": "B/C/D yearly", "year": y,
                                 **{k: round(statistics.mean(year[y][k]), 4) for k in ("fresh", "settled", "retention", "settled_share") if year[y][k]}})
    return out_tests, out_year


def danbooru_ranks(metric="all"):
    rows = {}
    for m in DM:
        lst = bo.dan[m]
        if metric == "safe":
            lst = sorted(lst, key=lambda x: (-x[2], x[0]))
        rows[m] = [c for c, *_ in lst]
    return ranks_from(rows)


def pixiv_ranking_ranks(key="pixiv_ranking"):
    rows = {}
    for m, d in bo.src.get(key, {}).items():
        if m in MI and d:
            rows[m] = [c for c, _ in sorted(d.items(), key=lambda x: -x[1])]
    return ranks_from(rows), [MI[m] for m in rows]


tests, yearly = [], []
dm_idx = [MI[m] for m in DM]
for label, rk, avail, gap in (("danbooru", danbooru_ranks(), dm_idx, 0),
                              ("danbooru_gap1", danbooru_ranks(), dm_idx, 1),
                              ("danbooru_safe_only", danbooru_ranks("safe"), dm_idx, 0)):
    if label == "danbooru_gap1":
        # fill single-month holes for membership
        rk2 = {}
        for c, d in rk.items():
            d2 = dict(d)
            for i in list(d):
                if i + 2 in d and i + 1 not in d:
                    d2[i + 1] = max(d[i], d[i + 2])
            rk2[c] = d2
        rk = rk2
    t, y = analyze(label, rk, avail, gap)
    tests += t
    yearly += y
prk, pav = pixiv_ranking_ranks()
if len(pav) >= 48:
    t, y = analyze("pixiv_daily_ranking", prk, pav)
    tests += [x for x in t if x["band"] in ("1-50", "51-200")]
    yearly += [x for x in y if x["band"] in ("1-50", "51-200")]
# Pixiv search counts for Pixiv's own top characters (needs enough months with 200 characters)
ork, oav = pixiv_ranking_ranks("pixiv_own")
oav = [i for i in oav if len(bo.src["pixiv_own"].get(M[i], {})) >= 45]   # band 1-50 needs the own top 50
if len(oav) >= 48:
    t, y = analyze("pixiv_search_own", ork, sorted(oav))
    tests += [x for x in t if x["band"] == "1-50"]
    yearly += [x for x in y if x["band"] == "1-50"]
# Other sources' own rankings (build_native.py), independent of Danbooru
for label, fn, min_chars, bands, start in (
        ("nico_native", "nico_native_rank.json", 200, ("1-50", "51-200"), "2014-12"),
        # Reddit art subs are thin before 2019 (often < 40 named characters a month)
        ("reddit_native", "reddit_native_rank.json", 0, ("1-50",), "2019-01")):
    nat = load_json(os.path.join(RAW, fn), {})
    rows = {m: [r[0] for r in v] for m, v in nat.items() if m in MI and m >= start and len(v) >= min_chars}
    if len(rows) >= 48:
        t, y = analyze(label, ranks_from(rows), sorted(MI[m] for m in rows))
        tests += [x for x in t if x["band"] in bands]
        yearly += [x for x in y if x["band"] in bands]


def write(name, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    import csv
    with open(os.path.join(CSV, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


write("hypothesis-tests.csv", tests)
write("hypothesis-yearly.csv", yearly)
save_json(os.path.join(RAW, "hypothesis.json"), {"tests": tests, "yearly": yearly, "window": W, "short": SHORT, "long": LONG,
                                                  "months": len(DM)})


# ---------------- definition sensitivity: no fixed definition of short/long, so scan a grid
def sensitivity(rk, avail):
    have = set(avail)
    first, last = min(have), max(have)
    out, quant = [], []
    for band, lo, hi in BANDS:
        idxs = [sorted(i for i, r in d.items() if lo <= r <= hi) for d in rk.values()]
        idxs = [v for v in idxs if v]
        for Wn in (12, 24, 36):
            ys = sorted({M[i][:4] for i in have if all(j in have and j >= first + 12 and j + Wn - 1 <= last
                                                        for j in range(len(M)) if M[j][:4] == M[i][:4])})
            if len(ys) < 3:
                continue
            ts = collections.defaultdict(list)
            for v in idxs:
                e = v[0]
                y = M[e][:4]
                if y in ys:
                    ts[y].append(sum(1 for i in v if i < e + Wn))
            for kind, ths in (("short", (1, 2, 3, 6)), ("long", (3, 6, 9, 12, 18, 24, 36))):
                for th in ths:
                    if th > Wn:
                        continue
                    vals = [sum(1 for t in ts[y] if (t <= th if kind == "short" else t >= th)) for y in ys]
                    st = series_stats(f"{kind} {th}/{Wn}", ys, vals)
                    out.append({"band": band, "window": Wn, "kind": kind, "threshold": th, "mean": st["mean"], "cv": st["cv"],
                                "p_constant_rate": st["p_constant_rate"], "slope_pct_of_mean": st["slope_pct_of_mean"],
                                "p_trend": st["p_trend"], "verdict": st["verdict"], "years": st["years"],
                                "values": "|".join(map(str, vals))})
            if Wn == 36:
                for y in ys:
                    v = sorted(ts[y])
                    q = lambda p: v[min(len(v) - 1, int(p * len(v)))]  # noqa: E731
                    quant.append({"band": band, "entry_year": y, "n": len(v), "median": q(.5), "p75": q(.75), "p90": q(.9),
                                  "p95": q(.95), "max": v[-1], "mean": round(statistics.mean(v), 2)})
    return out, quant


sens, quant = sensitivity(danbooru_ranks(), dm_idx)
write("hypothesis-sensitivity.csv", sens)
write("hypothesis-tenure-quantiles.csv", quant)
hj = os.path.join(RAW, "hypothesis.json")
d = json.load(open(hj))
d["sensitivity"], d["quantiles"] = sens, quant
save_json(hj, d)

for t in tests:
    if t["basis"] == "danbooru":
        print(t["band"], t["approach"][:1], t["series"][:38].ljust(38), t.get("mean"), t.get("cv"), t.get("p_constant_rate"), t.get("slope_pct_of_mean"), t.get("p_trend"), t["verdict"])
