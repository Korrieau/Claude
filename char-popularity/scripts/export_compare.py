"""Export compact monthly series for the free-compare tab (report/data/compare-{site}.json).

Units: characters, IPs (sum of their characters), groups (media, game genre, country).
Values: items (posts/works) per month plus the month total, so share = items / total; rank for characters.
Each series is stored sparse as [start_index, values...] over the site's month list.
"""
import csv, json, os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
GENRE = {r["ip"]: r["genre"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "ip-game-genre.csv")))}
KO_EXTRA = json.load(open(os.path.join(ROOT, "data", "ip-name-ko-extra.json")))


def sparse(vals):
    idx = [i for i, v in enumerate(vals) if v]
    if not idx:
        return [0]
    a, b = idx[0], idx[-1]
    return [a] + [int(v) for v in vals[a:b + 1]]


def main():
    for site in SITES:
        d = pd.read_csv(os.path.join(ROOT, "data", "standard", f"{site}.csv"), low_memory=False)
        months = sorted(d.month.unique())
        mi = {m: i for i, m in enumerate(months)}
        T = len(months)
        tot = d.groupby("month")["items"].sum()
        # share recomputed as item share of the collected top list, so all units add up consistently
        d["sh"] = d["items"] / d.month.map(tot)
        d["mi"] = d.month.map(mi)
        d["ip"] = d["ip"].fillna("")
        names = d.groupby("character").agg(ko=("name_ko", "first"), en=("name_en", "first"), ip=("ip", "first"))
        ipinfo = d.groupby("ip").agg(ko=("ip_name_ko", "first"), media=("media", "first"), co=("ip_country", "first"))
        ips = [ip for ip in ipinfo.index if ip]
        ipidx = {ip: i for i, ip in enumerate(ips)}

        def ipname(ip):
            ko = ipinfo.loc[ip, "ko"] if ip in ipinfo.index else ""
            return (ko if isinstance(ko, str) and ko else KO_EXTRA.get(ip) or ip.replace("_", " "))

        chars = []
        for c, g in d.groupby("character"):
            sh, it, rk = [0] * T, [0] * T, [0] * T
            for m, s, n, r in zip(g.mi, g.sh, g["items"], g["rank"]):
                sh[m] = round(s * 1e6); it[m] = int(n); rk[m] = int(r)
            nm = names.loc[c]
            label = nm.ko if isinstance(nm.ko, str) and nm.ko else (nm.en if isinstance(nm.en, str) and nm.en else c.replace("_", " "))
            if len(g) < 3 and g["rank"].min() > 300:
                continue  # one- or two-month tail entries: noise for comparison, keeps the file small
            chars.append([c, label, nm.ip, sum(sh), sparse(it), sparse(rk)])
        chars.sort(key=lambda r: -r[3])
        ipl = []
        for ip, g in d[d.ip != ""].groupby("ip"):
            s = g.groupby("mi").sh.sum(); n = g.groupby("mi")["items"].sum(); k = g.groupby("mi").character.nunique()
            sh = [round(s.get(i, 0) * 1e6) for i in range(T)]
            it = [int(n.get(i, 0)) for i in range(T)]
            nc = [int(k.get(i, 0)) for i in range(T)]
            if len(g) < 3:
                continue
            ipl.append([ip, ipname(ip), ipinfo.loc[ip, "media"] or "", ipinfo.loc[ip, "co"] or "", GENRE.get(ip, ""), sum(sh), sparse(it), sparse(nc)])
        ipl.sort(key=lambda r: -r[5])
        # groups
        groups = []
        def grp(kind, key, label, mask):
            g = d[mask]
            if g.empty:
                return
            s = g.groupby("mi").sh.sum(); n = g.groupby("mi")["items"].sum(); k = g.groupby("mi").character.nunique()
            groups.append([f"{kind}:{key}", label, kind, sparse([int(n.get(i, 0)) for i in range(T)]), sparse([int(k.get(i, 0)) for i in range(T)])])
        MED = {"game": "게임", "anime": "애니메이션", "manga": "만화", "vtuber": "버튜버", "vocaloid": "보컬로이드", "novel": "소설", "original": "오리지널"}
        for k, l in MED.items():
            grp("media", k, "매체: " + l, d.media == k)
        GEN = {"gacha": "수집형 가챠", "gacha_idol": "리듬·아이돌 가챠", "console": "콘솔·PC", "indie": "인디·동인", "online": "온라인", "fighting": "격투", "vn_adult": "비주얼 노벨·성인"}
        gmap = d.ip.map(GENRE).fillna("")
        for k, l in GEN.items():
            grp("genre", k, "게임 장르: " + l, (d.media == "game") & (gmap == k))
        CO = {"JP": "일본", "CN": "중국", "KR": "한국", "US": "미국"}
        for k, l in CO.items():
            grp("country", k, "원작 국가: " + l, d.ip_country == k)
        out = {"site": site, "months": months, "total": [int(tot[m]) for m in months], "chars": chars, "ips": ipl, "groups": groups}
        p = os.path.join(OUT, f"compare-{site}.json")
        json.dump(out, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
        print(site, len(chars), len(ipl), len(groups), os.path.getsize(p) // 1024, "KB", set(GENRE.values()))


if __name__ == "__main__":
    main()
