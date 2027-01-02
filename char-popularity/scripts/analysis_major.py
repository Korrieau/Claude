"""Major IP deep dive: inside-IP composition by character cohort.

For each major IP (Danbooru top 1000 = depth 999; Pixiv ranking depth 186 as a check):
  share      IP share of the site's ranked posts per month
  nchar      characters of the IP in the ranked list per month
  cohorts    character cohort = calendar year of its first month in the ranked list (first year of the IP
             is the "launch" cohort); per year, share of the IP's posts held by each cohort
  newpower   per cohort: median over its characters of the mean site share in the first 6 months after
             entry (characters with >= 6 observable months); Spearman trend over cohorts
  conc       per year: top-3 share inside the IP and effective number of characters (1 / sum share^2)
  type       recent-cohort share (cohorts entered in the last 2 full years) in the last 12 months:
             >= 40% "new characters bring new posts", <= 20% "older favourites carry the IP", else "mixed";
             together with the IP share change between the IP's peak year and the last 12 months
  events     calendar events (data/csv/ip-events.csv): IP share in the event month and the month after
             divided by the mean of the 3 months before (lift); median lift by event type
Output: report/data/major.json
"""
KO_FIX = {"zenless_zone_zero": "젠레스 존 제로", "wuthering_waves": "명조", "goddess_of_victory:_nikke": "승리의 여신: 니케"}
import csv
import json
import os
from collections import defaultdict

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAJOR = ["genshin_impact", "honkai:_star_rail", "zenless_zone_zero", "wuthering_waves", "blue_archive", "fate_(series)",
         "arknights", "umamusume", "goddess_of_victory:_nikke", "azur_lane", "kantai_collection", "girls'_frontline",
         "project_moon", "idolmaster", "project_sekai", "bang_dream!", "love_live!", "honkai_impact_3rd",
         "granblue_fantasy", "touhou", "hololive", "nijisanji", "pokemon", "vocaloid"]


def load(site):
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False)
    d = d[d.unit == "character"]
    dep = int(d.depth.iloc[0])
    d = d[d["rank"] <= dep].copy()
    return d, dep


def events():
    ev = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "ip-events.csv"), encoding="utf-8")):
        ev[r["ip"]].append((r["month"], r["type"], r["label"]))
    return ev


def run(site, EV):
    d, dep = load(site)
    months = sorted(d.month.unique()); mi = {m: i for i, m in enumerate(months)}; T = len(months)
    tot = d.groupby("month")["items"].sum()
    first = d.groupby("character").month.min()
    out = {}
    for ip in MAJOR:
        x = d[d.ip == ip].copy()
        if x.empty or x["items"].sum() < 2000:
            continue
        name = KO_FIX.get(ip) or (x.ip_name_ko.dropna().iloc[-1] if x.ip_name_ko.notna().any() else ip)
        media = x.media.dropna().iloc[-1] if x.media.notna().any() else ""
        ipm = x.groupby("month")["items"].sum().reindex(months, fill_value=0)
        share = (ipm / tot.reindex(months)).fillna(0) * 100
        nchar = x.groupby("month").character.nunique().reindex(months, fill_value=0)
        x["fy"] = x.character.map(first).str[:4]
        x["y"] = x.month.str[:4]
        y0 = x.fy.min()
        coh = x.groupby(["y", "fy"])["items"].sum().unstack(fill_value=0)
        coh = coh.div(coh.sum(axis=1), axis=0) * 100
        years = sorted(coh.index)
        cohorts = sorted(coh.columns)
        # new-character power
        x["sh"] = x["items"] / x.month.map(tot) * 100
        np_rows = []
        for fy in cohorts:
            vals = []
            for c, g in x[x.fy == fy].groupby("character"):
                f = mi[first[c]]
                if f + 6 > T:
                    continue
                s = g.set_index("month").sh.reindex(months[f:f + 6], fill_value=0)
                vals.append(float(s.mean()))
            if vals:
                np_rows.append(dict(cohort=fy, n=len(vals), med=round(float(np.median(vals)), 3),
                                    top=round(float(max(vals)), 3)))
        trend = None
        if len(np_rows) >= 4:
            r, p = spearmanr([int(r["cohort"]) for r in np_rows], [r["med"] for r in np_rows])
            trend = dict(rho=round(float(r), 2), p=round(float(p), 4))
        # concentration inside the IP
        conc = []
        for y, g in x.groupby("y"):
            s = g.groupby("character")["items"].sum(); s = s / s.sum()
            conc.append(dict(y=y, top3=round(float(s.nlargest(3).sum() * 100), 1), neff=round(float(1 / (s ** 2).sum()), 1),
                             n=int(len(s))))
        # three groups: early = entered within 12 months of the IP's start (first month with share >= 0.3%;
        # for IPs already large in 2014-12 the start is the first observed month, so "early" means "already
        # present when observation began"), recent = entered in the last 24 months, middle = the rest
        st = int(np.argmax(share.values >= 0.3)) if (share.values >= 0.3).any() else 0
        fi = x.character.map(first).map(mi)
        x["grp"] = np.where(fi <= st + 12, "early", np.where(fi >= T - 24, "recent", "middle"))
        g3 = x.groupby(["y", "grp"])["items"].sum().unstack(fill_value=0)
        g3 = g3.div(g3.sum(axis=1), axis=0) * 100
        grp = {k: [round(float(g3.loc[y].get(k, 0)), 1) for y in years] for k in ("early", "middle", "recent")}
        pre = st == 0 and share.iloc[0] >= 0.3
        # type, on the last 12 months
        last12 = months[-12:]
        lx = x[x.month.isin(last12)]
        rec = float(lx[lx.grp == "recent"]["items"].sum() / max(lx["items"].sum(), 1) * 100)
        launch = float(lx[lx.grp == "early"]["items"].sum() / max(lx["items"].sum(), 1) * 100)
        ysh = share.groupby([m[:4] for m in months]).mean()
        peak_y = ysh.idxmax(); now = float(share[-12:].mean())
        kind = "new" if rec >= 40 else "old" if rec <= 20 else "mixed"
        # events
        evs = []
        for m, t, lab in EV.get(name, []):
            if m not in mi:
                continue
            i = mi[m]
            if i < 3 or i + 1 >= T:
                continue
            base = float(share.iloc[i - 3:i].mean())
            if base <= 0:
                continue
            lift = float(max(share.iloc[i], share.iloc[i + 1]) / base)
            evs.append(dict(m=m, type=t, label=lab, lift=round(lift, 2)))
        out[ip] = dict(name=name, media=media, share=[round(float(v), 3) for v in share],
                       nchar=[int(v) for v in nchar], cohorts=cohorts, years=years,
                       coh=[[round(float(coh.loc[y].get(c, 0)), 1) for c in cohorts] for y in years],
                       newpower=np_rows, trend=trend, conc=conc,
                       grp=grp, start=months[st], pre_obs=bool(pre), recent=round(rec, 1), launch_share=round(launch, 1), kind=kind,
                       peak_y=peak_y, peak_share=round(float(ysh.max()), 2), now=round(now, 2), events=evs,
                       first=months[int(np.argmax(share.values > 0))])
        print(site, name, kind, "recent", round(rec), "launch", round(launch), "peak", peak_y, round(float(ysh.max()), 1),
              "now", round(now, 1), "trend", trend, "np", [(r["cohort"], r["med"]) for r in np_rows][-4:])
    return dict(depth=dep, months=months, ips=out)


def main():
    EV = events()
    res = {s: run(s, EV) for s in ["danbooru", "pixiv_ranking"]}
    p = os.path.join(ROOT, "report", "data", "major.json")
    json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(p, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    main()
