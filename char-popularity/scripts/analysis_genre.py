"""Section 4.18: game vs anime origin, and differences between game genres.

Game IPs are split by data/csv/ip-game-genre.csv (hand-compiled: business model and genre).
Groups: anime, manga, novel, vtuber, game:<genre>, game:unclassified.
For Danbooru, Pixiv ranking and Niconico (reference):
  share   yearly within-depth share (%) by group
  chars   per group, every character in explore-<site>.json (top-K lifecycle, entry month known): n, settle rate, median months
          in top K, median settled duration; Fisher test (group vs all other characters) with BH
  ips     per group, IP trajectories in history-<site>.json: n, median peak share, median half-life
          (months from peak to half the peak), share of "flash" IPs
  conc    per group, within-IP top-1 share from concentration.json
  pair    game (all genres) vs anime: settle rate (Fisher), months in top K and IP half-life
          (Mann-Whitney)
Output: report/data/genre.json
"""
import csv
import json
import os
import statistics as st

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RD = os.environ.get("RD_DIR") or os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
GENRE = {r["ip"]: r["genre"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "ip-game-genre.csv"), encoding="utf-8"))}
MAIN = ["anime", "manga", "novel", "vtuber"]


def group(ip, media):
    if media == "game":
        return "game:" + GENRE.get(ip, "unclassified")
    return media if media in MAIN else "other"


def bh(ps):
    idx = [i for i, p in enumerate(ps) if p is not None]
    m = len(idx)
    out = [None] * len(ps)
    order = sorted(idx, key=lambda i: ps[i])
    prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, ps[i] * m / rank)
        out[i] = round(prev, 4)
    return out


def med(v):
    v = [x for x in v if x is not None]
    return round(float(st.median(v)), 2) if v else None


def site_share(site):
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False)
    d = d[d["rank"] <= d["depth"]].copy()
    d["g"] = [group(i, m) for i, m in zip(d.ip.fillna(""), d.media.fillna(""))]
    d["year"] = d.month.str[:4]
    d = d[d.year >= "2015"]  # 2014 has December only
    nm = d.groupby("year").month.nunique()
    t = d.groupby(["year", "g"]).share.sum().unstack(fill_value=0).div(nm, axis=0) * 100
    return {"years": list(t.index), "groups": {g: [round(float(x), 2) for x in t[g]] for g in t.columns}}


def site_chars(site):
    L = json.load(open(os.path.join(RD, f"explore-{site}.json"), encoding="utf-8"))  # all characters (life-*.json keeps only mo >= 3)
    cols = ["tag", "name", "ip", "ip_name", "media", "country", "enter", "settle", "peak", "decline", "last", "months",
            "best_rank", "peak_share", "status"]
    rows = [dict(zip(cols, r)) for r in L["chars"]]
    rows = [r for r in rows if r["enter"] is not None and r["enter"] > 0]  # entered inside the window
    for r in rows:
        r["g"] = group(r["ip"] or "", r["media"] or "")
    groups = sorted({r["g"] for r in rows})
    out, ps = [], []
    for g in groups:
        a = [r for r in rows if r["g"] == g]
        b = [r for r in rows if r["g"] != g]
        if len(a) < 8:
            continue
        sa = sum(1 for r in a if r["settle"] is not None)
        sb = sum(1 for r in b if r["settle"] is not None)
        p = fisher_exact([[sa, len(a) - sa], [sb, len(b) - sb]])[1]
        settled = [r for r in a if r["settle"] is not None]
        dur = [((r["decline"] if r["decline"] is not None else r["last"]) - r["settle"]) for r in settled]
        out.append(dict(g=g, n=len(a), settle=round(sa / len(a), 3), months_med=med([r["months"] for r in a]),
                        settled_dur_med=med(dur), best_rank_med=med([r["best_rank"] for r in a]), p=round(p, 5)))
        ps.append(p)
    for o, q in zip(out, bh(ps)):
        o["q"] = q
    return out, rows, L["K"]


def site_ips(site):
    H = json.load(open(os.path.join(RD, f"history-{site}.json"), encoding="utf-8"))
    res = {}
    for r in H["ips"]:
        g = group(r["id"], r.get("media") or "")
        res.setdefault(g, []).append(r)
    out = []
    for g, rs in sorted(res.items()):
        out.append(dict(g=g, n=len(rs), peak_med=med([r["peak_v"] for r in rs]), half_med=med([r["half"] for r in rs]),
                        flash=round(sum(1 for r in rs if r["kind"] == "flash") / len(rs), 3),
                        ips=[[r["name"], r["kind"], r["peak_v"], r["half"]] for r in sorted(rs, key=lambda x: -x["peak_v"])]))
    return out, H


def site_conc(site):
    C = json.load(open(os.path.join(RD, "concentration.json"), encoding="utf-8"))[site]["A"]["rows"]
    res = {}
    for r in C:
        res.setdefault(group(r["ip"], r["media"] or ""), []).append(r)
    return [dict(g=g, n=len(rs), top1_med=med([r["top1"] for r in rs]), neff_med=med([r["neff"] for r in rs]))
            for g, rs in sorted(res.items()) if len(rs) >= 5]


def pair(rows, H):
    ga = [r for r in rows if r["g"].startswith("game:")]
    an = [r for r in rows if r["g"] == "anime"]
    sg = sum(1 for r in ga if r["settle"] is not None)
    sa = sum(1 for r in an if r["settle"] is not None)
    o = dict(n_game=len(ga), n_anime=len(an), settle_game=round(sg / len(ga), 3) if ga else None,
             settle_anime=round(sa / len(an), 3) if an else None)
    if ga and an:
        o["settle_p"] = round(fisher_exact([[sg, len(ga) - sg], [sa, len(an) - sa]])[1], 5)
        o["months_game"], o["months_anime"] = med([r["months"] for r in ga]), med([r["months"] for r in an])
        o["months_p"] = round(mannwhitneyu([r["months"] for r in ga], [r["months"] for r in an]).pvalue, 5)
    hg = [r["half"] for r in H["ips"] if (r.get("media") == "game") and r["half"] is not None]
    ha = [r["half"] for r in H["ips"] if (r.get("media") == "anime") and r["half"] is not None]
    if len(hg) >= 3 and len(ha) >= 3:
        o.update(half_game=med(hg), half_anime=med(ha), n_half_game=len(hg), n_half_anime=len(ha),
                 half_p=round(mannwhitneyu(hg, ha).pvalue, 5))
    return o


def main():
    res = {"labels": {"anime": "애니메이션", "manga": "만화", "novel": "소설", "vtuber": "버튜버", "other": "기타",
                      "game:gacha": "게임: 수집형 가챠", "game:gacha_idol": "게임: 리듬·아이돌 가챠",
                      "game:console": "게임: 콘솔·PC 패키지", "game:indie": "게임: 인디·동인",
                      "game:online": "게임: 온라인 대전·MMO", "game:fighting": "게임: 대전 격투",
                      "game:vn_adult": "게임: 비주얼 노벨·성인", "game:unclassified": "게임: 미분류"},
           "genre_ips": {}, "sites": {}}
    for ip, g in GENRE.items():
        res["genre_ips"].setdefault(g, []).append(ip)
    for site in SITES:
        chars, rows, K = site_chars(site)
        ips, H = site_ips(site)
        res["sites"][site] = dict(K=K, share=site_share(site), chars=chars, ips=ips, conc=site_conc(site), pair=pair(rows, H))
        print(site, "K", K, res["sites"][site]["pair"])
        for c in chars:
            print("  ", c["g"], c["n"], c["settle"], c["months_med"], c["settled_dur_med"], c["q"])
        for i in ips:
            print("   ip", i["g"], i["n"], i["peak_med"], i["half_med"], i["flash"])
    out = os.path.join(RD, "genre.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
