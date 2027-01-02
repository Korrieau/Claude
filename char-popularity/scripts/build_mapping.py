"""Build character master rows for a list of Danbooru character tags.

For each tag: Danbooru wiki other_names (-> Japanese / Pixiv tag),
Wikipedia titles in ja/en/ko/zh (via Wikidata sitelinks, character check),
AniList id + favourites + media formats.

usage: python build_mapping.py tags.txt out.json
"""
import json
import os
import re
import sys

from common import RAW, Polite, load_json, save_json

dan = Polite(min_interval=0.7)
wiki = Polite(min_interval=1.0)
ani = Polite(min_interval=2.2)  # AniList: 30 req/min while degraded

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
KANA = re.compile(r"[\u3040-\u30ff]")
CHAR_CLASSES = None  # filled lazily: Wikidata P31 ids considered "character"


def danbooru_wiki(tag):
    r = dan.get("https://danbooru.donmai.us/wiki_pages.json",
                {"search[title]": tag, "only": "title,other_names,body"})
    d = r.json()
    if not d:
        return [], ""
    return d[0].get("other_names") or [], (d[0].get("body") or "")[:600]


def pick_japanese(names):
    # Danbooru lists the canonical Japanese name first
    # skip Chinese-only spellings: simplified hanzi are not encodable in cp932
    def ok(n):
        try:
            n.encode("cp932")
            return True
        except UnicodeEncodeError:
            return False
    jp = [n for n in names if JP.search(n)]
    good = [n for n in jp if ok(n)]
    return (good or jp or [""])[0]


def wikidata_by_title(site, title):
    r = wiki.get("https://www.wikidata.org/w/api.php", {
        "action": "wbgetentities", "sites": site, "titles": title,
        "props": "sitelinks|claims|labels", "languages": "en|ja",
        "normalize": 1, "format": "json"})
    ents = r.json().get("entities", {})
    for qid, e in ents.items():
        if qid.startswith("Q"):
            return qid, e
    return None, None


def is_character(e):
    p31 = [c["mainsnak"].get("datavalue", {}).get("value", {}).get("id")
           for c in e.get("claims", {}).get("P31", [])]
    if not p31:
        return False, p31
    r = wiki.get("https://www.wikidata.org/w/api.php", {
        "action": "wbgetentities", "ids": "|".join(x for x in p31 if x),
        "props": "labels", "languages": "en", "format": "json"})
    labels = [v.get("labels", {}).get("en", {}).get("value", "").lower()
              for v in r.json().get("entities", {}).values()]
    ok = any(("character" in l or "fictional" in l or "mascot" in l
              or "vocaloid" in l or "virtual youtuber" in l or "vtuber" in l
              or "virtual" in l) for l in labels)
    return ok, labels


CHAR_CAT = re.compile(r"(架空|登場人物|キャラクター|バーチャルYouTuber|VOCALOID|マスコット"
                      r"|[Ff]ictional|characters|[Vv]irtual YouTubers|[Mm]ascots|Vocaloids)")


def wp_lookup(lang, title):
    """Standalone (non-section-redirect) article with character-like categories."""
    r = wiki.get(f"https://{lang}.wikipedia.org/w/api.php", {
        "action": "query", "titles": title, "redirects": 1, "format": "json",
        "prop": "langlinks|pageprops|categories", "lllimit": 50, "cllimit": 50,
        "clshow": "!hidden", "ppprop": "wikibase_item"})
    q = r.json().get("query", {})
    for rd in q.get("redirects", []):
        if rd.get("tofragment"):
            return None  # redirect to a section of the series article
    for pid, p in q.get("pages", {}).items():
        if pid.startswith("-"):
            return None
        cats = [c["title"] for c in p.get("categories", [])]
        if not any(CHAR_CAT.search(c) for c in cats):
            return None
        ll = {x["lang"]: x["*"] for x in p.get("langlinks", [])}
        ll[lang] = p["title"]
        return {"wikidata": p.get("pageprops", {}).get("wikibase_item", ""),
                "wd_class": "; ".join(c.split(":", 1)[-1] for c in cats
                                      if CHAR_CAT.search(c))[:200],
                **{f"wiki_{l}": ll.get(l, "") for l in ("ja", "en", "ko", "zh")}}
    return None


def wiki_titles(ja_name, en_name):
    for lang, t in (("ja", ja_name), ("en", en_name)):
        if t:
            hit = wp_lookup(lang, t)
            if hit:
                return hit
    return {"wikidata": "", "wd_class": "", "wiki_ja": "", "wiki_en": "",
            "wiki_ko": "", "wiki_zh": ""}


ANI_Q = """query($s:String){Page(perPage:5){characters(search:$s){id favourites
name{full native alternative} media(perPage:3,sort:POPULARITY_DESC){nodes{
title{romaji} type format}}}}}"""


def anilist(ja_name, en_name):
    for s in (ja_name, en_name):
        if not s:
            continue
        r = ani.post("https://graphql.anilist.co", json={"query": ANI_Q,
                                                       "variables": {"s": s}})
        if r.status_code == 429:
            import time; time.sleep(65)
            r = ani.post("https://graphql.anilist.co", json={
                "query": ANI_Q, "variables": {"s": s}})
        try:
            chars = r.json()["data"]["Page"]["characters"]
        except Exception:
            continue
        for c in chars:
            nat = (c["name"]["native"] or "").replace(" ", "")
            full = (c["name"]["full"] or "").lower()
            if (ja_name and nat == ja_name.replace(" ", "")) or \
               (en_name and set(full.split()) == set(en_name.lower().split())):
                media = c["media"]["nodes"]
                return {"anilist_id": c["id"], "anilist_fav": c["favourites"],
                        "anilist_media": "; ".join(
                            f"{m['title']['romaji']}[{m['format']}]" for m in media)}
    return {"anilist_id": "", "anilist_fav": "", "anilist_media": ""}


def ja_candidates(names, k=3):
    def ok(n):
        try:
            n.encode("cp932")
            return True
        except UnicodeEncodeError:
            return False
    return [n for n in names if JP.search(n) and ok(n)][:k]


def en_from_tag(tag):
    base = re.sub(r"_\(.*?\)$", "", tag)
    return base.replace("_", " ").title()


def build(tags, out):
    res = load_json(out, {})
    for i, t in enumerate(tags):
        if t in res:
            continue
        others, body = danbooru_wiki(t)
        ja = pick_japanese(others)
        en = en_from_tag(t)
        row = {"danbooru_tag": t, "name_en_guess": en, "name_ja": ja,
               "other_names": others[:8]}
        row.update(anilist(ja, en))
        res[t] = row
        if i % 10 == 0:
            save_json(out, res)
            print(f"  {i}/{len(tags)} {t} ja={ja} ani={row['anilist_id']}")
    save_json(out, res)
    return res


def add_wiki(res, out):
    for i, (t, row) in enumerate(res.items()):
        if "wiki_ja" in row:
            continue
        row.update(wiki_titles(row["name_ja"], row["name_en_guess"]))
        if i % 10 == 0:
            save_json(out, res)
    save_json(out, res)
    return res


if __name__ == "__main__":
    tags = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    build(tags, sys.argv[2])
