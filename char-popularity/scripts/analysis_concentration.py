"""Section 4.18: how popularity is spread inside a work, and how stable the top ranks are.

A. Within-IP concentration. For every IP x year with >= 3 characters in rank (within depth),
   top1 = share of the IP's best character in the IP total, neff = 1 / sum(p_i^2)
   (effective number of characters). Summaries by media and by era; full IP x year table.
B. Rank mobility. stay = share of year-t top-N characters still in the top-N in t+1;
   rho = Spearman correlation of yearly share among the characters in both top-N lists.
Output: report/data/concentration.json
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kruskal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITES = {"danbooru": 100, "pixiv_ranking": 50, "nico": 20}
ERAS = [("2015~2018", "2015", "2018"), ("2019~2022", "2019", "2022"), ("2023~2026", "2023", "2026")]


def load(site):
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False)
    d = d[d["rank"] <= d["depth"]].copy()
    d["year"] = d.month.str[:4]
    d = d[d.year >= "2015"]
    return d


def part_a(d):
    g = d[d.ip.notna() & (d.ip != "") & ~d.ip.isin(["original", "unknown"])]
    y = g.groupby(["ip", "year", "character"]).share.sum().reset_index()
    meta = g.drop_duplicates("ip").set_index("ip")[["ip_name_ko", "media", "ip_country"]]
    rows = []
    for (ip, yr), s in y.groupby(["ip", "year"]):
        if len(s) < 3:
            continue
        p = s.share.values / s.share.sum()
        top = s.sort_values("share", ascending=False).iloc[0]
        rows.append(dict(ip=ip, ko=meta.at[ip, "ip_name_ko"] if isinstance(meta.at[ip, "ip_name_ko"], str) else ip,
                         media=meta.at[ip, "media"], country=meta.at[ip, "ip_country"], year=yr, n=len(s),
                         top1=round(float(p.max()), 3), neff=round(float(1 / (p ** 2).sum()), 2),
                         top_char=top.character, ip_share=round(float(s.share.sum()) / 12 * 100, 3)))
    t = pd.DataFrame(rows)
    by_media = []
    for md, s in t.groupby("media"):
        if len(s) < 10:
            continue
        by_media.append(dict(media=md, n=len(s), ips=s.ip.nunique(), top1_med=round(float(s.top1.median()), 3),
                             neff_med=round(float(s.neff.median()), 2), nchar_med=float(s.n.median())))
    groups = [s.top1.values for _, s in t.groupby("media") if len(s) >= 10]
    kw = kruskal(*groups).pvalue if len(groups) >= 2 else None
    by_era = []
    for lab, a, b in ERAS:
        s = t[(t.year >= a) & (t.year <= b)]
        for md, ss in s.groupby("media"):
            if len(ss) >= 5:
                by_era.append(dict(era=lab, media=md, n=len(ss), top1_med=round(float(ss.top1.median()), 3),
                                   neff_med=round(float(ss.neff.median()), 2)))
    return dict(rows=t.sort_values(["year", "ip_share"], ascending=[True, False]).to_dict("records"),
                by_media=by_media, by_era=by_era, kw_p=kw)


def part_b(d, top_n):
    y = d.groupby(["year", "character"]).share.sum().unstack(fill_value=0.0)
    years = sorted(y.index)
    out = []
    for a, b in zip(years, years[1:]):
        if b > "2026":
            continue
        ta = set(y.loc[a].nlargest(top_n).index)
        tb = set(y.loc[b].nlargest(top_n).index)
        both = sorted(ta & tb)
        r = spearmanr(y.loc[a, both], y.loc[b, both]).correlation if len(both) >= 5 else None
        out.append(dict(pair=f"{a}→{b}", rho=None if r is None else round(float(r), 3),
                        stay=round(len(ta & tb) / top_n, 3)))
    return out


def main():
    res = {}
    for site, top_n in SITES.items():
        d = load(site)
        res[site] = dict(top_n=top_n, A=part_a(d), B=part_b(d, top_n))
        a = res[site]["A"]
        print(site, "ip-years", len(a["rows"]), a["by_media"], "kw p", a["kw_p"])
        print("  mobility", [(x["pair"], x["rho"], x["stay"]) for x in res[site]["B"]])
    out = os.path.join(ROOT, "report", "data", "concentration.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, default=float)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
