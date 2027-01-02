"""Additional analyses around the hypothesis (Danbooru ranks unless noted).

G. Who settles: entrants and long-stayers (fixed 24-month follow-up) by media and IP country
H. IP diversity: distinct IPs in the top band per month; share of band held by the top 3 IPs
I. Timing: entry month-of-year (anime seasons / events), chi-square vs uniform
J. Decay speed: months from peak until posts fall below 50% of peak, by peak year and media
K. Concentration: top-10 share of top-1000 posts, Gini of top-1000 posts
L. Comebacks: re-entries to the band after >= 6 months away
M. Adult share of band posts per year
N. Source agreement: Spearman correlation Danbooru vs other sources in the tracked set, by year
out: data/csv/extra-*.csv, data/raw/extra.json
"""
import collections
import csv
import os
import statistics
import sys

from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import build_outputs as bo  # noqa: E402
from common import CSV, RAW, save_json  # noqa: E402

M, MI, DM = bo.M, bo.MI, bo.DM
have = sorted(MI[m] for m in DM)
first, last = have[0], have[-1]
W, LONG = 24, 12
meta = bo.meta
media = lambda c: meta.get(bo.ip.get(c, ""), {}).get("media", "unknown")  # noqa: E731
country = lambda c: meta.get(bo.ip.get(c, ""), {}).get("country", "unknown")  # noqa: E731
rank = {c: {MI[m]: r for m, r in d.items()} for c, d in bo.rank.items()}
posts = {MI[m]: {c: n for c, n, *_ in bo.dan[m]} for m in DM}
adult = {MI[m]: {c: a for c, n, s, a in bo.dan[m]} for m in DM}
OUT = {}


def write(name, header, rows):
    with open(os.path.join(CSV, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    OUT[name[:-4]] = {"header": header, "rows": rows}
    print(name, len(rows))


def year_ok(y):
    return all(i in MI.values() and first + 12 <= i and i + W - 1 <= last for i in range(len(M)) if M[i][:4] == y)


# ---------------- G
g = []
for band, lo, hi in (("1-50", 1, 50), ("1-200", 1, 200)):
    cnt = collections.Counter()
    for c, d in rank.items():
        idx = sorted(i for i, r in d.items() if lo <= r <= hi)
        if not idx:
            continue
        e = idx[0]
        y = M[e][:4]
        if not year_ok(y):
            continue
        t = sum(1 for i in idx if i < e + W)
        for dim, val in (("media", media(c)), ("ip_country", country(c))):
            cnt[(y, dim, val, "entrants")] += 1
            cnt[(y, dim, val, "long")] += t >= LONG
    keys = sorted({k[:3] for k in cnt})
    for y, dim, val in keys:
        e, l = cnt[(y, dim, val, "entrants")], cnt[(y, dim, val, "long")]
        g.append([band, y, dim, val, e, l, round(l / e, 3) if e else ""])
write("extra-settlers-by-group.csv", ["band", "entry_year", "dimension", "group", "entrants", "long_stayers", "long_rate"], g)

# ---------------- H, K, M (per month -> yearly mean)
hk = []
for band, lo, hi in (("1-50", 1, 50), ("1-200", 1, 200)):
    per_year = collections.defaultdict(lambda: collections.defaultdict(list))
    for i in have:
        m = M[i]
        rows = bo.dan[m]
        inb = rows[lo - 1:hi]
        ips = collections.Counter(bo.ip.get(c, "") for c, *_ in inb)
        tot_b = sum(n for _, n, *_ in inb)
        y = m[:4]
        per_year[y]["distinct_ips"].append(len(ips))
        per_year[y]["top3_ip_char_share"].append(sum(v for _, v in ips.most_common(3)) / max(len(inb), 1))
        per_year[y]["adult_share_posts"].append(sum(a for _, n, s, a in inb) / tot_b if tot_b else 0)
        if band == "1-50":
            allp = sorted((n for _, n, *_ in rows), reverse=True)
            s = sum(allp)
            per_year[y]["top10_share_of_top1000"].append(sum(allp[:10]) / s if s else 0)
            xs = sorted(allp)
            n = len(xs)
            per_year[y]["gini_top1000"].append((2 * sum((k + 1) * v for k, v in enumerate(xs)) / (n * s) - (n + 1) / n) if s else 0)
            per_year[y]["band_posts_share_of_month"].append(sum(n for _, n, *_ in rows[:50]) / bo.posts[m])
    for y in sorted(per_year):
        if len(per_year[y]["distinct_ips"]) < 12:
            continue
        for k, v in per_year[y].items():
            hk.append([band, y, k, round(statistics.mean(v), 4)])
write("extra-yearly-structure.csv", ["band", "year", "metric", "value"], hk)
# trend tests on the structure metrics
tt = []
for band in ("1-50", "1-200"):
    for k in sorted({r[2] for r in hk if r[0] == band}):
        ser = [(int(r[1]), r[3]) for r in hk if r[0] == band and r[2] == k]
        if len(ser) >= 4:
            lr = stats.linregress([a for a, _ in ser], [b for _, b in ser])
            mean = statistics.mean(b for _, b in ser)
            tt.append([band, k, f"{ser[0][0]}-{ser[-1][0]}", round(mean, 4), round(statistics.stdev(b for _, b in ser) / mean, 3) if mean else "",
                       round(100 * lr.slope / mean, 2) if mean else "", round(lr.pvalue, 4)])
write("extra-structure-trends.csv", ["band", "metric", "years", "mean", "cv", "slope_pct_per_year", "p_trend"], tt)

# ---------------- I. entry month-of-year
ent = collections.Counter()
ent_media = collections.defaultdict(collections.Counter)
for c, d in rank.items():
    idx = sorted(i for i, r in d.items() if r <= 50)
    if idx and idx[0] >= first + 12:
        mo = int(M[idx[0]][5:])
        ent[mo] += 1
        ent_media[media(c)][mo] += 1
obs = [ent[k] for k in range(1, 13)]
p_unif = stats.chisquare(obs).pvalue if sum(obs) else 1
rows = [["all", k, ent[k]] for k in range(1, 13)] + [[md, k, ent_media[md][k]] for md in sorted(ent_media) for k in range(1, 13)]
write("extra-entry-month.csv", ["media", "month_of_year", "entrants_top50"], rows)
OUT["extra-entry-month"]["p_uniform"] = round(p_unif, 5)

# ---------------- J. decay
dec = []
for c, d in rank.items():
    if min(d.values()) > 50:
        continue
    series = {i: posts[i].get(c, 0) for i in have}
    pk = max(series, key=lambda i: series[i])
    pv = series[pk]
    hl = None
    for i in have:
        if i > pk and series[i] < pv / 2:
            hl = i - pk
            break
    if hl is None:
        continue  # never halved within data (still at peak level)
    dec.append([c, M[pk], M[pk][:4], media(c), pv, hl])
write("extra-decay.csv", ["tag", "peak_month", "peak_year", "media", "peak_posts", "months_to_half"], dec)
dsum = []
for key, f in (("year", lambda r: r[2]), ("media", lambda r: r[3])):
    grp = collections.defaultdict(list)
    for r in dec:
        grp[f(r)].append(r[5])
    for k in sorted(grp):
        v = grp[k]
        dsum.append([key, k, len(v), statistics.median(v), round(statistics.mean(v), 2), round(sum(1 for x in v if x <= 1) / len(v), 3)])
write("extra-decay-summary.csv", ["by", "group", "n", "median_months_to_half", "mean", "share_halved_next_month"], dsum)
yrs = sorted({r[2] for r in dec if r[2] > M[first][:4]})
if len(yrs) >= 4:
    rho, p = stats.spearmanr([int(r[2]) for r in dec if r[2] in yrs], [r[5] for r in dec if r[2] in yrs])
    OUT["extra-decay-summary"]["trend"] = {"spearman_rho_year_vs_halflife": round(rho, 3), "p": round(p, 4)}

# ---------------- L. comebacks
cb = collections.Counter()
for band, lo, hi in (("1-50", 1, 50), ("1-200", 1, 200)):
    for c, d in rank.items():
        idx = sorted(i for i, r in d.items() if lo <= r <= hi)
        for a, b in zip(idx, idx[1:]):
            if b - a - 1 >= 6:
                cb[(band, M[b][:4])] += 1
write("extra-comebacks.csv", ["band", "year", "comebacks_after_6m_away"], [[b, y, n] for (b, y), n in sorted(cb.items())])

# ---------------- N. source agreement
agr = []
for s in ("pixiv", "pixiv_novel", "bilibili", "reddit_mention", "pixiv_ranking", "nico", "dlsite"):
    by = collections.defaultdict(list)
    for m, row in bo.src.get(s, {}).items():
        if m not in MI or MI[m] not in posts or len(row) < 10:
            continue
        tags = [c for c in row if c in posts[MI[m]]]
        if len(tags) < 10:
            continue
        r = stats.spearmanr([posts[MI[m]][c] for c in tags], [row[c] for c in tags])[0]
        if r == r:
            by[m[:4]].append(r)
    for y in sorted(by):
        agr.append([s, y, len(by[y]), round(statistics.mean(by[y]), 3)])
write("extra-source-agreement.csv", ["source", "year", "months", "mean_spearman_vs_danbooru"], agr)

save_json(os.path.join(RAW, "extra.json"), OUT)
for r in tt:
    print(*r)
print("entry month p_uniform", round(p_unif, 5), obs)
print([r for r in dsum if r[0] == "media"])
print(OUT["extra-decay-summary"].get("trend"))
