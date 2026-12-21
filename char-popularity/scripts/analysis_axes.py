"""Section 4.19: one metric set applied to every comparison axis and to their crosses.

Character metrics (every character in explore-<site>.json with a known entry month, top-K band):
  n, settle rate (+ Fisher vs the rest, BH over all rows of the site), median months in band,
  median settled duration, median best rank.
IP metrics (history-<site>.json IP trajectories; IP axes only): n, median peak share,
  median half-life, flash share.
Axes: media, game genre (ip-game-genre.csv), origin country, gender, hair colour, hair length (Safebooru
  traits), adult share of posts (Danbooru), entry era of the character, debut era of the IP, and crosses:
  country x game type, gender x media, gender x game genre, gender x country, entry era x media,
  hair colour x entry era.
Output: report/data/axes.json
"""
import csv
import json
import os
import statistics as st

from scipy.stats import fisher_exact

from analysis_traits import load_traits

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RD = os.environ.get("RD_DIR") or os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
GENRE = {r["ip"]: r["genre"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "ip-game-genre.csv"), encoding="utf-8"))}
COLS = ["tag", "name", "ip", "ip_name", "media", "country", "enter", "settle", "peak", "decline", "last", "months",
        "best_rank", "peak_share", "status"]
LAB = {"media": "원작 매체", "genre": "게임 장르", "country": "원작 국가", "gender": "성별", "era": "캐릭터 진입 시기",
       "ip_era": "작품 등장 시기", "country_x_game": "원작 국가 × 게임 유형", "gender_x_media": "성별 × 원작 매체",
       "era_x_media": "진입 시기 × 원작 매체", "hair": "머리색", "hairlen": "머리 길이", "adult": "성인 그림 비율",
       "gender_x_genre": "성별 × 게임 장르", "gender_x_country": "성별 × 원작 국가", "hair_x_era": "머리색 × 진입 시기"}
VAL = {"aqua": "청록", "black": "검정", "blonde": "금발", "blue": "파랑", "brown": "갈색", "green": "초록", "grey": "회색", "orange": "주황", "pink": "분홍", "purple": "보라", "red": "빨강", "white": "흰색", "long": "긴 머리", "medium": "중간 길이", "short": "짧은 머리", "game": "게임", "anime": "애니메이션", "manga": "만화", "novel": "소설", "vtuber": "버튜버", "other": "기타",
       "JP": "일본", "CN": "중국", "KR": "한국", "US": "미국", "female": "여성", "male": "남성", "unknown": "미상",
       "gacha": "수집형 가챠", "gacha_idol": "리듬·아이돌 가챠", "console": "콘솔·PC 패키지", "indie": "인디·동인",
       "online": "온라인 대전·MMO", "fighting": "대전 격투", "vn_adult": "비주얼 노벨·성인", "unclassified": "미분류",
       "nongame": "게임 외", "low": "15% 미만", "mid": "15~35%", "high": "35% 이상", "gacha_all": "가챠 게임", "other_game": "가챠 외 게임"}
MIN_N = 15


def era(y):
    y = int(y)
    return "2015~2017" if y <= 2017 else "2018~2020" if y <= 2020 else "2021~2023" if y <= 2023 else "2024~2026"


def med(v):
    v = [x for x in v if x is not None]
    return round(float(st.median(v)), 2) if v else None


def bh(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    out, prev = [None] * m, 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        prev = min(prev, ps[i] * m / rank)
        out[i] = round(prev, 4)
    return out


def game_type(ip, media):
    if media != "game":
        return "nongame"
    return "gacha_all" if GENRE.get(ip, "") in ("gacha", "gacha_idol") else "other_game"


def adult_share(site):
    """Danbooru only: adult share of a character's posts over its months in the top K."""
    if site != "danbooru":
        return {}
    import pandas as pd
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", "danbooru.csv"), low_memory=False,
                    usecols=["character", "rank", "items", "adult_items"])
    d = d[d["rank"] <= 100]
    g = d.groupby("character")[["items", "adult_items"]].sum()
    return (g.adult_items / g["items"]).to_dict()


def run(site, TR):
    X = json.load(open(os.path.join(RD, f"explore-{site}.json"), encoding="utf-8"))
    H = json.load(open(os.path.join(RD, f"history-{site}.json"), encoding="utf-8"))
    M = X["months"]
    rows = [dict(zip(COLS, r)) for r in X["chars"]]
    rows = [r for r in rows if r["enter"] is not None and r["enter"] > 0]
    ADULT = adult_share(site)
    for r in rows:
        md = r["media"] or "other"
        r["media"] = md
        r["genre"] = GENRE.get(r["ip"] or "", "unclassified") if md == "game" else None
        co = r["country"] or "unknown"
        r["country"] = co if co in ("JP", "CN", "KR", "US") else "other"
        r["gender"] = (TR.get(r["tag"]) or {}).get("gender", "unknown")
        r["era"] = era(M[r["enter"]][:4])
        r["country_x_game"] = f'{r["country"]}|{game_type(r["ip"], md)}'
        r["gender_x_media"] = f'{r["gender"]}|{md}'
        r["era_x_media"] = f'{r["era"]}|{md}'
        tr = TR.get(r["tag"]) or {}
        r["hair"] = tr.get("hair") if tr else None
        r["hairlen"] = tr.get("hairlen") if tr else None
        r["gender_x_genre"] = f'{r["gender"]}|{r["genre"]}' if r["genre"] else None
        r["gender_x_country"] = f'{r["gender"]}|{r["country"]}'
        r["hair_x_era"] = f'{r["hair"]}|{r["era"]}' if r["hair"] else None
        a = ADULT.get(r["tag"])
        r["adult"] = None if a is None else ("low" if a < 0.15 else "mid" if a < 0.35 else "high")
    axes = ["media", "genre", "country", "gender", "era", "hair", "hairlen", "adult", "country_x_game", "gender_x_media",
            "gender_x_genre", "gender_x_country", "era_x_media", "hair_x_era"]
    out, ps, refs = {}, [], []
    for ax in axes:
        vals = sorted({r[ax] for r in rows if r[ax] is not None})
        res = []
        for v in vals:
            a = [r for r in rows if r[ax] == v]
            b = [r for r in rows if r[ax] is not None and r[ax] != v]
            if len(a) < MIN_N:
                continue
            sa = sum(1 for r in a if r["settle"] is not None)
            sb = sum(1 for r in b if r["settle"] is not None)
            p = fisher_exact([[sa, len(a) - sa], [sb, len(b) - sb]])[1]
            dur = [((r["decline"] if r["decline"] is not None else len(M) - 1) - r["settle"]) for r in a if r["settle"] is not None]
            res.append(dict(v=v, n=len(a), settle=round(sa / len(a), 4), months_med=med([r["months"] for r in a]),
                            dur_med=med(dur), best_med=med([r["best_rank"] for r in a]), p=p))
            ps.append(p)
            refs.append(res[-1])
        out[ax] = res
    for r, q in zip(refs, bh(ps)):
        r["q"] = q
        r["p"] = round(r["p"], 5)
    # IP axes
    ipaxes = {}
    ips = H["ips"]
    for r in ips:
        md = r.get("media") or "other"
        co = r.get("country") or "unknown"
        r["_media"] = md
        r["_genre"] = GENRE.get(r["id"], "unclassified") if md == "game" else None
        r["_country"] = co if co in ("JP", "CN", "KR", "US") else "other"
        r["_ip_era"] = era(M[r["enter"]][:4]) if r["enter"] and r["enter"] > 0 else None
        r["_country_x_game"] = f'{r["_country"]}|{game_type(r["id"], md)}'
    for ax in ["media", "genre", "country", "ip_era", "country_x_game"]:
        res = []
        for v in sorted({r["_" + ax] for r in ips if r["_" + ax] is not None}):
            a = [r for r in ips if r["_" + ax] == v]
            if len(a) < 3:
                continue
            res.append(dict(v=v, n=len(a), peak_med=med([r["peak_v"] for r in a]), half_med=med([r["half"] for r in a]),
                            flash=round(sum(1 for r in a if r["kind"] == "flash") / len(a), 3),
                            held=round(sum(1 for r in a if r["kind"] in ("held", "eased", "rising")) / len(a), 3)))
        ipaxes[ax] = res
    return dict(K=X["K"], n=len(rows), chars=out, ips=ipaxes, n_tests=len(ps))


def main():
    TR = load_traits()
    res = {"labels": LAB, "values": VAL, "sites": {}}
    for s in SITES:
        res["sites"][s] = run(s, TR)
        print(s, "chars", res["sites"][s]["n"], "tests", res["sites"][s]["n_tests"])
        for ax, rows in res["sites"][s]["chars"].items():
            print("  ", ax, [(r["v"], r["n"], round(r["settle"] * 100, 1), r["dur_med"], r["q"]) for r in rows])
        for ax, rows in res["sites"][s]["ips"].items():
            print("   ip", ax, [(r["v"], r["n"], r["peak_med"], r["half_med"], r["flash"]) for r in rows])
    out = os.path.join(RD, "axes.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
