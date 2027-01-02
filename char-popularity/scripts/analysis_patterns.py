"""Which character / IP metadata go with settling in the top band?  (uses life-<site>.json + standard tables)

For every character whose entry month is known (not in band in the first observed month):
  entry_rank  best rank in the first 3 months after entry          (bucketed)
  ip_size     number of the IP's characters ever in band            (bucketed)
  ip_order    1st, 2nd-3rd, 4th+ character of its IP to enter band
  ip_age      years since the IP's first character entered band
  adult       share of adult-rated items in the character's band months (Danbooru only)
  season      calendar quarter of entry
  era         entry period 2015-17 / 2018-20 / 2021-23 / 2024-26
  media, country
Outputs per factor: n, settle rate, 6/12-month survival, median band months; a joint logistic model
(settled ~ all factors) with odds ratios; and cross-site agreement of settling.
Output: data/analysis/patterns.json
"""
import json
import os

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from analysis_market import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")
SITES = ["danbooru", "pixiv_ranking", "nico"]


def frame(site):
    L = json.load(open(os.path.join(AN, f"life-{site}.json")))
    M, K = L["months"], L["K"]
    life = pd.DataFrame(L["chars"], columns=L["cols"])
    d, _ = load(site)
    d = d[d["rank"] <= K]
    first = d.groupby("character")["t"].min()
    allc = pd.DataFrame({"tag": first.index, "enter": first.values})
    allc = allc.merge(life[["tag", "settle", "months", "status"]], on="tag", how="left")
    meta = d.sort_values("t").groupby("character").agg(ip=("ip", "last"), media=("media", "last"), country=("ip_country", "last"))
    allc = allc.join(meta, on="tag")
    # entry rank: best rank within entry month .. +2
    dd = d.merge(allc[["tag", "enter"]], left_on="character", right_on="tag")
    er = dd[dd.t <= dd.enter + 2].groupby("character")["rank"].min()
    allc["entry_rank"] = allc.tag.map(er)
    # adult share
    if "adult_items" in d.columns and d["adult_items"].notna().any():
        a = d.groupby("character").agg(ad=("adult_items", "sum"), it=("items", "sum"))
        allc["adult"] = allc.tag.map(a.ad / a.it)
    else:
        allc["adult"] = np.nan
    # IP size / order / age
    ipf = allc.groupby("ip")["enter"].min()
    allc["ip_size"] = allc.ip.map(allc.groupby("ip").size())
    allc["ip_order"] = allc.sort_values("enter").groupby("ip").cumcount() + 1
    allc["ip_age"] = (allc.enter - allc.ip.map(ipf)) / 12
    allc["settled"] = allc.settle.notna().astype(int)
    allc["months"] = allc.months.fillna(1)
    allc["year"] = allc.enter.map(lambda t: int(M[t][:4]))
    allc["q"] = allc.enter.map(lambda t: (int(M[t][5:7]) - 1) // 3 + 1)
    allc = allc[allc.enter > 0].copy()  # entry known
    allc.loc[allc.ip.isin(["unknown"]) | allc.ip.isna(), "ip_size"] = 1
    return allc, M


B = {
    "entry_rank": ([0, 10, 30, 60, 1000], ["1~10위", "11~30위", "31~60위", "61위 이하"]),
    "ip_size": ([0, 1, 3, 10, 30, 10000], ["단독", "2~3명", "4~10명", "11~30명", "31명 이상"]),
    "ip_order": ([0, 1, 3, 10, 10000], ["첫 캐릭터", "2~3번째", "4~10번째", "11번째 이후"]),
    "ip_age": ([-1, 0.99, 3, 6, 100], ["작품 첫해", "1~3년", "3~6년", "6년 이후"]),
    "adult": ([-0.01, 0.1, 0.2, 0.35, 1.01], ["10% 미만", "10~20%", "20~35%", "35% 이상"]),
    "year": ([2014, 2017, 2020, 2023, 2026], ["2015~17", "2018~20", "2021~23", "2024~26"]),
    "q": ([0, 1, 2, 3, 4], ["1~3월", "4~6월", "7~9월", "10~12월"]),
}
MED = {"game": "게임", "anime": "애니메이션", "manga": "만화", "vtuber": "버튜버", "novel": "소설"}
CO = {"JP": "일본", "CN": "중국", "KR": "한국", "US": "미국"}


def table(df, col, cuts=None, labels=None, mapper=None):
    if cuts:
        g = pd.cut(df[col], cuts, labels=labels)
    else:
        g = df[col].map(lambda v: mapper.get(v, "기타"))
    out = []
    for k, x in df.groupby(g, observed=True):
        if len(x) < 15:
            continue
        out.append({"k": str(k), "n": int(len(x)), "settle": round(float(x.settled.mean()), 4),
                    "months_med": float(x.months.median()), "long12": round(float((x.months >= 12).mean()), 4)})
    return out


def logit(df, has_adult):
    x = df.copy()
    x["log_rank"] = np.log(x.entry_rank.clip(1, 1000))
    x["log_ipsize"] = np.log(x.ip_size.clip(1))
    x["later_char"] = (x.ip_order > 1).astype(int)
    x["med"] = x.media.map(lambda v: v if v in ("game", "anime", "manga", "vtuber") else "other")
    x["co"] = x.country.map(lambda v: v if v in ("JP", "CN", "KR") else "other")
    x["era"] = pd.cut(x.year, [2014, 2017, 2020, 2023, 2026], labels=["e1", "e2", "e3", "e4"]).astype(str)
    f = "settled ~ log_rank + log_ipsize + later_char + C(med, Treatment('game')) + C(co, Treatment('JP')) + C(era, Treatment('e1'))"
    if has_adult:
        x["adult10"] = x.adult.fillna(x.adult.median()) * 10
        f += " + adult10"
    m = smf.logit(f, data=x).fit(disp=0, maxiter=200)
    from sklearn.metrics import roc_auc_score
    auc = roc_auc_score(x.settled, m.predict(x))
    rows = []
    for name in m.params.index:
        if name == "Intercept":
            continue
        ci = m.conf_int().loc[name]
        vals = [float(np.exp(m.params[name])), float(np.exp(ci[0])), float(np.exp(ci[1])), float(m.pvalues[name])]
        if not all(np.isfinite(vals)) or vals[0] < 1e-3 or vals[0] > 1e3:
            continue  # separated categories (e.g. no events) are not estimable
        rows.append([name] + [round(v, 4 if i == 3 else 3) for i, v in enumerate(vals)])
    return {"n": int(len(x)), "events": int(x.settled.sum()), "auc": round(float(auc), 3), "or": rows}


def main():
    res, frames = {}, {}
    for s in SITES:
        df, M = frame(s)
        frames[s] = df
        has_adult = df.adult.notna().mean() > 0.5
        r = {"n": int(len(df)), "base": round(float(df.settled.mean()), 4), "factors": {}}
        for col, (cuts, labels) in B.items():
            if col == "adult" and not has_adult:
                continue
            r["factors"][col] = table(df, col, cuts, labels)
        r["factors"]["media"] = table(df, "media", mapper=MED)
        r["factors"]["country"] = table(df, "country", mapper=CO)
        # era x media / country settle rates
        df["era"] = pd.cut(df.year, B["year"][0], labels=B["year"][1])
        r["era_media"] = {str(e): table(x, "media", mapper=MED) for e, x in df.groupby("era", observed=True)}
        r["era_country"] = {str(e): table(x, "country", mapper=CO) for e, x in df.groupby("era", observed=True)}
        r["logit"] = logit(df, has_adult)
        res[s] = r
        print(s, r["n"], r["base"], "AUC", r["logit"]["auc"])
    # cross-site: characters settled on one site, settled on another
    cross = {}
    for a in SITES:
        for b in SITES:
            if a == b:
                continue
            A, Bf = frames[a], frames[b]
            sa = set(A[A.settled == 1].tag)
            seen_b = set(Bf.tag)
            both = [t for t in sa if t in seen_b]
            sb = set(Bf[Bf.settled == 1].tag)
            cross[f"{a}>{b}"] = {"settled_a": len(sa), "present_b": len(both), "settled_b": len([t for t in both if t in sb])}
    res["cross"] = cross
    with open(os.path.join(AN, "patterns.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
