"""Classify IP surges by features visible in the data (3.34 follow-up).

For every IP-month surge in events.json, measure:
- driver: share of the IP's gain (surge month vs previous 3-month mean) carried by its top character
- new_driver: that top character first entered the site's ranking within the previous 3 months
- other_site: the same IP also surged on another site within +-2 months
- comiket: surge month is August or December
Compare surges matched to the release calendar with unmatched ones (Fisher exact tests),
and test the Comiket share of unmatched surges against the 2/12 chance rate (binomial).
Writes report/data/surgekinds.json.
"""
import json, os
from collections import defaultdict
import pandas as pd
from scipy.stats import fisher_exact, binomtest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STD = os.path.join(ROOT, "data", "standard")
OUT = os.path.join(ROOT, "report", "data", "surgekinds.json")
SITES = ["danbooru", "pixiv_ranking", "nico"]


def mi(m):
    y, mo = map(int, m.split("-")); return y * 12 + mo - 1


def main():
    E = json.load(open(os.path.join(ROOT, "report", "data", "events.json")))
    rows = E["rows"]
    by_ip_site = defaultdict(set)
    for r in rows:
        by_ip_site[r["ip"]].add((r["site"], mi(r["month"])))
    out = {"rows": [], "sites": {}}
    for site in SITES:
        d = pd.read_csv(os.path.join(STD, site + ".csv"), usecols=["month", "character", "ip", "ip_name_ko", "items", "name_ko", "name_en"], low_memory=False)
        d = d[d.ip.notna() & (d.ip != "")]
        d["disp"] = d.ip_name_ko.fillna("").where(d.ip_name_ko.fillna("") != "", d.ip)
        d["t"] = d.month.map(mi)
        first = d.groupby("character").t.min()
        piv = d.pivot_table(index=["disp", "character"], columns="t", values="items", aggfunc="sum", fill_value=0)
        nm = d.drop_duplicates("character").set_index("character")
        for r in [x for x in rows if x["site"] == site]:
            t = mi(r["month"])
            if r["ip"] not in piv.index.get_level_values(0):
                continue
            g = piv.loc[r["ip"]]
            cols = [c for c in (t - 3, t - 2, t - 1) if c in g.columns]
            if t not in g.columns or not cols:
                continue
            gain = g[t] - g[cols].mean(axis=1)
            pos = gain[gain > 0]
            if pos.sum() <= 0:
                continue
            top = pos.idxmax()
            drv = float(pos.max() / pos.sum())
            others = [s for s, tt in by_ip_site[r["ip"]] if s != site and abs(tt - t) <= 2]
            nmk = nm.loc[top]
            name = nmk.name_ko if isinstance(nmk.name_ko, str) and nmk.name_ko else (nmk.name_en if isinstance(nmk.name_en, str) else top)
            out["rows"].append(dict(site=site, ip=r["ip"], month=r["month"], x=r["x"], matched=bool(r["ev"]) or bool(r["kind"]),
                                    top=name, driver=round(drv, 3), new_driver=bool(t - first[top] <= 3),
                                    other_site=bool(others), comiket=r["month"][5:] in ("08", "12")))
    R = pd.DataFrame(out["rows"])
    feats = [("single", lambda x: x.driver >= 0.5, "한 캐릭터가 증가분의 절반 이상"),
             ("new_driver", lambda x: x.new_driver, "주도 캐릭터가 최근 3개월 안에 처음 진입"),
             ("solo_site", lambda x: ~x.other_site, "다른 사이트에서는 ±2개월 안에 급등 없음"),
             ("comiket", lambda x: x.comiket, "코미케가 열리는 8월·12월")]
    for site in SITES + ["all"]:
        X = R if site == "all" else R[R.site == site]
        m, u = X[X.matched], X[~X.matched]
        res = {"n_matched": int(len(m)), "n_unmatched": int(len(u)), "feats": []}
        for k, f, lab in feats:
            a, b = int(f(u).sum()), int(f(m).sum())
            p = fisher_exact([[a, len(u) - a], [b, len(m) - b]])[1] if len(m) and len(u) else None
            row = dict(k=k, label=lab, un=round(a / max(1, len(u)) * 100, 1), ma=round(b / max(1, len(m)) * 100, 1), un_n=a, ma_n=b, p=None if p is None else round(float(p), 4))
            if k == "comiket" and len(u):
                row["p_chance"] = round(float(binomtest(a, len(u), 2 / 12, alternative="greater").pvalue), 4)
            res["feats"].append(row)
        # simple typology of unmatched surges
        typ = defaultdict(int)
        for _, x in u.iterrows():
            if x.driver >= 0.5 and x.new_driver:
                typ["new_char"] += 1
            elif x.driver >= 0.5:
                typ["old_char"] += 1
            elif x.other_site:
                typ["broad_multi"] += 1
            else:
                typ["broad_solo"] += 1
        res["types"] = dict(typ)
        out["sites"][site] = res
        print(site, res["n_matched"], res["n_unmatched"], [(f["k"], f["un"], f["ma"], f["p"], f.get("p_chance")) for f in res["feats"]], dict(typ))
    out["rows"] = sorted(out["rows"], key=lambda r: -r["x"])
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
