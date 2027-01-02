"""Source sufficiency check: 7 characters x 5 months x every source.
Writes data/raw/assess.json (resumable)."""
import json
import os
import re

import requests

import count_sources as cs
import dc_gallery as dcg
import reddit
from common import RAW, UA, BROWSER_UA, Polite, load_json, month_bounds, save_json
from trends import Trends

MONTHS = ["2015-06", "2018-06", "2021-06", "2024-06", "2026-06"]
C = {
    "hatsune_miku": dict(ja="初音ミク", kr="하츠네미쿠", zh="初音未来", en="HatsuneMiku",
                         zhwork="", sub="hatsune", term="Miku", dcq="보컬로이드"),
    "hakurei_reimu": dict(ja="博麗霊夢", kr="하쿠레이레이무", zh="博丽灵梦", en="HakureiReimu",
                          zhwork="东方", sub="touhou", term="Reimu", dcq="동방프로젝트"),
    "shimakaze_(kancolle)": dict(ja="島風(艦隊これくしょん)", kr="시마카제", zh="岛风", en="Shimakaze",
                                 zhwork="舰队collection", sub="kancolle", term="Shimakaze", dcq="함대 컬렉션"),
    "frieren": dict(ja="フリーレン", kr="프리렌", zh="芙莉莲", en="Frieren",
                    zhwork="", sub="Frieren", term="Frieren", dcq="장송의 프리렌"),
    "furina_(genshin_impact)": dict(ja="フリーナ", kr="푸리나", zh="芙宁娜", en="Furina",
                                    zhwork="原神", sub="Genshin_Impact", term="Furina", dcq="원신"),
    "hina_(blue_archive)": dict(ja="空崎ヒナ", kr="히나", zh="空崎日奈", en="Hina",
                                zhwork="碧蓝档案", sub="BlueArchive", term="Hina", dcq="블루 아카이브"),
    "houshou_marine": dict(ja="宝鐘マリン", kr="호쇼마린", zh="宝钟玛琳", en="HoushouMarine",
                           zhwork="", sub="Hololive", term="Marine", dcq="홀로라이브"),
}
OUT = os.path.join(RAW, "assess.json")
res = load_json(OUT, {})
dan = Polite(min_interval=0.8, ua=UA)
bili = cs.Bili()


def put(k, v):
    res[k] = v
    save_json(OUT, res)
    print(k, v, flush=True)


def dan_count(tag, ym):
    a, b = month_bounds(ym)
    r = dan.get("https://danbooru.donmai.us/counts/posts.json", {"tags": f"{tag} date:{a}...{b}"})
    try:
        return r.json()["counts"]["posts"]
    except Exception:
        return None


def dc_gallery_id(q):
    r = dcg.http.get(f"https://search.dcinside.com/gallery/q/{requests.utils.quote(q)}")
    m = re.findall(r'href="https://gall\.dcinside\.com/(mgallery/board|board|mini/board)/lists/\?id=([\w]+)"[^>]*>([^<]+)', r.text)
    return m[0] if m else None


for c, v in C.items():
    for ym in MONTHS:
        for src, fn in [
            ("danbooru", lambda: dan_count(c, ym)),
            ("pixiv_ja", lambda: cs.pixiv_count(v["ja"], ym)),
            ("pixiv_kr", lambda: cs.pixiv_count(v["kr"], ym)),
            ("pixiv_zh", lambda: cs.pixiv_count(v["zh"], ym)),
            ("pixiv_en", lambda: cs.pixiv_count(v["en"], ym)),
            ("pixiv_novel", lambda: cs.pixiv_novel_count(v["ja"], ym)),
            ("nico", lambda: cs.nico_count(v["ja"], ym)),
            ("dlsite", lambda: cs.dlsite_count(v["ja"], ym)),
            ("bilibili", lambda: bili.month((v["zh"] + " " + v["zhwork"]).strip(), ym)[0]),
        ]:
            k = f"{c}|{ym}|{src}"
            if k not in res:
                try:
                    put(k, fn())
                except Exception as e:
                    put(k, f"ERR {e!r}"[:80])

# DC galleries (work level)
for c, v in C.items():
    k = f"{c}|dc_gallery"
    if k not in res:
        g = dc_gallery_id(v["dcq"])
        put(k, g)
    g = res[k]
    if g and f"{c}|dc" not in res:
        gtype = "mgallery" if g[0].startswith("mgallery") else ("mini" if g[0].startswith("mini") else "board")
        dcg.K = 60
        st = dcg.collect(gtype, g[1])
        put(f"{c}|dc", {ym: st["monthly"].get(ym) for ym in MONTHS} if st else None)

# Reddit: subreddit posts and character title mentions, only the 5 months
for c, v in C.items():
    for kind, params in (("reddit_sub", {"subreddit": v["sub"]}),
                         ("reddit_mention", {"subreddit": v["sub"], "title": v["term"]})):
        k = f"{c}|{kind}"
        if k in res:
            continue
        out = {}
        for ym in MONTHS:
            a, b = month_bounds(ym)
            y, m = map(int, ym.split("-"))
            nb = f"{y + (m == 12):04d}-{m % 12 + 1:02d}-01"
            r = reddit.agg(params, a, nb)
            out[ym] = (sum(r.values()) if r else (0 if r == {} else None))
        put(k, out)

# Google Trends: local keyword per region, two batches, full monthly series
tr = Trends(min_interval=12)
names = list(C)
for geo, key in (("JP", "ja"), ("KR", "kr"), ("TW", "zh"), ("US", "en"), ("", "en")):
    for gprop in ("", "youtube"):
        for bi, batch in enumerate((names[:4], [names[0]] + names[4:])):
            k = f"trends|{geo or 'WORLD'}|{gprop or 'web'}|{bi}"
            if k in res:
                continue
            kws = [C[n][key] if key != "zh" else C[n]["zh"] for n in batch]
            try:
                s = tr.series(kws, geo=geo, gprop=gprop)
                put(k, {"chars": batch, "kws": kws, **{ym: s.get(ym) for ym in MONTHS}})
            except Exception as e:
                put(k, f"ERR {e!r}"[:80])
print("assess done")
