"""Export analysis + standard tables into compact JSON for the report page.

Output: char-popularity/report/data/summary.json  (H1 series, verdicts, top lists)
        char-popularity/report/data/chars-<site>.json (per-character month index lists)

Usage: python3 export_report.py [site ...]   (default: every site with data/analysis/<site>.json)
"""
import json
import os
import sys

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(BASE, "data", "analysis")
ST = os.path.join(BASE, "data", "standard")
OUT = os.path.join(BASE, "report", "data")

SITE_INFO = {
    "danbooru": {"name": "Danbooru", "region": "영어권 그림", "unit": "그림 수",
                 "how": "그달 올라온 그림 전체의 캐릭터 태그를 셈"},
    "pixiv_ranking": {"name": "Pixiv 랭킹", "region": "일본 그림", "unit": "랭킹 등장 수",
                      "how": "일간 종합 랭킹에 오른 작품의 캐릭터 태그를 셈"},
    "nico": {"name": "니코니코", "region": "일본 영상", "unit": "영상 수",
             "how": "그달 조회수 상위 영상의 캐릭터 태그를 셈"},
    "reddit": {"name": "레딧", "region": "영어권 커뮤니티", "unit": "언급 글 수",
               "how": "애니·게임 서브레딧 글 제목에서 캐릭터 이름을 찾음"},
    "fourchan_a": {"name": "4chan /a/", "region": "영어권 익명", "unit": "언급 글 수",
                   "how": "표본으로 후보를 찾고 전체 검색 수로 셈"},
    "fourchan_v": {"name": "4chan /v/·/vg/", "region": "영어권 익명", "unit": "언급 글 수",
                   "how": "표본으로 후보를 찾고 전체 검색 수로 셈"},
    "ehentai": {"name": "e-hentai", "region": "동인지", "unit": "갤러리 수",
                "how": "그달 올라온 동인지 전체의 캐릭터 태그를 셈"},
}


def r(x, n=4):
    return None if x is None or x != x else round(float(x), n)


def runs(ix):
    """Month indices -> flat run list [start, length, start, length, ...]."""
    out = []
    for i in ix:
        if out and out[-2] + out[-1] == i:
            out[-1] += 1
        else:
            out += [i, 1]
    return out


def series_out(s):
    return {
        "raw": [r(v) for v in s["raw"]],
        "trend": [r(v) for v in s["trend"]],
        "seasonal": [r(v) for v in s["seasonal"]],
        "segments": [{"from": g["from"], "to": g["to"], "n": g["n"], "mean": r(g["mean"]),
                      "slope": r(g["slope_per_year"]), "ci": [r(c) for c in g["ci"]],
                      "flat": g.get("flat"), "dir": g.get("dir"), "min_len": g.get("min_len")}
                     for g in s["segments"]],
        "margin": r(s.get("flat_margin")),
        "verdict": s["verdict"],
    }


def export_site(site):
    a = json.load(open(os.path.join(AN, site + ".json")))
    if "series" not in a:
        return None, None
    months = a["series"]["eff_n"]["months"]
    cols = ["month", "rank", "character", "name_en", "name_ko", "ip", "ip_name_ko", "media",
            "items", "depth_ok"]
    d = pd.read_csv(os.path.join(ST, site + ".csv"), usecols=cols)
    d = d[d.depth_ok == 1]
    midx = {m: i for i, m in enumerate(months)}
    d["mi"] = d.month.map(midx)
    d = d.dropna(subset=["mi"])
    vol = d.groupby("mi")["items"].sum().reindex(range(len(months))).fillna(0).astype(int).tolist()

    ev = set(a["event_type"]["characters"].keys())
    chars = {}
    for c, g in d.groupby("character"):
        f = g.iloc[0]
        chars[c] = [f.name_en if f.name_en == f.name_en else c,
                    f.name_ko if f.name_ko == f.name_ko else "",
                    f.ip if f.ip == f.ip else "",
                    f.ip_name_ko if f.ip_name_ko == f.ip_name_ko else "",
                    f.media if f.media == f.media else "",
                    1 if c in ev else 0,
                    runs(sorted(int(x) for x in g.mi.unique()))]

    # top 10 per year by summed items, and top IPs per year by seats
    d["year"] = d.month.str[:4]
    top = {}
    for y, g in d.groupby("year"):
        t = g.groupby("character")["items"].sum().sort_values(ascending=False).head(10)
        ips = g[g.ip.notna()].groupby("ip")["character"].count().sort_values(ascending=False).head(5)
        top[y] = {"chars": [[c, int(v)] for c, v in t.items()],
                  "ips": [[i, int(v)] for i, v in ips.items()]}
    ipname = d.dropna(subset=["ip"]).drop_duplicates("ip").set_index("ip")["ip_name_ko"].to_dict()

    el = a.get("elasticity") or {}
    summary = {
        "site": site, **SITE_INFO.get(site, {"name": site}),
        "depth": a["depth"], "top_k": a["top_k"], "reference_only": a["reference_only"],
        "verdict": a["verdict"], "gaps": a.get("gap_months", []),
        "series": {k: series_out(v) for k, v in a["series"].items()},
        "volume": vol,
        "elasticity": {k: {"beta": r(v["beta"]), "ci": [r(c) for c in v["ci"]]} for k, v in el.items()},
        "event": [{"id": k, "name": v["name_en"], "ip": v["ip"], "peak": v["peak_months"],
                   "months": v["months_in_depth"], "years": v["years"], "p": v["p"]}
                  for k, v in a["event_type"]["characters"].items()],
        "event_seat": [r(a["event_type"]["seat_share"].get(m, 0)) for m in months],
        "top": top,
        "ipname": {k: (v if v == v else "") for k, v in ipname.items()},
        "n_chars": len(chars),
    }
    return summary, {"months": months, "chars": chars}


def main():
    os.makedirs(OUT, exist_ok=True)
    sites = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(AN) if f.endswith(".json") and not f.startswith("market-"))
    out = {"months": None, "sites": []}
    for s in sites:
        sm, ch = export_site(s)
        if sm is None:
            print("skip", s, "(no series)")
            continue
        out["months"] = ch["months"]
        out["sites"].append(sm)
        with open(os.path.join(OUT, f"chars-{s}.json"), "w") as f:
            json.dump(ch, f, ensure_ascii=False, separators=(",", ":"))
        print(s, "chars", len(ch["chars"]))
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    export_market()


def export_market():
    """Copy market (analysis_market.py) and lifecycle (analysis_lifecycle.py) analyses for the report, trimmed: lifecycle keeps the 30 largest IPs."""
    for f in sorted(os.listdir(AN)):
        if not f.startswith(("market-", "life-", "patterns")):
            continue
        with open(os.path.join(AN, f)) as fh:
            d = json.load(fh)
        if "lifecycle" in d:
            d["lifecycle"]["ips"] = d["lifecycle"]["ips"][:30]
        with open(os.path.join(OUT, f), "w") as fh:
            json.dump(d, fh, ensure_ascii=False, separators=(",", ":"))
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")


if __name__ == "__main__":
    main()
