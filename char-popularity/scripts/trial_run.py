"""Trial: one month, top-N Danbooru characters -> all other sources.
Writes data/raw/trial/{ym}-*.json and prints a quality report.
usage: python trial_run.py 2024-01 200
"""
import json
import os
import sys
import time

from build_mapping import build
from common import RAW, load_json, save_json
import count_sources as cs

ym, N = sys.argv[1], int(sys.argv[2])
T = os.path.join(RAW, "trial")
os.makedirs(T, exist_ok=True)

d = load_json(os.path.join(RAW, "danbooru", f"{ym}.json"), None)
tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0)
       for c in set(d["safe"]) | set(d["adult"])}
top = sorted(tot, key=lambda c: -tot[c])[:N]
print(f"danbooru {ym}: {d['posts']} posts, {len(tot)} chars; "
      f"#1 {top[0]}={tot[top[0]]}, #{N} {top[-1]}={tot[top[-1]]}, "
      f"#1000 count={sorted(tot.values(), reverse=True)[999]}")

t0 = time.time()
mp = build(top, os.path.join(T, "mapping.json"))
print(f"mapping done {time.time()-t0:.0f}s")

counts_path = os.path.join(T, f"{ym}-counts.json")
res = load_json(counts_path, {})
from build_mapping import ja_candidates


def pixiv_best(c, m):
    """Pick the Japanese candidate with the most Pixiv posts as the Pixiv tag."""
    cands = ja_candidates(m["other_names"])
    if not cands:
        return None
    got = {n: cs.pixiv_count(n, ym) or 0 for n in cands}
    best = max(got, key=got.get)
    m["pixiv_tag"] = best
    m["pixiv_alts"] = got
    return got[best]


steps = [
    ("safebooru", lambda c, m: cs.safebooru_count(c, ym)),
    ("gelbooru", lambda c, m: cs.gelbooru_count(c, ym)),
    ("gelbooru_adult", lambda c, m: cs.gelbooru_count(c, ym, "-rating:general -rating:sensitive")),
    ("pixiv", pixiv_best),
    ("nico", lambda c, m: cs.nico_count(m.get("pixiv_tag") or m["name_ja"], ym) if (m.get("pixiv_tag") or m["name_ja"]) else None),
]
for name, fn in steps:
    t0 = time.time()
    r = res.setdefault(name, {})
    for i, c in enumerate(top):
        if c in r:
            continue
        try:
            r[c] = fn(c, mp[c])
        except Exception as e:
            print(f"  {name} {c} error {e!r}")
            r[c] = None
        if i % 20 == 0:
            save_json(counts_path, res)
    save_json(counts_path, res)
    save_json(os.path.join(T, "mapping.json"), mp)
    print(f"{name} done {time.time()-t0:.0f}s")

from build_mapping import add_wiki
t0 = time.time()
mp = add_wiki(mp, os.path.join(T, "mapping.json"))
print(f"wiki mapping done {time.time()-t0:.0f}s")
# wiki: full monthly series for mapped pages (all months at once)
wv = res.setdefault("wiki", {})
t0 = time.time()
for c in top:
    if c in wv:
        continue
    wv[c] = {l: cs.wiki_views(l, mp[c][f"wiki_{l}"]) if mp[c][f"wiki_{l}"] else {}
             for l in ("ja", "en", "ko", "zh")}
save_json(counts_path, res)
print(f"wiki done {time.time()-t0:.0f}s")
