"""Checks after collection (spec 5-2). Input: data/standard/<site>.csv (+ raw logs). Output: data/analysis/qa/<site>.md

 - months present / missing / flagged as outage, months with very low totals (< 25% of the site median)
 - duplicated rows, non-positive counts, ranks not 1..n
 - top 50 per year (names, work, items) for a human check of name mistakes
 - unmatched top tags (where the builder wrote them)
 - collection log summary: runs, requests, blocks
 - re-fetch check: if data/logs/<site>_recheck.json exists ({key: [old, new]}), share of exact matches
usage: python qa.py [site ...]
"""
import collections
import csv
import glob
import json
import os
import statistics
import sys

from common import RAW, load_json, months

ROOT = os.path.dirname(RAW)
STD = os.path.join(ROOT, "standard")
OUT = os.path.join(ROOT, "analysis", "qa")
os.makedirs(OUT, exist_ok=True)
LOGNAME = {"pixiv_ranking": "pixiv_ranking", "nico": "nico", "reddit": "reddit", "ehentai": "ehentai",
           "dcinside": "dcinside", "fourchan_a": "fourchan_a", "fourchan_v": "fourchan_v", "fourchan_vg": "fourchan_vg"}


def run(site):
    rows = list(csv.DictReader(open(os.path.join(STD, f"{site}.csv"), encoding="utf-8")))
    by_m = collections.defaultdict(list)
    for r in rows:
        by_m[r["month"]].append(r)
    L = [f"# QA: {site}", ""]
    have = sorted(by_m)
    miss = [m for m in months() if m not in by_m and m >= (have[0] if have else "9999")]
    tot = {m: sum(int(r["items"]) for r in rs) for m, rs in by_m.items()}
    med = statistics.median(tot.values()) if tot else 0
    low = [m for m, t in sorted(tot.items()) if t < 0.25 * med]
    flagged = sorted({r["month"] for r in rows if "gap" in (r["flags"] or "")})
    L += [f"- months: {len(have)} ({have[0] if have else '-'} .. {have[-1] if have else '-'})",
          f"- missing months after the first: {miss or 'none'}",
          f"- outage-flagged months: {flagged or 'none'}",
          f"- very low months (< 25% of median {med:.0f}): {low or 'none'}"]
    dup = sum(n - 1 for n in collections.Counter((r["subsource"], r["month"], r["character"]) for r in rows).values() if n > 1)
    bad = sum(1 for r in rows if int(r["items"]) <= 0)
    rank_err = 0
    for (sub, m), rs in collections.Counter((r["subsource"], r["month"]) for r in rows).items():
        ranks = sorted(int(r["rank"]) for r in rows if r["subsource"] == sub and r["month"] == m) if rank_err < 3 else None
        if ranks and ranks != list(range(1, len(ranks) + 1)):
            rank_err += 1
    L += [f"- duplicated rows: {dup}", f"- rows with items <= 0: {bad}", f"- month groups with broken ranks: {rank_err}", ""]
    log = load_json(os.path.join(ROOT, "logs", f"{LOGNAME.get(site, site)}.json"), None)
    if log:
        blocks = [e for e in log["events"] if e["kind"] == "block"]
        L += ["## Collection log",
              f"- runs: {len(log['runs'])}, requests: {sum(r.get('requests', 0) for r in log['runs'])}, "
              f"blocks: {len(blocks)}, other events: {len(log['events']) - len(blocks)}", ""]
    rc = load_json(os.path.join(ROOT, "logs", f"{site}_recheck.json"), None)
    if rc:
        same = sum(1 for a, b in rc.values() if a == b)
        L += ["## Re-fetch check", f"- {same}/{len(rc)} identical ({same / len(rc):.1%})", ""]
    L += ["## Top 50 per year (sum of monthly items) - check names", ""]
    yr = collections.defaultdict(collections.Counter)
    meta = {}
    for r in rows:
        yr[r["month"][:4]][r["character"]] += int(r["items"])
        meta[r["character"]] = (r["name_en"] or r["name_ko"], r["ip"])
    for y in sorted(yr):
        L.append(f"### {y}")
        L.append(", ".join(f"{meta[c][0]} ({meta[c][1] or '?'}) {n}" for c, n in yr[y].most_common(50)))
        L.append("")
    um = os.path.join(STD, "_unmatched", f"{site}.csv")
    if os.path.exists(um):
        top = list(csv.reader(open(um, encoding="utf-8")))[1:41]
        L += ["## Unmatched top tags", ", ".join(f"{t} {n}" for t, n in top), ""]
    with open(os.path.join(OUT, f"{site}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print(site, "months", len(have), "missing", len(miss), "low", len(low), "dup", dup, "bad", bad, "rank_err", rank_err)


if __name__ == "__main__":
    for s in sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(STD, "*.csv")))]:
        run(s)
