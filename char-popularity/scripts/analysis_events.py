"""Do IP surges line up with releases, anime airings and game updates more often than chance?

Input: data/csv/ip-events.csv (hand-compiled release calendar, month precision) and the surge
events in report/data/market-<site>.json. A surge is "matched" when the IP has a calendar event in
the surge month or the month before. The chance level for each surge is the share of the months in
which a surge could have been detected (t = 6 .. T-7) that would also be matched; the observed count
is compared with that Poisson-binomial distribution by simulation.
"""
import csv, json, os
from collections import Counter, defaultdict
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RD = os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
# live-service games: yearly anniversary in the month of the first launch
LIVE = {"페이트 그랜드 오더": "2015-07", "우마무스메": "2021-02", "그랑블루 판타지": "2014-03", "명일방주": "2019-05",
        "벽람항로": "2017-09", "블루 아카이브": "2021-02", "원신": "2020-09", "붕괴 스타레일": "2023-04",
        "프로젝트 세카이": "2020-09", "소녀전선": "2016-05", "goddess_of_victory:_nikke": "2022-11",
        "wuthering_waves": "2024-05", "프린세스 커넥트": "2018-02", "도검난무": "2015-01", "포켓몬스터": None}
TYPES = {"anime_tv": "TV 애니메이션", "anime_film": "극장판", "game_launch": "게임 출시", "game_global": "해외 출시",
         "game_update": "대형 업데이트", "anniv": "주년", "other": "기타 발표·데뷔"}


def load_events(months):
    idx = {m: i for i, m in enumerate(months)}
    ev = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "ip-events.csv"), encoding="utf-8")):
        ev[r["ip"]].append((r["month"], r["type"], r["label"]))
    for ip, start in LIVE.items():
        if not start:
            continue
        y0, m0 = int(start[:4]), start[5:]
        for y in range(y0 + 1, 2027):
            ev[ip].append((f"{y}-{m0}", "anniv", f"{y - y0}주년"))
    return {ip: [(idx[m], t, l) for m, t, l in v if m in idx] for ip, v in ev.items()}


def matches(evs, t, lo, hi, use):
    return [e for e in evs if e[1] in use and t + lo <= e[0] <= t + hi]


def test(surges, E, T, lo, hi, use, rng, n_sim=20000):
    obs, ps, rows = 0, [], []
    for s in surges:
        evs = E.get(s["ip"], [])
        hit = matches(evs, s["t"], lo, hi, use)
        obs += bool(hit)
        elig = range(6, T - 6)
        ps.append(sum(bool(matches(evs, t, lo, hi, use)) for t in elig) / len(elig))
        rows.append(hit)
    ps = np.array(ps)
    sim = (rng.random((n_sim, len(ps))) < ps).sum(1)
    return {"n": len(surges), "obs": int(obs), "exp": round(float(ps.sum()), 1),
            "ratio": round(float(obs / ps.sum()), 2) if ps.sum() else None,
            "p": float(((sim >= obs).sum() + 1) / (n_sim + 1))}, rows


def bh(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); out = [None] * m; prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]; prev = min(prev, ps[i] * m / rank); out[i] = prev
    return out


def main():
    rng = np.random.default_rng(20261221)
    out = {"sites": {}, "types": TYPES}
    allrows = []
    for site in SITES:
        M = json.load(open(os.path.join(RD, f"market-{site}.json"), encoding="utf-8"))
        months = M["months"]; T = len(months); E = load_events(months)
        idx = {m: i for i, m in enumerate(months)}
        sur = [dict(e, t=idx[e["month"]]) for e in M["surges"]["top"]]
        cov = [s for s in sur if s["ip"] in E]
        base = [k for k in TYPES if k != "anniv"]
        res = {"n_all": len(sur), "n_cov": len(cov)}
        res["main"], hits = test(cov, E, T, -1, 0, set(base), rng)
        res["with_anniv"], hits_a = test(cov, E, T, -1, 0, set(TYPES), rng)
        res["wide"], _ = test(cov, E, T, -3, 0, set(base), rng)  # post-hoc window, chosen after seeing the lag profile
        res["lag"] = {}
        for lag in range(-6, 7):  # event at t+lag
            r, _ = test(cov, E, T, lag, lag, set(base), rng, 5000)
            res["lag"][lag] = {"obs": r["obs"], "exp": r["exp"]}
        res["by_type"] = {}
        for k in TYPES:
            r, _ = test(cov, E, T, -1, 0, {k}, rng)
            res["by_type"][k] = r
        out["sites"][site] = res
        for s, h, ha in zip(cov, hits, hits_a):
            allrows.append({"site": site, "ip": s["ip"], "month": s["month"], "x": s["x"],
                            "ev": [f"{months[e[0]]} {e[2]}" for e in (h or ha)], "kind": (h or ha)[0][1] if (h or ha) else None,
                            "anniv_only": bool(ha) and not h})
        allrows += [{"site": site, "ip": s["ip"], "month": s["month"], "x": s["x"], "ev": [], "kind": None, "nocal": True}
                    for s in sur if s["ip"] not in E]
    cells = [(st, k) for st in out["sites"] for k in out["sites"][st]["by_type"]]
    for (st, k), q in zip(cells, bh([out["sites"][st]["by_type"][k]["p"] for st, k in cells])):
        out["sites"][st]["by_type"][k]["q"] = q
    out["rows"] = sorted(allrows, key=lambda r: (r["month"], r["site"]))
    E = load_events(json.load(open(os.path.join(RD, "market-danbooru.json"), encoding="utf-8"))["months"])
    out["n_events"] = sum(len(v) for v in E.values()); out["n_ips"] = len(E)
    json.dump(out, open(os.path.join(RD, "events.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for s, r in out["sites"].items():
        print(s, r["n_all"], r["n_cov"], r["main"], r["with_anniv"], r["wide"])
        print("  lag", {k: (v["obs"], v["exp"]) for k, v in r["lag"].items()})
        print("  type", {k: (v["obs"], v["exp"], round(v["p"], 4), round(v["q"], 4)) for k, v in r["by_type"].items()})


if __name__ == "__main__":
    main()
