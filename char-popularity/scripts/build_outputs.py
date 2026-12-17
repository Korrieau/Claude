"""Build all CSV outputs + dashboard data from raw checkpoints.

Bands are Danbooru monthly ranks (1-50 / 51-200 / 201-1000) among base
characters (costume/variant tags excluded). Other sources are ranked inside
the tracked set they were collected for (top-50 union, top-200 for Trends).
"""
import bisect
import collections
import csv
import glob
import json
import math
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import CSV, RAW, load_json, months

ROOT = os.path.dirname(RAW)
os.makedirs(CSV, exist_ok=True)
M = months()
MI = {m: i for i, m in enumerate(M)}
BANDS = [("1-50", 1, 50), ("51-200", 51, 200), ("201-1000", 201, 1000), ("1-1000", 1, 1000)]
EARLY = "2015-05"  # entries up to here may be characters that were already popular before 2014-12

impl = load_json(os.path.join(RAW, "danbooru_implications.json"), {})
parents = load_json(os.path.join(RAW, "danbooru_copyright_parents.json"), {})
meta = load_json(os.path.join(ROOT, "ip_meta.json"), {})
for r in csv.DictReader(open(os.path.join(ROOT, "ip_meta_extra.tsv"), encoding="utf-8"), delimiter="\t"):
    meta.setdefault(r["ip"], {"media": r["media"], "country": r["country"]})


def root(cp, seen=()):
    ps = [p for p in parents.get(cp, []) if p not in seen]
    return root(ps[0], seen + (cp,)) if ps else cp


def write(name, header, rows):
    with open(os.path.join(CSV, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows", flush=True)


# ---------------------------------------------------------------- Danbooru
dan = {}          # month -> [(tag, total, safe, adult)] sorted, top 1000
posts = {}
cps = collections.defaultdict(collections.Counter)
for m in M:
    d = load_json(os.path.join(RAW, "danbooru", f"{m}.json"), None)
    if not d or not d.get("done"):
        continue
    posts[m] = d["posts"]
    tags = (set(d["safe"]) | set(d["adult"])) - set(impl)
    rows = sorted(((c, d["safe"].get(c, 0) + d["adult"].get(c, 0), d["safe"].get(c, 0), d["adult"].get(c, 0))
                   for c in tags), key=lambda x: (-x[1], x[0]))[:1000]
    dan[m] = rows
    for c, *_ in rows:
        for cp, n in d["copyright"].get(c, {}).items():
            cps[c][cp] += n
DM = [m for m in M if m in dan]
print("danbooru months", len(DM))

copyright = {}
for c, cnt in cps.items():
    lst = [k for k, _ in cnt.most_common() if k != "original"]
    copyright[c] = lst[0] if lst else ("original" if cnt else "")
ip = {c: (root(cp) if cp else "") for c, cp in copyright.items()}

rank = collections.defaultdict(dict)  # tag -> month -> rank
for m in DM:
    for r, (c, *_x) in enumerate(dan[m], 1):
        rank[c][m] = r

write("danbooru-monthly-ranks.csv",
      ["month", "rank", "tag", "posts", "posts_safe", "posts_adult", "adult_share", "share_of_month", "copyright", "ip"],
      [[m, r, c, n, s, a, round(a / n, 3) if n else "", round(n / posts[m], 5), copyright.get(c, ""), ip.get(c, "")]
       for m in DM for r, (c, n, s, a) in enumerate(dan[m], 1)])

# ---------------------------------------------------------------- other sources (character level)
names = {g: load_json(os.path.join(RAW, f"chosen_{g}.json"), {}) for g in ("jp", "cn", "kr")}
src = collections.defaultdict(lambda: collections.defaultdict(dict))  # source -> month -> tag -> value
for g, fields in (("jp", ["pixiv", "pixiv_novel", "nico", "dlsite"]), ("jpb", ["nico", "dlsite"]),
                  ("cn", ["bilibili", "pixiv_zh"]), ("cnb", ["pixiv_zh"]), ("kr", ["pixiv_kr"])):
    for m, row in load_json(os.path.join(RAW, f"cross_{g}_top50.json"), {}).items():
        for c, v in row.items():
            for f in fields:
                if isinstance(v.get(f), (int, float)):
                    src[f][m][c] = v[f]
# Pixiv daily ranking, read on its own terms: every character Pixiv's ranking shows,
# recognised with the full Danbooru name dictionary (not limited to Danbooru-popular characters).
for m, lst in load_json(os.path.join(RAW, "pixiv_native.json"), {}).items():
    src["pixiv_ranking"][m] = {c: w for c, w, _, _ in lst}
# Pixiv search counts for Pixiv's own top characters (candidates from the Pixiv ranking)
for m, d in load_json(os.path.join(RAW, "pixiv_native_counts.json"), {}).items():
    src["pixiv_own"][m] = {c: v for c, v in d.items() if isinstance(v, (int, float))}
# Reddit title mentions inside the IP subreddit
rchars = load_json(os.path.join(RAW, "reddit_chars.json"), {})
for c, v in rchars.items():
    st = load_json(os.path.join(RAW, "reddit", f"char_{c}.json"), None)
    if st:
        for m, n in st["monthly"].items():
            src["reddit_mention"][m][c] = n


# Google Trends ladders -> one scale per (geo, property)
def trends_scaled(path):
    st = load_json(path, {"batches": []})
    out = collections.defaultdict(dict)
    factor, prev = 1.0, None
    for b in st["batches"]:
        tot = {t: sum(v[i] for v in b["series"].values()) for i, t in enumerate(b["tags"])}
        a = b.get("anchor")
        if a and prev is not None:
            factor = factor * prev[a] / tot[a] if tot.get(a) and prev.get(a) and factor else None
        if factor:
            for ym, vals in b["series"].items():
                for i, t in enumerate(b["tags"]):
                    if t != a or prev is None:
                        out[ym][t] = vals[i] * factor
        prev = {t: s * 1.0 for t, s in tot.items()}
    return out


for f in glob.glob(os.path.join(RAW, "trends", "*.json")):
    key = "trends_" + os.path.basename(f)[:-5].lower()
    for ym, row in trends_scaled(f).items():
        src[key][ym].update(row)

SOURCES = sorted(src)
long_rows = []
srank = collections.defaultdict(lambda: collections.defaultdict(dict))  # source -> tag -> month -> rank
for s in SOURCES:
    for m in sorted(src[s]):
        if m not in MI:
            continue
        vals = sorted(src[s][m].items(), key=lambda x: (-x[1], x[0]))
        for r, (c, v) in enumerate(vals, 1):
            srank[s][c][m] = r
            long_rows.append([m, s, c, round(v, 2), r, len(vals)])
write("source-monthly-values.csv", ["month", "source", "tag", "value", "rank_in_tracked_set", "tracked_n"], long_rows)

# ---------------------------------------------------------------- combined rank (tracked set, equal weights per user decision)
WEIGHTS = {k: 1 for k in ("danbooru", "pixiv", "trends", "reddit_mention", "bilibili", "pixiv_ranking", "pixiv_novel")}
trend_keys = [s for s in SOURCES if s.startswith("trends_")]
tracked = set(c for s in ("pixiv", "bilibili") for m in src[s] for c in src[s][m])
comb_rows = []
comb_rank = collections.defaultdict(dict)
for m in DM:
    pct = collections.defaultdict(dict)  # tag -> source -> percentile (0 best)
    cand = [c for c in tracked if m in rank[c] or any(m in srank[s].get(c, {}) for s in WEIGHTS)]
    if not cand:
        continue

    def add(name, getval):
        vals = {c: getval(c) for c in cand}
        vals = {c: v for c, v in vals.items() if v is not None}
        order = sorted(vals, key=lambda c: -vals[c])
        for i, c in enumerate(order):
            pct[c][name] = i / max(len(order) - 1, 1)
    dm = {c: n for c, n, *_ in dan[m]}
    add("danbooru", lambda c: dm.get(c, 0))
    for s in ("pixiv", "reddit_mention", "bilibili", "pixiv_ranking", "pixiv_novel"):
        if src[s].get(m):
            add(s, lambda c, s=s: src[s][m].get(c))
    tk = [k for k in trend_keys if src[k].get(m)]
    if tk:
        def tval(c):
            xs = [srank[k][c][m] for k in tk if m in srank[k].get(c, {})]
            return -statistics.mean(xs) if xs else None
        add("trends", tval)
    score = {}
    for c in cand:
        ws = {k: WEIGHTS[k] for k in pct[c]}
        if sum(ws.values()) >= 30:
            score[c] = sum(WEIGHTS[k] * pct[c][k] for k in ws) / sum(ws.values())
    for r, c in enumerate(sorted(score, key=lambda c: score[c]), 1):
        comb_rank[c][m] = r
        comb_rows.append([m, r, c, round(score[c], 4), "|".join(sorted(pct[c]))])
write("combined-monthly-ranks.csv", ["month", "combined_rank", "tag", "score_0best", "sources_used"], comb_rows)


# ---------------------------------------------------------------- tenure / spells
def spells(ms, gap=0):
    """list of (start_idx, length_in_months_present, end_idx) with gaps <= gap merged"""
    idx = sorted(MI[m] for m in ms)
    out = []
    for i in idx:
        if out and i - out[-1][2] - 1 <= gap:
            s, n, e = out[-1]
            out[-1] = (s, n + 1, i)
        else:
            out.append((i, 1, i))
    return out


last_i = MI[DM[-1]] if DM else 0
summary = []
cohort = collections.defaultdict(list)  # (band, gap, entry_year) -> [(first_spell_len, censored, total_months)]
for c, rk in rank.items():
    for band, lo, hi in BANDS:
        ms = [m for m, r in rk.items() if lo <= r <= hi]
        if not ms:
            continue
        for gap in (0, 1):
            sp = spells(ms, gap)
            first = sp[0]
            span = first[2] - first[0] + 1
            cens = first[2] >= last_i - gap
            ey = M[first[0]][:4] if M[first[0]] > EARLY else "pre-2015-06"
            cohort[(band, gap, ey)].append((span, cens, len(ms)))
            if gap == 0:
                summary.append([c, band, M[first[0]], max(ms), min(rk[m] for m in ms), len(ms), max(s[2] - s[0] + 1 for s in sp),
                                len(sp), int(cens), copyright.get(c, ""), ip.get(c, "")])
write("character-tenure.csv",
      ["tag", "band", "first_entry", "last_seen", "best_rank_in_band", "months_in_band", "longest_streak",
       "n_spells", "still_in_at_end", "copyright", "ip"], summary)


# Kaplan-Meier on the first spell: S(k) = P(spell lasts >= k months)
def km(items, horizon=144):
    out, s = [], 1.0
    for k in range(1, horizon + 1):
        n = sum(1 for L, cen, _ in items if L >= k)
        if n == 0:
            break
        out.append((k, round(s, 4), n))
        d = sum(1 for L, cen, _ in items if L == k and not cen)
        s *= 1 - d / n
    return out


surv_rows, coh_rows = [], []
for (band, gap, ey), items in sorted(cohort.items()):
    for k, s, n in km(items):
        if k in (1, 2, 3, 6, 12, 24, 36, 48, 60, 84, 120) or k % 6 == 0:
            surv_rows.append([band, gap, ey, k, s, n])
    tot = [t for _, _, t in items]
    coh_rows.append([band, gap, ey, len(items),
                     sum(1 for L, cen, _ in items if L <= 2 and not cen),
                     sum(1 for L, cen, _ in items if L >= 12),
                     sum(1 for t in tot if t >= 12),
                     sum(1 for L, c_, _ in items if c_),
                     round(statistics.median(tot), 1), round(statistics.mean(tot), 1)])
write("survival-by-entry-year.csv", ["band", "gap_allowed", "entry_year", "months_since_entry", "survival", "at_risk"], surv_rows)
write("entry-cohorts.csv", ["band", "gap_allowed", "entry_year", "entered", "first_spell_le2_ended", "first_spell_ge12",
                            "total_months_ge12", "still_in_at_end", "median_total_months", "mean_total_months"], coh_rows)

# ---------------------------------------------------------------- monthly flow
flow = []
for band, lo, hi in BANDS:
    seen, prev = set(), set()
    cum = collections.Counter()
    for m in DM:
        cur = {c for r, (c, *_x) in enumerate(dan[m], 1) if lo <= r <= hi}
        new = cur - seen
        ret = (cur - prev) - new
        ext = prev - cur
        ten = collections.Counter()
        for c in cur:
            y = cum[c] // 12  # completed years in band before this month
            ten["0y" if y == 0 else "1y" if y == 1 else "2-4y" if y < 5 else "5y+"] += 1
        flow.append([m, band, len(cur), len(new), len(ret), len(ext), ten["0y"], ten["1y"], ten["2-4y"], ten["5y+"]])
        for c in cur:
            cum[c] += 1
        seen |= cur
        prev = cur
write("monthly-flow.csv", ["month", "band", "in_band", "new_first_time", "returning", "exited",
                           "tenure_lt1y", "tenure_1y", "tenure_2_4y", "tenure_5y_plus"], flow)

# ---------------------------------------------------------------- IP-level series
ip_rows = []
ipsum = collections.defaultdict(collections.Counter)
for m in DM:
    for c, n, *_ in dan[m]:
        ipsum[m][ip.get(c, "")] += n
for m in DM:
    for k, n in ipsum[m].items():
        ip_rows.append([m, "danbooru_top1000_posts", k, n])
gal = load_json(os.path.join(RAW, "dc_galleries.json"), {})
for k, lst in gal.items():
    for g in lst:
        st = load_json(os.path.join(RAW, "dc", f"{g[1]}.json"), None)
        if st and st.get("monthly"):
            for m, n in st["monthly"].items():
                ip_rows.append([m, "dc_gallery_posts", k, n])
for k, lst in load_json(os.path.join(RAW, "reddit_subs.json"), {}).items():
    for s in lst[:1]:
        st = load_json(os.path.join(RAW, "reddit", f"sub_{s}.json"), None)
        if st:
            for m, n in st["monthly"].items():
                ip_rows.append([m, "reddit_sub_posts", k, n])
write("ip-monthly.csv", ["month", "source", "ip", "value"], ip_rows)

# ---------------------------------------------------------------- character master
kw = {r["tag"]: r for r in csv.DictReader(open(os.path.join(ROOT, "trends_keywords.tsv"), encoding="utf-8"), delimiter="\t")}
ani = load_json(os.path.join(RAW, "anilist.json"), {})
write("anilist-favourites.csv", ["tag", "anilist_id", "favourites", "media"],
      [[t, v.get("anilist_id", ""), v.get("anilist_fav", ""), v.get("anilist_media", "")] for t, v in ani.items()])
mrows = []
for c, rk in rank.items():
    i = ip.get(c, "")
    mt = meta.get(i, {})
    ms = sorted(rk)
    mrows.append([c, re.sub(r"_\(.*\)$", "", c).replace("_", " ").title(), copyright.get(c, ""), i,
                  mt.get("media", "unknown"), mt.get("country", "unknown"),
                  ms[0], min(rk.values()), len(ms), sum(1 for r in rk.values() if r <= 200),
                  sum(1 for r in rk.values() if r <= 50),
                  names["jp"].get(c, "") if isinstance(names["jp"].get(c, ""), str) else "",
                  kw.get(c, {}).get("ko", "") or (names["kr"].get(c, "") if isinstance(names["kr"].get(c), str) else ""),
                  kw.get(c, {}).get("zh_tw", "") or (names["cn"].get(c, "") if isinstance(names["cn"].get(c), str) else ""),
                  int(c in tracked), int(c in kw), int(c in rchars), ani.get(c, {}).get("anilist_fav", "")])
write("character-master.csv", ["tag", "name_en", "copyright", "ip", "media", "ip_country", "first_top1000",
                               "best_rank", "months_top1000", "months_top200", "months_top50", "name_ja", "name_ko",
                               "name_zh", "in_crosscheck_set", "in_trends_set", "in_reddit_set", "anilist_favourites"], mrows)
