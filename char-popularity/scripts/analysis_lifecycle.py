"""Character lifecycles per site: when each character entered, settled, peaked, declined and left,
and how these differ by original medium (game / anime / manga ...) and IP country.

Band = top K of the site's own monthly ranking, K = min(site depth, 100). Gaps of <= 2 months are bridged.
  entered  first month in band
  settled  first month with >= 9 of the last 12 months in band
  peak     month of highest share of the band's items
  declined first month after settling with < 6 of the last 12 months in band
  left     last month in band (None if still in band at the last observed month)
Output: data/analysis/life-<site>.json
usage: python analysis_lifecycle.py danbooru pixiv_ranking nico
"""
import json
import os
import sys

import numpy as np
import pandas as pd

from analysis_market import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("LIFE_OUT") or os.path.join(ROOT, "data", "analysis")
MEDIA = {"game": "game", "anime": "anime", "manga": "manga", "novel": "novel", "vtuber": "vtuber"}  # rest -> other
COUNTRY = {"JP": "JP", "CN": "CN", "KR": "KR", "US": "US"}


def grp_media(m):
    return MEDIA.get(m, "other")


def grp_country(c):
    return COUNTRY.get(c, "other")


def km_curve(dur, cen, H=36):
    dur, cen = np.asarray(dur), np.asarray(cen)
    s, out = 1.0, [1.0]
    for k in range(1, H + 1):
        at = (dur >= k).sum()
        if at < 10:
            break
        d = ((dur == k) & ~cen).sum()
        s *= 1 - d / at
        out.append(round(float(s), 4))
    return out



IPNAME_FIX = {"fate_(series)": "Fate 시리즈", "zenless_zone_zero": "젠레스 존 제로", "honkai_impact_3rd": "붕괴3rd", "honkai:_star_rail": "붕괴 스타레일",
              "cho_kaguya-hime!": "초 가구야 공주!"}


def raw_cat(v):
    """Uncollapsed media / country value for the explorer and composition charts (no 'other' bucket)."""
    return v if isinstance(v, str) and v else "unknown"


def milestones(ts, T, gap_months):
    """Lifecycle points from a boolean in-band series: bridge gaps <= 2, settle = 9 of last 12, decline = < 6 of last 12 after settle."""
    ts = ts.copy()
    for i in gap_months:  # outage months: carry previous state
        if i > 0:
            ts[i] = ts[i - 1]
    idx = np.flatnonzero(ts)
    if not len(idx):
        return None
    filled = ts.copy()
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= 3:
            filled[a:b] = True
    roll = np.convolve(filled.astype(int), np.ones(12, int))[:T]
    settle = next((t for t in range(11, T) if roll[t] >= 9), None)
    decline = next((t for t in range(settle + 1, T) if roll[t] < 6), None) if settle is not None else None
    first, last = int(idx[0]), int(idx[-1])
    status = ("settled" if settle is not None and decline is None else "declined" if decline is not None else
              "active" if last >= T - 3 else "left")
    return dict(f=first, s=settle, dc=decline, l=last, mo=int(ts.sum()), st=status)


def explore(site, full, months, K, depth, char_rows, gap_months):
    """Per-character monthly rank (full depth) and per-IP lifecycle, for the report's comparison explorer."""
    T = len(months)
    full = full.copy()
    rk = {}
    tags = {r[0] for r in char_rows}
    for c, g in full[full.character.isin(tags)].groupby("character"):
        a = np.zeros(T, int)
        a[g["t"].values] = g["rank"].values
        rk[c] = a.tolist()
    band = full[full["rank"] <= K].copy()
    band["share"] = band["items"] / band.groupby("month")["items"].transform("sum")
    ipm = band.sort_values("month").groupby("ip").agg(ipn=("ip_name_ko", "last"), md=("media", "last"), co=("ip_country", "last"))
    ips = []
    for ip, g in band[band.ip.notna() & (band.ip != "unknown")].groupby("ip"):
        sh = g.groupby("t")["share"].sum().reindex(range(T), fill_value=0.0)
        nc = g.groupby("t")["character"].nunique().reindex(range(T), fill_value=0)
        m = milestones((nc > 0).values, T, gap_months)
        if m is None:
            continue
        sm = sh.rolling(3, center=True, min_periods=1).mean()
        mt = ipm.loc[ip]
        ips.append([ip, IPNAME_FIX.get(ip) or (mt.ipn if isinstance(mt.ipn, str) else ip), raw_cat(mt.md), raw_cat(mt.co), m["f"], m["s"],
                    int(sm.values.argmax()), m["dc"], m["l"], m["mo"], round(float(sm.max()) * 100, 3), m["st"],
                    int(g.character.nunique()), int(nc.max()), [round(float(x) * 100, 3) for x in sh.values], nc.astype(int).tolist(),
                    g.groupby("character")["share"].sum().sort_values(ascending=False).index.tolist()])
    ips.sort(key=lambda r: -r[10])
    res = dict(site=site, K=K, depth=depth, months=months, rank=rk, chars=char_rows,
               ip_cols=["ip", "ip_name", "media", "country", "enter", "settle", "peak", "decline", "last", "months",
                        "peak_share", "status", "chars_ever", "max_chars", "share", "nchars", "members"], ips=ips)
    with open(os.path.join(OUT, f"explore-{site}.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, separators=(",", ":"), default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
    print(site, "explore: chars", len(rk), "ips", len(ips))

def run(site):
    d, months = load(site)
    depth = int(d["depth"].iloc[0])
    K = min(depth, int(os.environ.get("BAND_K", 100)))  # BAND_K: robustness runs only
    full = d[d["rank"] <= depth]
    d = d[d["rank"] <= K]
    T = len(months)
    d["share"] = d["items"] / d.groupby("month")["items"].transform("sum")
    meta = d.sort_values("month").groupby("character").agg(
        name_ko=("name_ko", "last"), name_en=("name_en", "last"), ip=("ip", "last"),
        ip_ko=("ip_name_ko", "last"), media=("media", "last"), country=("ip_country", "last"))
    gap_months = {i for i, m in enumerate(months) if site == "nico" and m in ("2024-06", "2024-07")}
    chars = []
    for c, g in d.groupby("character"):
        ts = np.zeros(T, bool)
        ts[g["t"].values] = True
        for i in gap_months:  # outage months: carry previous state
            if i > 0:
                ts[i] = ts[i - 1]
        # bridge gaps <= 2
        idx = np.flatnonzero(ts)
        filled = ts.copy()
        for a, b in zip(idx[:-1], idx[1:]):
            if 1 < b - a <= 3:
                filled[a:b] = True
        roll = np.convolve(filled.astype(int), np.ones(12, int))[:T]
        if not len(idx):
            continue  # character seen only in gap months
        first = int(idx[0])
        settle = next((t for t in range(11, T) if roll[t] >= 9), None)
        decline = None
        if settle is not None:
            decline = next((t for t in range(settle + 1, T) if roll[t] < 6), None)
        last = int(idx[-1])
        sh = g.set_index("t")["share"]
        peak = int(sh.idxmax())
        status = ("settled" if settle is not None and decline is None else
                  "declined" if decline is not None else
                  "active" if last >= T - 3 else "left")
        # first continuous spell length (for survival)
        L = 0
        t = first
        while t < T and filled[t]:
            L += 1
            t += 1
        m = meta.loc[c]
        chars.append(dict(c=c, n=(m.name_ko if isinstance(m.name_ko, str) else m.name_en if isinstance(m.name_en, str) else c),
                          ip=m.ip, ipn=(m.ip_ko if isinstance(m.ip_ko, str) else m.ip), md=grp_media(m.media),
                          co=grp_country(m.country), f=first, s=settle, p=peak, dc=decline, l=last,
                          mo=int(ts.sum()), br=int(g["rank"].min()), ps=round(float(sh.max()) * 100, 3),
                          st=status, L=L, cen=bool(t >= T), left_censored=bool(first == 0)))
    df = pd.DataFrame(chars)
    ev = df[~df.left_censored]  # entry month known

    def by(col, key):
        out = {}
        for k, g in ev.groupby(col):
            if len(g) < 20:
                continue
            st = g[g.s.notna()]
            out[k] = dict(n=int(len(g)), settle_rate=round(float(g.s.notna().mean()), 4),
                          months_med=float(g.mo.median()),
                          to_settle_med=(float((st.s - st.f).median()) if len(st) else None),
                          settled_dur_med=(float(((st.dc.fillna(T - 1)) - st.s).median()) if len(st) else None),
                          still_settled=int((g.st == "settled").sum()),
                          km=km_curve(g.L, g.cen))
        return out

    years = sorted({months[i][:4] for i in range(T)})
    yr = lambda t: months[int(t)][:4]  # noqa: E731

    def cohort(col):
        out = {}
        for y in years:
            g = ev[ev.f.map(yr) == y]
            if not len(g):
                continue
            out[y] = {"enter": g[col].value_counts().to_dict(),
                      "settle": g[g.s.notna()][col].value_counts().to_dict()}
        return out

    # monthly count of currently settled characters by group
    def settled_stack(col):
        res = {}
        for _, r in df[df.s.notna()].iterrows():
            end = int(r.dc) if pd.notna(r.dc) else T
            for t in range(int(r.s), end):
                res.setdefault(r[col], [0] * T)[t] += 1
        return res

    # yearly events: who settled / declined each year
    events = {}
    for y in years:
        s_ = df[df.s.notna() & (df.s.map(lambda t: yr(t) if pd.notna(t) else "") == y)].sort_values("ps", ascending=False)
        d_ = df[df.dc.notna() & (df.dc.map(lambda t: yr(t) if pd.notna(t) else "") == y)].sort_values("ps", ascending=False)
        events[y] = {"settled": s_.c.tolist(), "declined": d_.c.tolist()}

    keep = df[(df.mo >= 3) | df.s.notna()].copy()
    rows = [[r.c, r.n, r.ip, r.ipn, r.md, r.co, r.f, (None if pd.isna(r.s) else int(r.s)), r.p,
             (None if pd.isna(r.dc) else int(r.dc)), r.l, r.mo, r.br, r.ps, r.st] for r in keep.itertuples()]
    # swimlane: in-band runs for characters that ever settled, ordered by settle month
    sw = []
    for r in df[df.s.notna()].sort_values(["s", "ps"], ascending=[True, False]).itertuples():
        g = d[d.character == r.c]
        ts = sorted(g.t.unique().tolist())
        runs, a = [], ts[0]
        for x, y2 in zip(ts, ts[1:] + [None]):
            if y2 is None or y2 - x > 3:
                runs.append([a, x])
                a = y2
        sw.append([r.c, runs])
    res = dict(site=site, K=K, months=months, cols=["tag", "name", "ip", "ip_name", "media", "country", "enter", "settle", "peak",
                                                    "decline", "last", "months", "best_rank", "peak_share", "status"],
               chars=rows, swim=sw, by_media=by("md", "media"), by_country=by("co", "country"),
               cohort_media=cohort("md"), cohort_country=cohort("co"),
               settled_media=settled_stack("md"), settled_country=settled_stack("co"), events=events,
               totals=dict(chars=int(len(df)), entered_known=int(len(ev)), ever_settled=int(df.s.notna().sum()),
                           settled_now=int((df.st == "settled").sum()), declined=int(df.dc.notna().sum())))
    os.makedirs(OUT, exist_ok=True)
    all_rows = [[r.c, r.n, r.ip, r.ipn, r.md, r.co, r.f, (None if pd.isna(r.s) else int(r.s)), r.p,
                 (None if pd.isna(r.dc) else int(r.dc)), r.l, r.mo, r.br, r.ps, r.st] for r in df.itertuples()]
    explore(site, full, months, K, depth, all_rows, gap_months)
    with open(os.path.join(OUT, f"life-{site}.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, separators=(",", ":"), default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
    t = res["totals"]
    print(site, "K", K, t, "media", {k: (v["n"], v["settle_rate"]) for k, v in res["by_media"].items()})


if __name__ == "__main__":
    for s in sys.argv[1:] or ["danbooru", "pixiv_ranking", "nico"]:
        run(s)
