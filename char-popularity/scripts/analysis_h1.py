"""H1 analysis per site (spec 1-5, 4-2, 5-3). Input: data/standard/<site>.csv. Output: data/analysis/<site>.json

Steps per site
 1. Reliable depth N (from the standard table).
 2. Monthly H1 metrics inside the depth:
    eff_n      effective number of characters = 1 / sum(share^2) over ranks 1..N
    top_share  share of ranks 1..K (K = 50, or 10 if N < 50) in the depth total
    threshold  items at rank min(100, N)               (how hard it is to get in)
    volume     month_total if the site gives it, else the depth total
 3. Split each series into long trend + yearly repeat + rest (STL, period 12, robust).
 4. Change points on the series without the yearly repeat (PELT, BIC-like penalty), chosen by the data.
 5. Per segment: slope per year with Newey-West 95% CI.
    Reference growth: the steepest clear slope on that site larger than 2% of the mean per year
    (if none: 8% of the mean per year). Margin of "flat": a quarter of it, at least 2% of the mean per year.
    Flat = whole CI inside +-margin. Minimum length: months needed to detect the reference growth
    (5% level, 80% power, AR(1) residuals).
 6. Verdict for H1 on this site: support if the latest segment is flat and at least the minimum length;
    against if the latest segment rises clearly; otherwise inconclusive. Depth < 50: reference only.
 7. Elasticity: log(threshold) and log(eff_n) regressed on log(volume) (full-volume sites only).
 8. Event-type characters: inside the depth in >= 3 different years and >= 4 months, >= 70% of those
    months in at most 2 calendar months, and that concentration unlikely by chance (binomial, corrected for
    the 66 possible month pairs, p < 0.05). Their share of seats per month.
usage: python analysis_h1.py [site ...]   (default: every data/standard/*.csv)
"""
import collections
import csv
import glob
import json
import math
import os
import sys

import numpy as np
import ruptures as rpt
import statsmodels.api as sm
from statsmodels.tsa.seasonal import STL

from common import RAW

ROOT = os.path.dirname(RAW)
STD = os.path.join(ROOT, "standard")
OUT = os.environ.get("H1_OUT") or os.path.join(ROOT, "analysis")
os.makedirs(OUT, exist_ok=True)
FULL_VOLUME = {"danbooru", "reddit", "fourchan_a", "fourchan_v", "fourchan_vg", "ehentai", "dcinside"}


def load(site):
    rows = collections.defaultdict(list)
    with open(os.path.join(STD, f"{site}.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[r["month"]].append(r)
    return rows


def metrics(rows, depth):
    out = {}
    k = 50 if depth >= 50 else 10
    for m in sorted(rows):
        rs = sorted(rows[m], key=lambda r: int(r["rank"]))[:depth]
        x = np.array([float(r["items"]) for r in rs])
        if len(x) < min(depth, 10) or x.sum() == 0:
            continue
        s = x / x.sum()
        tot = rs[0]["month_total"]
        out[m] = {"eff_n": float(1 / (s ** 2).sum()), "top_share": float(s[:k].sum()),
                  "threshold": float(x[min(100, depth) - 1]) if len(x) >= min(100, depth) else float("nan"),
                  "volume": float(tot) if tot not in ("", None) else float(x.sum()),
                  "gap": any("gap" in (r["flags"] or "") for r in rs)}
    return out, k


def ar1(r):
    r = r - r.mean()
    return float(np.clip((r[1:] * r[:-1]).sum() / max((r ** 2).sum(), 1e-12), -0.9, 0.9))


def segments(y):
    n = len(y)
    sigma = np.std(np.diff(y)) / math.sqrt(2) or 1e-9
    algo = rpt.Pelt(model="l2", min_size=12).fit(y.reshape(-1, 1))
    bkps = algo.predict(pen=3 * math.log(n) * sigma ** 2)
    out, a = [], 0
    for b in bkps:
        out.append((a, b))
        a = b
    return out


def slope_ci(y):
    t = np.arange(len(y)) / 12.0
    X = sm.add_constant(t)
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    b, se = fit.params[1], fit.bse[1]
    return float(b), float(b - 1.96 * se), float(b + 1.96 * se), float(np.std(fit.resid)), ar1(fit.resid)


def min_length(b, sigma, rho):
    """Months needed to detect slope b (per year) at 5% / 80% power with AR(1) residuals."""
    if b == 0:
        return None
    infl = (1 + rho) / (1 - rho)
    years = ((2.8 * sigma / abs(b)) ** 2 * 12 * infl) ** (1 / 3)   # SE(b) ~ sigma*sqrt(12/T^3) for T years
    return int(math.ceil(years * 12))


def analyse_series(months, y):
    y = np.asarray(y, float)
    ok = ~np.isnan(y)
    months = [m for m, o in zip(months, ok) if o]
    y = y[ok]
    if len(y) < 36:
        return {"note": "too short"}
    stl = STL(y, period=12, robust=True).fit()
    desea = y - stl.seasonal
    segs = segments(desea)
    seg_out = []
    for a, b in segs:
        bb, lo, hi, sd, rho = slope_ci(desea[a:b])
        seg_out.append({"from": months[a], "to": months[b - 1], "n": b - a, "mean": float(desea[a:b].mean()),
                        "slope_per_year": bb, "ci": [lo, hi], "resid_sd": sd, "ar1": rho})
    mean = float(np.mean(desea))
    floor = 0.02 * abs(mean)          # below 2% of the mean per year a change is treated as practically nil
    clear = [s for s in seg_out if (s["ci"][0] > 0 or s["ci"][1] < 0) and abs(s["slope_per_year"]) > floor]
    steep = max(clear, key=lambda s: abs(s["slope_per_year"]), default=None)
    ref = abs(steep["slope_per_year"]) if steep else 4 * floor   # growth we must be able to detect
    margin = max(ref / 4, floor)
    for s in seg_out:
        s["flat"] = bool(-margin <= s["ci"][0] and s["ci"][1] <= margin)
        s["min_len"] = min_length(ref, s["resid_sd"], s["ar1"])
    last = seg_out[-1]
    if last["flat"] and (last["min_len"] is None or last["n"] >= last["min_len"]):
        verdict = "flat"
    elif last["ci"][0] > 0 and not last["flat"]:
        verdict = "rising"
    elif last["ci"][1] < 0 and not last["flat"]:
        verdict = "falling"
    else:
        verdict = "unclear"
    return {"months": months, "raw": y.tolist(), "trend": stl.trend.tolist(), "seasonal": stl.seasonal.tolist(),
            "seasonal_amp": float(np.ptp(stl.seasonal[:12])), "segments": seg_out, "flat_margin": margin,
            "reference_slope": ref, "reference_from": (steep["from"] + ".." + steep["to"]) if steep else "8% of mean per year",
            "verdict": verdict}


def elasticity(ms, x, y):
    x, y = np.log(np.asarray(x, float)), np.log(np.asarray(y, float))
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 24:
        return None
    fit = sm.OLS(y[ok], sm.add_constant(x[ok])).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    return {"beta": float(fit.params[1]), "ci": [float(fit.conf_int()[1][0]), float(fit.conf_int()[1][1])]}


def event_type(rows, depth):
    seen = collections.defaultdict(list)
    info = {}
    for m, rs in rows.items():
        for r in rs:
            if int(r["rank"]) <= depth:
                seen[r["character"]].append(m)
                info[r["character"]] = (r["name_en"], r["name_ko"], r["ip"])
    from scipy.stats import binom
    ev = {}
    for c, ms in seen.items():
        years = {m[:4] for m in ms}
        if len(years) < 3 or len(ms) < 4:
            continue
        cal = collections.Counter(m[5:] for m in ms)
        top2 = sum(n for _, n in cal.most_common(2))
        # chance of so many appearances in 2 calendar months if months were random (x66 pairs of months)
        p = min(1.0, 66 * binom.sf(top2 - 1, len(ms), 2 / 12))
        if top2 / len(ms) >= 0.7 and p < 0.05:
            ev[c] = {"name_en": info[c][0], "name_ko": info[c][1], "ip": info[c][2], "months_in_depth": len(ms),
                     "years": len(years), "peak_months": [k for k, _ in cal.most_common(2)], "p": float(p)}
    share = {m: sum(1 for r in rs if int(r["rank"]) <= depth and r["character"] in ev) / depth
             for m, rs in rows.items()}
    return ev, share


def run(site):
    rows = load(site)
    depth = min(int(next(iter(rows.values()))[0]["depth"]), int(os.environ.get("DEPTH_CAP", 10**6)))
    res = {"site": site, "depth": depth, "reference_only": depth < 50}
    if depth < 10:
        res["note"] = "depth below 10: no H1 metrics"
        json.dump(res, open(os.path.join(OUT, f"{site}.json"), "w"), ensure_ascii=False)
        print(site, "depth", depth, "skipped")
        return res
    met, k = metrics(rows, depth)
    ms = sorted(met)
    res["top_k"] = k
    res["series"] = {}
    for key in ("eff_n", "top_share", "threshold"):
        res["series"][key] = analyse_series(ms, [met[m][key] for m in ms])
    res["gap_months"] = [m for m in ms if met[m]["gap"]]
    if site in FULL_VOLUME:
        vol = [met[m]["volume"] for m in ms]
        res["elasticity"] = {"threshold": elasticity(ms, vol, [met[m]["threshold"] for m in ms]),
                             "eff_n": elasticity(ms, vol, [met[m]["eff_n"] for m in ms])}
    ev, share = event_type(rows, depth)
    res["event_type"] = {"n": len(ev), "characters": ev, "seat_share": share}
    # H1 reading: eff_n and top_share flat (or eff_n falling) = support; eff_n rising = against.
    # threshold rising with volume is what H1 expects (more material, same number of seats).
    e, t = res["series"]["eff_n"].get("verdict"), res["series"]["top_share"].get("verdict")
    if e in ("flat", "falling") and t in ("flat", "rising", "falling"):
        res["verdict"] = "support" if e == "flat" and t == "flat" else "support (partly)"
    elif e == "rising":
        res["verdict"] = "against"
    else:
        res["verdict"] = "inconclusive"
    if res["reference_only"]:
        res["verdict"] += " (reference only: depth < 50)"
    with open(os.path.join(OUT, f"{site}.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False)
    s = res["series"]["eff_n"]
    print(site, "depth", depth, "verdict", res["verdict"], "segments",
          [(g["from"], g["to"], round(g["slope_per_year"], 1), g["flat"], g["min_len"]) for g in s.get("segments", [])],
          "event-type", len(ev))
    return res


if __name__ == "__main__":
    sites = sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(STD, "*.csv")))]
    for s in sites:
        run(s)
