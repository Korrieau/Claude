"""Cross-check worker by region group, per month for Danbooru top-N base characters.

groups:
  jp: pixiv (illust), pixiv_novel, nico, dlsite   (Japanese tag chosen by Pixiv count)
  cn: bilibili (weekly sums; bili_sat = saturated weeks)  (Chinese name chosen by count)
  en: gelbooru, safebooru                         (Danbooru-style tag)
  kr: pixiv_kr (Korean-language Pixiv tag)        (Hangul name chosen by Pixiv count)
Waits for Danbooru month files; resumable.
usage: python crosscheck.py jp|cn|en [N=50]
"""
import os
import re
import sys
import time

import count_sources as cs
from build_mapping import danbooru_wiki, ja_candidates
from common import RAW, load_json, months, save_json

grp = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 50
SUB = grp in ("jpb", "cnb")  # helper worker: other hosts, reads the base worker's chosen words
BASE = grp[:2]
IMPL = load_json(os.path.join(RAW, "danbooru_implications.json"), {})
NAMES = os.path.join(RAW, f"names_{BASE}.json")       # tag -> other_names
CHOSEN = os.path.join(RAW, f"chosen_{BASE}.json")     # tag -> chosen search word
OUT = os.path.join(RAW, f"cross_{grp}_top{N}.json")  # month -> {tag: {field: val}}
HAN = re.compile(r"^[\u3400-\u9fff·・\s]+$")
HANGUL = re.compile(r"[\uac00-\ud7a3]")
bili = cs.Bili() if grp == "cn" else None


def top_base(ym):
    d = load_json(os.path.join(RAW, "danbooru", f"{ym}.json"), None)
    if not d or not d.get("done"):
        return None
    tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0)
           for c in set(d["safe"]) | set(d["adult"]) if c not in IMPL}
    return sorted(tot, key=lambda c: -tot[c])[:N]


def other_names(c):
    names = load_json(NAMES, {})
    if c not in names:
        names[c] = danbooru_wiki(c)[0]
        save_json(NAMES, names)
    return names[c]


def zh_candidates(names, k=3):
    def not_jp(n):  # Chinese spelling: hanzi only, or not cp932-encodable
        try:
            n.encode("cp932")
            return bool(HAN.match(n))
        except UnicodeEncodeError:
            return True
    return [n for n in names if HAN.match(n) or not_jp(n)][:k]


def chosen(c, ym):
    ch = load_json(CHOSEN, {})
    if c in ch:
        return ch[c]
    if SUB:
        return "WAIT"
    names = other_names(c)
    best = None
    if grp == "jp":
        cands = ja_candidates(names)
        got = {n: cs.pixiv_count(n, ym) or 0 for n in cands}
    elif grp == "kr":
        cands = [n for n in names if HANGUL.search(n)][:3]
        got = {n: cs.pixiv_count(n, ym) or 0 for n in cands}
    else:
        cands = zh_candidates(names)
        a, b = month_ts(ym)
        got = {n: (bili.n(n, a + 14 * 86400, a + 15 * 86400 - 1) or 0) for n in cands}
    if got:
        best = max(got, key=got.get)
    ch = load_json(CHOSEN, {})
    ch[c] = best
    save_json(CHOSEN, ch)
    return best


WORKS = os.path.join(RAW, "work_zh.json")


def work_zh(c, ym):
    """Chinese name of the character's main copyright (from Danbooru wiki)."""
    d = load_json(os.path.join(RAW, "danbooru", f"{ym}.json"), {})
    cps = d.get("copyright", {}).get(c, {})
    cps = [k for k in sorted(cps, key=lambda k: -cps[k]) if k != "original"]
    if not cps:
        return ""
    cp = cps[0]
    w = load_json(WORKS, {})
    if cp not in w:
        names = danbooru_wiki(cp)[0]
        zh = zh_candidates(names, 1)
        w[cp] = zh[0] if zh else ""
        save_json(WORKS, w)
    return w[cp]


def month_ts(ym):
    import calendar
    y, m = map(int, ym.split("-"))
    a = calendar.timegm((y, m, 1, 0, 0, 0)) - 8 * 3600
    b = calendar.timegm((y + (m == 12), m % 12 + 1, 1, 0, 0, 0)) - 8 * 3600 - 1
    return a, b


def collect(c, ym):
    if grp == "en":
        return {"gelbooru": cs.gelbooru_count(c, ym),
                "safebooru": cs.safebooru_count(c, ym)}
    w = chosen(c, ym)
    if w == "WAIT":
        return "WAIT"
    if not w:
        return {}
    if grp == "jp":  # nico + dlsite moved to the jpb helper (different hosts, runs in parallel)
        return {"pixiv": cs.pixiv_count(w, ym),
                "pixiv_novel": cs.pixiv_novel_count(w, ym)}
    if grp == "jpb":
        return {"nico": cs.nico_count(w, ym), "dlsite": cs.dlsite_count(w, ym)}
    if grp == "cnb":
        return {"pixiv_zh": cs.pixiv_count(w, ym)}
    work = work_zh(c, ym) if grp == "cn" else ""
    q = f"{w} {work}" if work else w
    if grp == "kr":
        return {"pixiv_kr": cs.pixiv_count(w, ym), "kr_tag": w}
    n, sat = bili.month(q, ym)  # pixiv_zh moved to the cnb helper
    return {"bilibili": n, "bili_sat": sat, "bili_query": q}


res = load_json(OUT, {})
todo = list(reversed(months()))
while todo:
    progressed = False
    for ym in list(todo):
        top = top_base(ym)
        if top is None:
            continue
        r = res.setdefault(ym, {})
        base_row = load_json(os.path.join(RAW, f"cross_{BASE}_top{N}.json"), {}).get(ym, {}) if SUB else {}
        need = {"jpb": "nico", "cnb": "pixiv_zh"}.get(grp)
        waiting = False
        for c in top:
            if c in r or (need and need in base_row.get(c, {})):
                continue
            try:
                v = collect(c, ym)
            except Exception as e:
                print(f"  {ym} {c} error {e!r}", flush=True)
                continue
            if v == "WAIT":
                waiting = True
                continue
            r[c] = v
            save_json(OUT, res)
        if waiting:
            continue
        todo.remove(ym)
        progressed = True
        print(f"{grp} {ym} done ({len(todo)} left)", flush=True)
    if not progressed:
        time.sleep(120)
print(f"{grp} all done")
