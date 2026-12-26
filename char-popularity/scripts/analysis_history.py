"""Trajectory atlas: classify every IP and top character by how it rose, held or fell.

Reads report/data/explore-<site>.json (built by analysis_lifecycle.py) and writes
report/data/history-<site>.json.

IP strength  = monthly share of the band's items (%), smoothed by a 6-month mean.
Char strength = log10(depth / rank) while ranked within depth, else 0, smoothed the same way.
Peak = max of the smoothed series. Decline onset = first month after the peak where the
smoothed series falls under half the peak. Half-life = onset - peak (months).
Current ratio = mean of the last 6 valid months / peak.
"""
import json, os, statistics as st
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("RD_DIR") or os.path.join(HERE, "..", "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
GAP = {"nico": {"2024-06", "2024-07"}}
ERAS = [("2014~2016", 2014, 2016), ("2017~2019", 2017, 2019), ("2020~2022", 2020, 2022), ("2023~2026", 2023, 2026)]


def smooth(x, valid, w=6):
    out = np.full(len(x), np.nan)
    for i in range(len(x)):
        idx = [j for j in range(max(0, i - w + 1), i + 1) if valid[j]]
        if idx:
            out[i] = float(np.mean(x[idx]))
    return out


def trajectory(x, valid, months, min_peak):
    s = smooth(x, valid)
    if np.all(np.isnan(s)) or np.nanmax(s) < min_peak:
        return None
    T = len(x)
    pk = int(np.nanargmax(s)); peak = float(s[pk])
    present = [i for i in range(T) if x[i] > 0 and valid[i]]
    enter, last = present[0], present[-1]
    onset = next((i for i in range(pk + 1, T) if valid[i] and s[i] < peak / 2), None)
    tail = [x[i] for i in range(T) if valid[i]][-6:]
    cur = float(np.mean(tail)) / peak if peak else 0.0
    # comeback: fell under 30% of peak after the peak, then smoothed back to >= 60%
    comeback = None
    if onset is not None:
        tr = next((i for i in range(onset, T) if valid[i] and s[i] < 0.3 * peak), None)
        if tr is not None:
            back = next((i for i in range(tr + 1, T) if valid[i] and s[i] >= 0.6 * peak), None)
            if back is not None:
                comeback = back
    span = last - enter + 1
    cover = len(present) / max(1, sum(1 for i in range(enter, T) if valid[i]))
    # rise: months from entry to first time the smoothed series reaches half the peak
    rise = next((i for i in range(enter, T) if valid[i] and s[i] >= peak / 2), pk) - enter
    if span >= 96 and cover >= 0.95 and cur >= 0.4:
        kind = "held"
    elif comeback is not None and cur >= 0.4:
        kind = "comeback"
    elif pk >= T - 12 and cur >= 0.6:
        kind = "rising"
    elif len(present) <= 18 and cur < 0.2:
        kind = "flash"
    elif cur < 0.3:
        kind = "fell"
    else:
        kind = "eased"
    return dict(enter=enter, peak=pk, peak_v=round(peak, 3), onset=onset, half=(onset - pk) if onset is not None else None,
                rise=rise, last=last, cur=round(cur, 3), months=len(present), cover=round(cover, 3), kind=kind,
                comeback=comeback, s=[None if np.isnan(v) else round(float(v), 3) for v in s])


def era_of(year):
    return next(n for n, a, b in ERAS if a <= year <= b)


def run(site):
    X = json.load(open(os.path.join(DATA, f"explore-{site}.json")))
    M = X["months"]; T = len(M); depth = min(X["depth"], int(os.environ.get("DEPTH_CAP", 10**6)))
    valid = [m not in GAP.get(site, set()) for m in M]
    ic = {c: i for i, c in enumerate(X["ip_cols"])}
    ips = {}
    for r in X["ips"]:
        sh = np.array(r[ic["share"]], float)
        tj = trajectory(sh, valid, M, 1.0)
        if tj:
            tj.update(id=r[0], name=r[1], media=r[2] or "unknown", country=r[3] or "unknown", share=list(r[ic["share"]]))
            ips[r[0]] = tj
    allshare = {r[0]: np.array(r[ic["share"]], float) for r in X["ips"]}
    names = {r[0]: r[1] for r in X["ips"]}
    # who gained while an IP fell: window from peak to onset+12 (capped), compare first vs last 6 valid months
    for k, tj in ips.items():
        if tj["onset"] is None:
            tj["gainers"] = []; continue
        a, b = tj["peak"], min(T - 1, tj["onset"] + 12)
        wa = [i for i in range(a, min(a + 6, b + 1)) if valid[i]]
        wb = [i for i in range(max(a, b - 5), b + 1) if valid[i]]
        own = float(np.mean(allshare[k][wb]) - np.mean(allshare[k][wa]))
        g = []
        for o, v in allshare.items():
            if o == k:
                continue
            d = float(np.mean(v[wb]) - np.mean(v[wa]))
            if d > 0.3:
                g.append((o, round(d, 2)))
        g.sort(key=lambda x: -x[1])
        tj["loss"] = round(own, 2)
        tj["window"] = [a, b]
        tj["gainers"] = [[o, names.get(o, o), d] for o, d in g[:5]]
    # characters: best rank <= 20 at least once
    cc = ["id", "name", "ip", "ip_name", "media", "country"]
    chars = []
    for r in X["chars"]:
        rk = np.array(X["rank"].get(r[0], [0] * T), float)
        if not np.any((rk > 0) & (rk <= 20)):
            continue
        score = np.where((rk > 0) & (rk <= depth), np.log10((depth + 1) / np.maximum(rk, 1)), 0.0)
        tj = trajectory(score, valid, M, 0.05)
        if not tj:
            continue
        tj.update(dict(zip(cc, r[:6])))
        tj["best"] = int(rk[(rk > 0)].min())
        tj["rank"] = [int(v) if v > 0 and v <= depth else None for v in rk]
        ip = ips.get(r[2])
        if ip:
            if tj["cur"] >= 0.5 and ip["cur"] < 0.3:
                rel = "outlived"
            elif tj["cur"] < 0.3 and ip["cur"] >= 0.5:
                rel = "replaced"
            elif tj["cur"] < 0.3 and ip["cur"] < 0.3:
                rel = "with_ip"
            else:
                rel = "along"
        else:
            rel = "no_ip"
        tj["rel"] = rel
        tj["ip_cur"] = ip["cur"] if ip else None
        chars.append(tj)
    # group statistics
    def grp(rows, key):
        out = {}
        for r in rows:
            out.setdefault(key(r), []).append(r)
        res = []
        for g, rs in out.items():
            hl = [r["half"] for r in rs if r["half"] is not None]
            rise = [r["rise"] for r in rs]
            kinds = {}
            for r in rs:
                kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
            res.append(dict(g=g, n=len(rs), half_med=st.median(hl) if hl else None, n_half=len(hl), rise_med=st.median(rise),
                            peak_med=round(st.median([r["peak_v"] for r in rs]), 3), kinds=kinds,
                            outlived=sum(r.get("rel") == "outlived" for r in rs), replaced=sum(r.get("rel") == "replaced" for r in rs),
                            with_ip=sum(r.get("rel") == "with_ip" for r in rs)))
        return sorted(res, key=lambda x: -x["n"])
    ipl = list(ips.values())
    stats = dict(
        ip_media=grp(ipl, lambda r: r["media"]), ip_country=grp(ipl, lambda r: r["country"]),
        ip_era=grp(ipl, lambda r: era_of(int(M[r["peak"]][:4]))),
        ch_media=grp(chars, lambda r: r["media"] or "unknown"), ch_era=grp(chars, lambda r: era_of(int(M[r["peak"]][:4]))),
        ch_rel=grp(chars, lambda r: r["rel"]))
    # yearly leaders
    years = sorted({m[:4] for m in M})
    leaders = []
    for y in years:
        idx = [i for i, m in enumerate(M) if m.startswith(y) and valid[i]]
        if not idx:
            continue
        ipm = sorted(((float(np.mean(v[idx])), k) for k, v in allshare.items()), reverse=True)[:3]
        chm = []
        for r in X["chars"]:
            rk = np.array(X["rank"].get(r[0], [0] * T), float)[idx]
            ok = rk[(rk > 0) & (rk <= depth)]
            if len(ok) >= len(idx) / 2:
                chm.append((float(np.median(ok)), r[1], r[0]))
        chm.sort()
        leaders.append(dict(y=y, ips=[[k, names.get(k, k), round(v, 2)] for v, k in ipm], chars=[[t, n, rk] for rk, n, t in chm[:5]]))
    out = dict(site=site, months=M, depth=depth, ips=sorted(ipl, key=lambda r: -r["peak_v"]), chars=sorted(chars, key=lambda r: r["best"]),
               stats=stats, leaders=leaders)
    json.dump(out, open(os.path.join(DATA, f"history-{site}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    kinds = {}
    for r in ipl:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    ck = {}
    for r in chars:
        ck[r["rel"]] = ck.get(r["rel"], 0) + 1
    print(site, "ips", len(ipl), kinds, "chars", len(chars), ck)


if __name__ == "__main__":
    for s in SITES:
        run(s)
