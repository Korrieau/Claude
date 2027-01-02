"""Robustness of the main conclusions to the rank band (top 50 / 100 / 300 / 1000).

Reads the outputs of robustness_run.sh (/tmp/rob/<K>/: axes.json, genre.json, h1/<site>.json) and the
main outputs, and writes report/data/robustness.json: one row per conclusion and site with the value at
each band and whether the conclusion still holds there.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KS = [50, 100, 300, 1000]
SITES = ["danbooru", "pixiv_ranking", "nico"]


def load(k, name):
    p = f"/tmp/rob/{k}/{name}"
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def cell(ax, site, v, k):
    A = load(k, "axes.json")
    for r in A["sites"][site]["chars"].get(ax, []):
        if r["v"] == v:
            return r
    return None


def ipcell(ax, site, v, k):
    A = load(k, "axes.json")
    for r in A["sites"][site]["ips"].get(ax, []):
        if r["v"] == v:
            return r
    return None


def pct(r):
    return None if r is None else round(r["settle"] * 100, 1)


def sig(r):
    return r is not None and r["q"] < 0.05


# Each check: (id, text, sites, fn(site, k) -> (shown value, holds: bool|None))
def c_vtuber(s, k):
    rows = load(k, "axes.json")["sites"][s]["chars"]["media"]
    top = max(rows, key=lambda r: r["settle"])
    v = next((r for r in rows if r["v"] == "vtuber"), None)
    return f"{pct(v)}%", top["v"] == "vtuber"


def c_gender(s, k):
    f, m = cell("gender", s, "female", k), cell("gender", s, "male", k)
    return f"여 {pct(f)}% / 남 {pct(m)}%", f["settle"] > m["settle"] and (sig(m) or sig(f))


def c_male_anime(s, k):
    r = cell("gender_x_media", s, "male|anime", k)
    if r is None:
        return "15명 미만", None
    return f"{pct(r)}% ({r['n']}명)", r["settle"] == 0


def c_male_vs_female_anime(s, k):
    f, m = cell("gender_x_media", s, "female|anime", k), cell("gender_x_media", s, "male|anime", k)
    if f is None or m is None:
        return "15명 미만", None
    return f"여 {pct(f)}% / 남 {pct(m)}%", f["settle"] > m["settle"]


def c_game_anime(s, k):
    G = load(k, "genre.json")["sites"][s]["pair"]
    g, a = G["settle_game"] * 100, G["settle_anime"] * 100
    want = "anime" if s == "danbooru" else "game"
    holds = (a > g) if want == "anime" else (g > a)
    return f"게임 {g:.1f}% / 애니 {a:.1f}%", holds


def c_pixiv_genre(s, k):
    gi, g, c = cell("genre", s, "gacha_idol", k), cell("genre", s, "gacha", k), cell("genre", s, "console", k)
    if not (gi and g and c):
        return "자료 부족", None
    return f"리듬 {pct(gi)} / 가챠 {pct(g)} / 콘솔 {pct(c)}%", gi["settle"] > g["settle"] > c["settle"]


def c_adult(s, k):
    lo, mid, hi = (cell("adult", s, v, k) for v in ("low", "mid", "high"))
    return f"낮음 {pct(lo)} / 중간 {pct(mid)} / 높음 {pct(hi)}%", mid["settle"] > lo["settle"] and mid["settle"] > hi["settle"] and sig(mid)


def c_hairlen(s, k):
    lo, sh = cell("hairlen", s, "long", k), cell("hairlen", s, "short", k)
    return f"긴 {pct(lo)} / 짧은 {pct(sh)}%", lo["settle"] > sh["settle"] and (sig(lo) or sig(sh))


def c_hair(s, k):
    rows = load(k, "axes.json")["sites"][s]["chars"]["hair"]
    n = sum(1 for r in rows if r["q"] < 0.05 and r["v"] != "unknown")
    return f"유의한 색 {n}개", n == 0


def c_country(s, k):
    rows = [r for r in load(k, "axes.json")["sites"][s]["chars"]["country"] if r["v"] in ("JP", "CN", "KR")]
    n = sum(1 for r in rows if r["q"] < 0.05)
    return " / ".join(f"{r['v']} {pct(r)}%" for r in rows), n == 0


def c_jp_gacha(s, k):
    a, b = cell("country_x_game", s, "JP|gacha_all", k), cell("country_x_game", s, "JP|other_game", k)
    return f"가챠 {pct(a)} / 가챠 외 {pct(b)}%", a["settle"] > b["settle"] and sig(a) and sig(b)


def c_male_jp(s, k):
    a, b = cell("gender_x_country", s, "male|JP", k), cell("gender_x_country", s, "male|CN", k)
    return f"일본 {pct(a)} / 중국 {pct(b)}%", sig(a) and a["settle"] < b["settle"]


def c_recent(s, k):
    rows = load(k, "axes.json")["sites"][s]["chars"]["era"]
    r = next(r for r in rows if r["v"] == "2024~2026")
    return f"{pct(r)}%", r["settle"] == min(x["settle"] for x in rows)


def c_flash(s, k):
    G = load(k, "genre.json")["sites"][s]["ips"]
    a = next((r for r in G if r["g"] == "anime"), None); g = next((r for r in G if r["g"] == "game:gacha"), None)
    if not (a and g):
        return "자료 부족", None
    if a["flash"] == 0 and g["flash"] == 0:  # deep band: IPs never leave it, so no IP can be classed as a flash
        return "판정 불가(작품이 순위권을 떠나지 않음)", None
    return f"애니 {a['flash'] * 100:.0f}% / 가챠 {g['flash'] * 100:.0f}%", a["flash"] > g["flash"]


def c_cn_peak(s, k):
    a, b = ipcell("country_x_game", s, "CN|gacha_all", k), ipcell("country_x_game", s, "JP|gacha_all", k)
    if not (a and b):
        return "자료 부족", None
    return f"중국 {a['peak_med']} / 일본 {b['peak_med']}%", a["peak_med"] > b["peak_med"]


def c_h1(s, k):
    H = load(k, f"h1/{s}.json")
    if not H:
        return "–", None
    v = H.get("verdict")
    return {"support": "지지", "against": "반대", "inconclusive": "유보"}.get(v, str(v)), v == "support"


CHECKS = [
    ("h1", "H1: 최근 구간의 유효 캐릭터 수가 평탄하다", ["danbooru", "pixiv_ranking"], c_h1),
    ("vtuber", "버튜버의 안착률이 가장 높다", SITES, c_vtuber),
    ("gender", "여성 캐릭터의 안착률이 남성보다 유의하게 높다", SITES, c_gender),
    ("male_anime", "애니메이션 원작 남성 캐릭터 중 안착한 캐릭터가 없다", ["danbooru", "pixiv_ranking"], c_male_anime),
    ("male_anime2", "애니메이션 원작에서 여성 안착률이 남성보다 높다", ["danbooru", "pixiv_ranking"], c_male_vs_female_anime),
    ("game_anime", "안착률: Danbooru는 애니 > 게임, Pixiv 랭킹은 게임 > 애니", ["danbooru", "pixiv_ranking"], c_game_anime),
    ("genre", "리듬·아이돌 가챠 > 일반 가챠 > 콘솔 게임 순으로 안착률이 높다", ["pixiv_ranking"], c_pixiv_genre),
    ("adult", "성인 그림 비중이 중간(15~35%)인 캐릭터의 안착률이 가장 높다", ["danbooru"], c_adult),
    ("hairlen", "긴 머리 캐릭터의 안착률이 짧은 머리보다 유의하게 높다", ["danbooru"], c_hairlen),
    ("hair", "머리색은 안착률과 유의한 관계가 없다", SITES, c_hair),
    ("country", "원작 국가만으로는 안착률 차이가 유의하지 않다", ["danbooru"], c_country),
    ("jp_gacha", "일본 가챠 게임은 높고 일본 가챠 외 게임은 낮다(둘 다 유의)", ["pixiv_ranking"], c_jp_gacha),
    ("male_jp", "일본 원작 남성은 유의하게 낮고 중국 원작 남성보다 낮다", ["danbooru"], c_male_jp),
    ("recent", "2024~2026년 진입 캐릭터의 안착률이 가장 낮다(우측 절단)", ["danbooru", "pixiv_ranking"], c_recent),
    ("flash", "애니 작품의 반짝 비율이 가챠 작품보다 높다", ["danbooru", "pixiv_ranking"], c_flash),
    ("cn_peak", "중국 가챠 작품의 정점 점유율이 일본 가챠보다 높다", ["danbooru", "pixiv_ranking"], c_cn_peak),
]


def main():
    depth = {}
    for s in SITES:
        X = load(1000, f"explore-{s}.json")
        depth[s] = X["depth"]
    rows = []
    for cid, text, sites, fn in CHECKS:
        for s in sites:
            vals = []
            for k in KS:
                kk = min(k, depth[s])
                try:
                    shown, holds = fn(s, k)
                except Exception as e:  # missing group at this band
                    shown, holds = f"계산 불가", None
                vals.append(dict(k=k, band=kk, v=shown, holds=holds))
            hs = [v["holds"] for v in vals if v["holds"] is not None]
            verdict = "유지" if hs and all(hs) else "뒤집힘" if hs and not any(hs) else "기준에 따라 다름" if hs else "–"
            rows.append(dict(id=cid, text=text, site=s, vals=vals, verdict=verdict))
            print(f"{cid:12} {s:14} {verdict:10}", " | ".join(f"{v['band']}:{v['v']}{'' if v['holds'] else ' ✗' if v['holds'] is False else ' ?'}" for v in vals))
    out = os.path.join(ROOT, "report", "data", "robustness.json")
    json.dump(dict(ks=KS, depth=depth, rows=rows), open(out, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
