"""Pixiv-native monthly character ranking, independent of Danbooru popularity.

Source: Pixiv daily ranking (data/raw/pixiv_ranking/YYYY-MM.json, ~90 works per day with tags).
A character is counted once per ranked work whose tags contain one of its names.
Names come from the full Danbooru character dictionary (danbooru_char_names_all.json,
every character wiki with other names) — used only to recognise tags, not to pick candidates.

Outputs:
  data/raw/pixiv_native.json            {month: [[tag, works, days, best_rank], ...]}, unmatched tags
  data/csv/pixiv-native-monthly-ranks.csv
  data/csv/pixiv-native-unmatched-tags.csv   frequent ranking tags we could not map (for review)
"""
import collections
import csv
import glob
import os
import re

from common import RAW, load_json, save_json

CSV = os.path.join(os.path.dirname(RAW), "csv")
names = load_json(os.path.join(RAW, "danbooru_char_names_all.json"), {}).get("names", {})
extra = load_json(os.path.join(RAW, "names_jp.json"), {})
for t, v in extra.items():
    names.setdefault(t, [])
    names[t] = list(dict.fromkeys(names[t] + v))

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
alias = collections.defaultdict(set)
for tag, ns in names.items():
    for n in ns:
        n = n.strip()
        # Pixiv tags are Japanese; keep JP-script names of 2+ chars, skip generic year/event tags
        if len(n) < 2 or not JP.search(n) or re.search(r"\d{4}|誕生祭|users入り", n):
            continue
        alias[n].add(tag)
amap = {n: next(iter(ts)) for n, ts in alias.items() if len(ts) == 1}
print(len(names), "characters,", len(amap), "unambiguous JP aliases")

GENERIC = set("オリジナル 女の子 男の子 創作 落書き 漫画 イラスト 風景 少女 制服 水着 メイド 獣耳".split())
out, unmatched_rows, rows = {}, [], []
alias_use = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(os.path.join(RAW, "pixiv_ranking", "*.json"))):
    m = os.path.basename(f)[:7]
    d = load_json(f, {})
    works = collections.Counter()
    days = collections.defaultdict(set)
    best = {}
    um = collections.Counter()
    for day, items in d.items():
        if not day.isdigit():
            continue
        if day.startswith("_"):
            continue
        for it in items:
            rank, _id, tags = it[0], it[1], it[2]
            hit = set()
            for t in tags:
                c = amap.get(t)
                if c:
                    hit.add(c)
                    alias_use[c][t] += 1
                elif t not in GENERIC and "users入り" not in t:
                    um[t] += 1
            for c in hit:
                works[c] += 1
                days[c].add(day)
                best[c] = min(best.get(c, 999), rank)
    ranked = sorted(works, key=lambda c: (-works[c], best[c]))
    out[m] = [[c, works[c], len(days[c]), best[c]] for c in ranked]
    for i, c in enumerate(ranked, 1):
        rows.append([m, i, c, works[c], len(days[c]), best[c]])
    for t, n in um.most_common(30):
        unmatched_rows.append([m, t, n])

save_json(os.path.join(RAW, "pixiv_native.json"), out)
save_json(os.path.join(RAW, "pixiv_native_alias.json"), {c: a.most_common(1)[0][0] for c, a in alias_use.items()})
with open(os.path.join(CSV, "pixiv-native-monthly-ranks.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["month", "rank", "character", "ranked_works", "days_in_ranking", "best_daily_rank"])
    w.writerows(rows)
with open(os.path.join(CSV, "pixiv-native-unmatched-tags.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["month", "tag", "ranked_works"])
    w.writerows(unmatched_rows)
print("months", len(out), "rows", len(rows))
