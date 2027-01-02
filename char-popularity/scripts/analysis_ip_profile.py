"""Per-IP profiles for the report (section 3.3).

Joins explore-<site>.json (IP shares, members, character milestones),
history-<site>.json (trajectory kind, peak, decline onset, gainers) and
traits-<site>.json (character traits) into report/data/ipprof.json.
"""
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
BIN_SKIP = {"gender", "hair", "eye", "hairlen"}


def load(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return json.load(f)


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else 0.0


def trait_mix(ids, T):
    rows = [T[c] for c in ids if c in T]
    out = {"n": len(rows)}
    if not rows:
        return out
    for k in ("gender", "hair", "hairlen"):
        c = Counter(r.get(k) or "unknown" for r in rows)
        out[k] = {a: round(b / len(rows) * 100, 1) for a, b in c.most_common()}
    bins = [k for k in rows[0] if k not in BIN_SKIP]
    out["bin"] = {k: round(sum(1 for r in rows if r.get(k)) / len(rows) * 100, 1) for k in bins}
    return out


def main():
    T = {}
    for s in SITES:
        T.update(load(f"traits-{s}.json")["chars"])
    months = None
    prof = {}
    base = {}
    for s in SITES:
        X = load(f"explore-{s}.json")
        H = load(f"history-{s}.json")
        M = X["months"]
        months = months or M
        assert M == months, "month axes differ between sites"
        cols = X["ip_cols"]
        ix = {c: i for i, c in enumerate(cols)}
        hip = {r["id"]: r for r in H["ips"]}
        chars_by_ip = defaultdict(list)
        for r in X["chars"]:
            chars_by_ip[r[2]].append(r)
        base[s] = trait_mix([r[0] for r in X["chars"]], T)
        # yearly mean share per IP, then yearly ranks
        years = sorted({m[:4] for m in M})
        ysh = {}
        for r in X["ips"]:
            sh = r[ix["share"]]
            ysh[r[0]] = {y: mean([v for m, v in zip(M, sh) if m[:4] == y]) for y in years}
        yrank = defaultdict(dict)
        for y in years:
            order = sorted(ysh, key=lambda k: -ysh[k][y])
            for i, k in enumerate(order):
                if ysh[k][y] > 0:
                    yrank[k][y] = i + 1
        for r in X["ips"]:
            ip = r[0]
            p = prof.setdefault(ip, {"id": ip, "name": r[ix["ip_name"]], "media": r[ix["media"]],
                                     "country": r[ix["country"]], "sites": {}, "members": set()})
            sh = r[ix["share"]]
            e = {"share": [round(v, 2) if v is not None else None for v in sh],
                 "nchars": r[ix["nchars"]],
                 "chars_ever": r[ix["chars_ever"]], "max_chars": r[ix["max_chars"]],
                 "enter": r[ix["enter"]], "last": r[ix["last"]], "months": r[ix["months"]],
                 "status": r[ix["status"]],
                 "yrank": yrank.get(ip, {}),
                 "yshare": {y: round(v, 2) for y, v in ysh[ip].items() if v > 0},
                 "chars": [[c[0], c[1], c[6], c[7], c[8], c[9], c[10], c[11], c[12], c[14]]
                           for c in sorted(chars_by_ip.get(ip, []), key=lambda c: (c[12] or 9999))]}
            h = hip.get(ip)
            if h:
                for k in ("kind", "peak", "peak_v", "onset", "half", "cur", "rise", "comeback", "gainers"):
                    e[k] = h[k]
                # who lost share while this IP rose to its peak
                pk = h["peak"]
                pre = (max(0, pk - 18), max(0, pk - 6))
                post = (pk, min(len(M) - 1, pk + 12))
                if pre[1] > pre[0]:
                    d = []
                    for o in X["ips"]:
                        if o[0] == ip:
                            continue
                        osh = o[ix["share"]]
                        a = mean(osh[pre[0]:pre[1] + 1])
                        b = mean(osh[post[0]:post[1] + 1])
                        if b - a < -0.3:
                            d.append([o[0], o[ix["ip_name"]], round(b - a, 2)])
                    e["displaced"] = sorted(d, key=lambda x: x[2])[:6]
            p["sites"][s] = e
            p["members"].update(r[ix["members"]])
    out = []
    for p in prof.values():
        p["traits"] = trait_mix(sorted(p.pop("members")), T)
        p["peak_max"] = max((e.get("peak_v") or max([v or 0 for v in e["share"]])) for e in p["sites"].values())
        out.append(p)
    out.sort(key=lambda p: -p["peak_max"])
    res = {"months": months, "base": base, "ips": out}
    with open(os.path.join(D, "ipprof.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    print("ipprof.json", len(out), "IPs", os.path.getsize(os.path.join(D, "ipprof.json")) // 1024, "KB")


if __name__ == "__main__":
    main()
