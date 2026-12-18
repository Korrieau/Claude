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
names = load_json(os.path.join(RAW, "danbooru_char_names_all.json"), {}).get("names", {})
for t, v in load_json(os.path.join(RAW, "names_jp.json"), {}).items():
    names[t] = list(dict.fromkeys(names.get(t, []) + v))

WORD0 = re.compile(r"[a-z0-9'\-]+")
_cp = load_json(os.path.join(RAW, "danbooru_copyright_parents.json"), {})
COPY_PRE = {c.replace("_", " ").lower() for k, v in _cp.items() for c in [k, *v]}
QUAL = {}

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
jp = collections.defaultdict(set)
en = collections.defaultdict(set)
for tag, ns in names.items():
    for n in ns:
        n = n.strip()
        if len(n) >= 2 and JP.search(n) and not re.search(r"\d{4}|誕生祭|users入り", n):
            jp[n].add(tag)
    base = re.sub(r"_\([^)]*\)$", "", tag).replace("_", " ").strip().lower()
    if re.fullmatch(r"[a-z0-9' .\-]+", base) and (" " in base or len(base) >= 4) and base not in COPY_PRE:
        en[base].add(tag)
        q = re.search(r"_\(([^)]*)\)$", tag)
        QUAL[tag] = (set(WORD0.findall(q.group(1).replace("_", " ").lower())) - {"series", "game", "the", "no", "no", "to", "of", "wa"} - set(base.split())) if q else set()
JPMAP = {n: next(iter(t)) for n, t in jp.items() if len(t) == 1}
cp = load_json(os.path.join(RAW, "danbooru_copyright_parents.json"), {})
COPY = {re.sub(r"[^a-z0-9' ]", " ", c.replace("_", " ").lower()).strip() for k, v in cp.items() for c in [k, *v]}
COPY = {c for c in COPY if c}
ENMAP = {n: next(iter(t)) for n, t in en.items() if len(t) == 1}
# drop English names that are ordinary words/titles
for w in ["original", "girl", "boy", "maid", "witch", "angel", "demon", "princess", "nurse", "student"]:
    ENMAP.pop(w, None)
WORD = re.compile(r"[a-z0-9'\-]+")


COPYW = sorted(COPY, key=len, reverse=True)


def en_hits(title):
    t = title.lower()
    ctx = set(WORD.findall(t))
    body = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", t)          # character names sit outside [Series]
    body = " " + re.sub(r"[^a-z0-9'\- ]", " ", body) + " "
    w = WORD.findall(body)
    hit, used = set(), set()
    for k in range(4, 0, -1):
        for i in range(len(w) - k + 1):
            if any(j in used for j in range(i, i + k)):
                continue
            ph = " ".join(w[i:i + k])
            if ph in COPY:
                used.update(range(i, i + k))
                continue
            c = ENMAP.get(ph)
            if not c:
                continue
            q = QUAL.get(c, set())
            if q and not (q & ctx):          # qualified name: its series must be named in the title
                continue
            if k == 1 and not q and len(ph) < 6:
                continue
            hit.add(c)
            used.update(range(i, i + k))
    return hit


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
nico = load_json(os.path.join(RAW, "nico_native.json"), {})
out = {}
for m, rows in nico.items():
    cnt, views = collections.Counter(), collections.Counter()
    for _id, v, _c, _ml, tags in rows:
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
        for title, s in rows:
            for c in en_hits(title):
                cnt[m][c] += 1
                score[m][c] += s or 0
out = {m: [[c, cnt[m][c], score[m][c]] for c in sorted(cnt[m], key=lambda c: (-cnt[m][c], -score[m][c]))]
       for m in cnt}
write("reddit", out)
