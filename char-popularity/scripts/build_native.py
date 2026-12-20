"""Source-native monthly character rankings for Niconico and Reddit (independent of Danbooru).

The full Danbooru character dictionary is used only to recognise names, never to pick candidates.
  Niconico: month's top-N videos by views; a character counts once per video whose tags contain its JP name.
  Reddit:   all posts in r/awwnime, r/AnimeART, r/Animewallpaper; a character counts once per post
            whose title contains its English name (n-gram lookup, unambiguous names only).
Outputs: data/raw/{nico,reddit}_native_rank.json {month: [[tag, items, score]]}
         data/csv/{nico,reddit}-native-monthly-ranks.csv
"""
import collections
import csv
import glob
import os
import re

from common import RAW, load_json, save_json

CSV = os.path.join(os.path.dirname(RAW), "csv")
# v2 (2026-12-20): name recognition moved to namematch.py (costume variants merged; shared names resolved)
from namematch import JPMAP, en_hits  # noqa: E402


def write(name, out):
    save_json(os.path.join(RAW, f"{name}_native_rank.json"), out)
    with open(os.path.join(CSV, f"{name}-native-monthly-ranks.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "rank", "character", "items", "score"])
        for m in sorted(out):
            for i, (c, n, s) in enumerate(out[m], 1):
                w.writerow([m, i, c, n, s])
    print(name, len(out), "months,", sum(len(v) for v in out.values()), "rows")


# Niconico
_v2 = os.path.join(RAW, "nico_native_v2.json")
nico = load_json(_v2 if os.path.exists(_v2) else os.path.join(RAW, "nico_native.json"), {})
out = {}
for m, rows in nico.items():
    cnt, views = collections.Counter(), collections.Counter()
    for row in rows:
        v, tags = row[1], (row[5] if len(row) > 5 else row[4])
        for c in {JPMAP[t] for t in tags if t in JPMAP}:
            cnt[c] += 1
            views[c] += v or 0
    out[m] = [[c, cnt[c], views[c]] for c in sorted(cnt, key=lambda c: (-cnt[c], -views[c]))]
write("nico", out)

# Reddit
cnt = collections.defaultdict(collections.Counter)
score = collections.defaultdict(collections.Counter)
for f in glob.glob(os.path.join(RAW, "reddit_native", "*.json")):
    for m, rows in load_json(f, {}).items():
        for row in rows:
            title, s = row[0], row[1]
            for c in en_hits(title):
                cnt[m][c] += 1
                score[m][c] += s or 0
out = {m: [[c, cnt[m][c], score[m][c]] for c in sorted(cnt[m], key=lambda c: (-cnt[m][c], -score[m][c]))]
       for m in cnt}
write("reddit", out)
