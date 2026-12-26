"""Extra cross-cutting analyses for the report (sections 4.11-4.13).

A. Design of new vs lasting characters by entry era (Danbooru, Pixiv ranking).
B. Which site picks up a work first: IP entry and peak lags between sites.
C. Drawn vs talked about: image sites (Danbooru, Pixiv) vs discussion sites
   (Reddit, 4chan /a/), by character, media, origin country and gender.
B and C use the top 18 characters of every site each month, so that sites of
different ranking depth are compared on equal terms.

Inputs: data/standard/*.csv, report/data/explore-*.json, report/data/traits-*.json,
report/data/ipprof.json. Output: report/data/deep.json
"""
from scipy.stats import fisher_exact, chi2_contingency
import json
import math
import os
from collections import defaultdict

import numpy as np
import pandas as pd

from analysis_market import load as _load

KCOMMON = 18  # shallowest judged/reference depth (4chan /a/); B and C compare sites at this same depth


def load(site, k=KCOMMON):
    d, months = _load(site)
    d = d[d["rank"] <= k].copy()
    d["share"] = d["items"] / d.groupby("month")["items"].transform("sum")
    return d, months

HERE = os.path.dirname(os.path.abspath(__file__))
RD = os.path.join(HERE, "..", "report", "data")
ERAS = [("2015~2017", 2015, 2017), ("2018~2020", 2018, 2020), ("2021~2023", 2021, 2023), ("2024~2026", 2024, 2026)]
ALL = ["danbooru", "pixiv_ranking", "nico", "reddit", "fourchan_a"]
JUDGED = ["danbooru", "pixiv_ranking", "nico"]


def jl(name):
    with open(os.path.join(RD, name), encoding="utf-8") as f:
        return json.load(f)


TRAITS = {}
for s in JUDGED:
    TRAITS.update(jl(f"traits-{s}.json")["chars"])
CHARMETA, IPNAME = {}, {}
for s in JUDGED:
    for r in jl(f"explore-{s}.json")["chars"]:
        CHARMETA.setdefault(r[0], {"name": r[1], "ip": r[2], "media": r[4], "country": r[5]})
IPMETA = {}
for p in jl("ipprof.json")["ips"]:
    IPNAME[p["id"]] = p["name"]
    IPMETA[p["id"]] = {"media": p["media"], "country": p["country"]}
STDIP = {}
for s_ in ALL:
    for c, ip in pd.read_csv(os.path.join(HERE, "..", "data", "standard", f"{s_}.csv"), usecols=["character", "ip"]).dropna().drop_duplicates("character").values:
        STDIP.setdefault(c, ip)


# Talk-side characters whose title matches are ambiguous or generic words (excluded from C).
NOISE_C = {"sakamoto", "premiere", "pretty_big", "megalo", "iron_fortress", "lovepon"}
# Hand-checked origin for talk-side characters that have no IP metadata: (ip, media, country, gender).
MANUAL = {
    "kurapika": ("hunter_x_hunter", "manga", "JP", "male"), "meruem": ("hunter_x_hunter", "manga", "JP", "male"),
    "yhwach": ("bleach", "manga", "JP", "male"), "yamcha": ("dragon_ball", "manga", "JP", "male"),
    "tenshinhan": ("dragon_ball", "manga", "JP", "male"), "kinemon": ("one_piece", "manga", "JP", "male"),
    "arlong": ("one_piece", "manga", "JP", "male"), "soul_king": ("one_piece", "manga", "JP", "male"),
    "tashigi": ("one_piece", "manga", "JP", "female"), "pico_(boku_no_pico)": ("boku_no_pico", "anime", "JP", "male"),
    "akame_(akame_ga_kill!)": ("akame_ga_kill!", "manga", "JP", "female"), "esdeath": ("akame_ga_kill!", "manga", "JP", "female"),
    "takagi-san": ("karakai_jouzu_no_takagi-san", "manga", "JP", "female"), "amane_misa": ("death_note", "manga", "JP", "female"),
    "zero_(zero_kara_hajimeru_mahou_no_sho)": ("zero_kara_hajimeru_mahou_no_sho", "novel", "JP", "female"),
    "saiki_kusuo": ("saiki_kusuo_no_psi_nan", "manga", "JP", "male"), "kylo_ren": ("star_wars", "other", "US", "male"),
    "grogu": ("star_wars", "other", "US", "male"), "izetta": ("shuumatsu_no_izetta", "anime", "JP", "female"),
    "lara_croft": ("tomb_raider", "game", "other", "female"), "luluco": ("uchuu_patrol_luluco", "anime", "JP", "female"),
    "thanos": ("marvel", "western_comic", "US", "male"), "slime_(megami_tensei)": ("megami_tensei", "game", "JP", "unknown"),
    "jashin-chan": ("jashin-chan_dropkick", "manga", "JP", "female"), "arslan": ("arslan_senki", "novel", "JP", "male"),
    "moroha": ("hanyou_no_yashahime", "anime", "JP", "female"), "totoro": ("tonari_no_totoro", "anime", "JP", "unknown"),
    "discord_(my_little_pony)": ("my_little_pony", "western_anim", "US", "male"), "haze_(black_survival)": ("black_survival", "game", "KR", "female"),
    "akatsuki_(log_horizon)": ("log_horizon", "novel", "JP", "female"), "the_beast_(over_the_garden_wall)": ("over_the_garden_wall", "western_anim", "US", "male"),
}


def bh(ps):
    """Benjamini-Hochberg adjusted p-values (None stays None)."""
    idx = [i for i, p in enumerate(ps) if p is not None]
    m = len(idx); out = [None] * len(ps)
    order = sorted(idx, key=lambda i: ps[i]); prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]; prev = min(prev, ps[i] * m / rank); out[i] = prev
    return out


def cmeta(c):
    m = dict(CHARMETA.get(c, {}))
    if c in MANUAL:
        ip, md, co, g = MANUAL[c]
        m.setdefault("ip", ip)
        if m.get("media", "unknown") in ("unknown", None): m["media"] = md
        if m.get("country", "unknown") in ("unknown", None): m["country"] = co
        m["gender_manual"] = g
    ip = m.get("ip") or STDIP.get(c)
    if ip:
        m["ip"] = ip
        for k in ("media", "country"):
            if m.get(k, "unknown") in ("unknown", None):
                m[k] = IPMETA.get(ip, {}).get(k, "unknown")
    return m


def era_of(y):
    for lab, a, b in ERAS:
        if a <= y <= b:
            return lab
    return None


def feats(t):
    """Flat 0/1 features for one character's traits."""
    f = {}
    if t.get("gender") in ("male", "female"):
        f["gender:" + t["gender"]] = 1
    if t.get("hair") and t["hair"] != "unknown":
        f["hair:" + t["hair"]] = 1
    hl = t.get("hairlen")
    if hl and hl != "unknown":
        f["hairlen:" + ("long" if hl == "very_long" else hl)] = 1
    for k, v in t.items():
        if k not in ("gender", "hair", "eye", "hairlen") and v:
            f["bin:" + k] = 1
    return f


# ---------- A. new vs lasting design, by era ----------
def part_a(site):
    X = jl(f"explore-{site}.json")
    M = X["months"]
    rows = []
    for r in X["chars"]:
        cid, enter, settle = r[0], r[6], r[7]
        if enter is None or enter < 6 or cid not in TRAITS:  # skip left-censored entrants
            continue
        e = era_of(int(M[enter][:4]))
        if e:
            rows.append((e, settle is not None, feats(TRAITS[cid])))
    keys = sorted({k for _, _, f in rows for k in f})
    out = {"eras": [e[0] for e in ERAS], "n": {}, "base": {}, "rows": []}
    for lab, _, _ in ERAS:
        R = [x for x in rows if x[0] == lab]
        out["n"][lab] = [len(R), sum(1 for x in R if x[1])]
        out["base"][lab] = round(sum(1 for x in R if x[1]) / len(R) * 100, 1) if R else None
    for k in keys:
        rec = {"k": k, "entr": {}, "sett": {}, "rate": {}, "n": {}}
        for lab, _, _ in ERAS:
            R = [x for x in rows if x[0] == lab]
            S = [x for x in R if x[1]]
            has = [x for x in R if x[2].get(k)]
            rec["entr"][lab] = round(len(has) / len(R) * 100, 1) if R else None
            rec["sett"][lab] = round(sum(1 for x in S if x[2].get(k)) / len(S) * 100, 1) if S else None
            rec["rate"][lab] = round(sum(1 for x in has if x[1]) / len(has) * 100, 1) if len(has) >= 15 else None
            rec["n"][lab] = len(has)
            if len(has) >= 15 and len(R) > len(has):
                a1 = sum(1 for x in has if x[1]); a0 = sum(1 for x in R if x[1]) - a1
                rec.setdefault("p", {})[lab] = float(fisher_exact([[a1, len(has) - a1], [a0, len(R) - len(has) - a0]])[1])
        tab = [[sum(1 for x in rows if x[0] == lab and x[2].get(k)), sum(1 for x in rows if x[0] == lab and not x[2].get(k))] for lab, _, _ in ERAS]
        rec["pe"] = float(chi2_contingency(tab)[1]) if all(sum(c) for c in zip(*tab)) else None
        out["rows"].append(rec)
    # Benjamini-Hochberg across all settle-rate cells, and separately across entry-share tests
    cells = [(r, lab) for r in out["rows"] for lab in r.get("p", {})]
    for (r, lab), q in zip(cells, bh([r["p"][lab] for r, lab in cells])):
        r.setdefault("q", {})[lab] = q
    for r, q in zip(out["rows"], bh([r["pe"] for r in out["rows"]])):
        r["qe"] = q
    out["tests"] = {"settle_cells": len(cells), "entry_traits": sum(r["pe"] is not None for r in out["rows"])}
    return out


# ---------- B. which site first ----------
def ip_series(site):
    d, months = load(site)
    d["ip"] = [ip if ip != "unknown" else (cmeta(c).get("ip") or "unknown") for ip, c in zip(d.ip, d.character)]
    d = d[d.ip != "unknown"]
    sh = d.groupby(["ip", "month"])["share"].sum().unstack(fill_value=0).reindex(columns=months, fill_value=0)
    return sh, months


def part_b():
    S = {s: ip_series(s) for s in ALL}
    months = S["danbooru"][1]
    idx = {m: i for i, m in enumerate(months)}
    info = defaultdict(dict)
    for s, (sh, ms) in S.items():
        for ip, row in sh.iterrows():
            v = row.reindex(months, fill_value=0).values * 100
            ma = pd.Series(v).rolling(3, min_periods=1, center=True).mean().values
            if ma.max() < 2:  # at least 2% of the site's top-18 posts (3-month mean) at some point
                continue
            first = int(np.argmax(v > 0))
            info[ip][s] = {"enter": first, "peak": int(np.argmax(ma)), "peak_v": round(float(ma.max()), 2)}
    # only IPs that first appear after the first 6 months everywhere they appear (not left-censored)
    pairs = [("pixiv_ranking", "danbooru"), ("nico", "danbooru"), ("reddit", "danbooru"), ("fourchan_a", "danbooru"), ("pixiv_ranking", "nico")]
    ips = []
    for ip, d in info.items():
        if len(d) < 2 or min(x["enter"] for x in d.values()) < 6:
            continue
        meta = IPMETA.get(ip) or next((m for m in CHARMETA.values() if m["ip"] == ip), {})
        ips.append({"ip": ip, "name": IPNAME.get(ip, ip.replace("_", " ")), "media": meta.get("media", "unknown"),
                    "country": meta.get("country", "unknown"), "sites": d,
                    "first": min(d, key=lambda k: (d[k]["enter"], ALL.index(k)))})
    summ = []
    for a, b in pairs:
        L = [(p["sites"][a]["enter"] - p["sites"][b]["enter"], p["sites"][a]["peak"] - p["sites"][b]["peak"], p) for p in ips if a in p["sites"] and b in p["sites"]]
        if not L:
            continue
        ent = [x[0] for x in L]
        pk = [x[1] for x in L]
        grp = {}
        for g in ("media", "country"):
            gg = defaultdict(list)
            for x in L:
                gg[x[2][g]].append(x[1])
            grp[g] = {k: {"n": len(v), "peak_med": float(np.median(v)), "lead": round(sum(1 for y in v if y < 0) / len(v) * 100)} for k, v in gg.items() if len(v) >= 5}
        summ.append({"a": a, "b": b, "n": len(L), "enter_med": float(np.median(ent)), "peak_med": float(np.median(pk)),
                     "a_first": round(sum(1 for y in ent if y < 0) / len(ent) * 100), "same": round(sum(1 for y in ent if y == 0) / len(ent) * 100),
                     "a_peak_first": round(sum(1 for y in pk if y < 0) / len(pk) * 100), "grp": grp})
    firsts = defaultdict(int)
    for p in ips:
        e = [x["enter"] for x in p["sites"].values()]
        p["tie"] = e.count(min(e)) > 1
        firsts["tie" if p["tie"] else p["first"]] += 1
    return {"months": months, "pairs": summ, "first_count": dict(firsts), "ips": sorted(ips, key=lambda p: -max(x["peak_v"] for x in p["sites"].values()))}


# ---------- C. drawn vs talked ----------
def part_c():
    groups = {"draw": ["danbooru", "pixiv_ranking"], "talk": ["reddit", "fourchan_a"]}
    years = list(range(2015, 2027))
    mean_share = {}
    for s in groups["draw"] + groups["talk"]:
        d, months = load(s)
        d["year"] = d.month.str[:4].astype(int)
        d = d[d.year >= 2015]
        ny = d.groupby("year").month.nunique()
        y = d.groupby(["character", "year"])["share"].sum().unstack(fill_value=0)
        y = y.div(ny, axis=1)  # mean monthly share per year
        mean_share[s] = y
    def gmean(names, chars, yrs):
        v = np.zeros(len(chars))
        for s in names:
            y = mean_share[s].reindex(index=chars, columns=yrs, fill_value=0)
            v += y.mean(axis=1).values
        return v / len(names) * 100
    out = {}
    for lab, yrs in (("2015~2026", years), ("2015~2020", years[:6]), ("2021~2026", years[6:])):
        chars = sorted(set().union(*[set(mean_share[s].index) for s in mean_share]))
        dv, tv = gmean(groups["draw"], chars, yrs), gmean(groups["talk"], chars, yrs)
        rows = []
        for c, a, b in zip(chars, dv, tv):
            if (a < 0.05 and b < 0.05) or c in NOISE_C:
                continue
            m = cmeta(c)
            t = TRAITS.get(c, {})
            rows.append({"c": c, "name": m.get("name", c.replace("_", " ")), "ip": IPNAME.get(m.get("ip"), (m.get("ip") or "").replace("_", " ")),
                         "media": m.get("media", "unknown"), "country": m.get("country", "unknown"), "gender": t.get("gender") if t.get("gender") not in (None, "unknown") else m.get("gender_manual", "unknown"),
                         "draw": round(float(a), 3), "talk": round(float(b), 3),
                         "lr": round(math.log2((b + 0.02) / (a + 0.02)), 2)})
        agg = {}
        for g in ("media", "country", "gender"):
            dd, tt = defaultdict(float), defaultdict(float)
            for r in rows:
                dd[r[g]] += r["draw"]
                tt[r[g]] += r["talk"]
            D, T = sum(dd.values()) or 1, sum(tt.values()) or 1
            agg[g] = sorted([{"k": k, "draw": round(dd[k] / D * 100, 1), "talk": round(tt[k] / T * 100, 1)} for k in set(dd) | set(tt)], key=lambda x: -(x["draw"] + x["talk"]))
        both = [r for r in rows if r["draw"] >= 0.05 and r["talk"] >= 0.05]
        rho = float(pd.Series([r["draw"] for r in both]).corr(pd.Series([r["talk"] for r in both]), method="spearman")) if len(both) > 5 else None
        out[lab] = {"rows": sorted(rows, key=lambda r: -(r["draw"] + r["talk"])), "agg": agg, "n_both": len(both), "rho": round(rho, 3) if rho is not None else None}
    return out


def main():
    res = {"A": {s: part_a(s) for s in ("danbooru", "pixiv_ranking")}, "B": part_b(), "C": part_c()}
    with open(os.path.join(RD, "deep.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    print("deep.json", os.path.getsize(os.path.join(RD, "deep.json")) // 1024, "KB")


if __name__ == "__main__":
    main()
