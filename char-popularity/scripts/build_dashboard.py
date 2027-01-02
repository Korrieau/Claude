"""Build dashboard/character-popularity-dashboard.html (data embedded, no external libs)."""
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, load_json, months

ROOT = os.path.dirname(os.path.dirname(RAW))
DATA = os.path.dirname(RAW)
OUT = os.path.join(ROOT, "dashboard", "character-popularity-dashboard.html")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

import build_outputs as bo  # noqa: E402  (recomputes CSVs and exposes tables)

M = months()
import csv
KW = {r["tag"]: r for r in csv.DictReader(open(os.path.join(DATA, "trends_keywords.tsv"), encoding="utf-8"), delimiter="\t")}
idx, chars = {}, []


def cid(tag):
    if tag not in idx:
        i = bo.ip.get(tag, "")
        mt = bo.meta.get(i, {})
        idx[tag] = len(chars)
        ja = bo.names["jp"].get(tag, "")
        ko = KW.get(tag, {}).get("ko", "") or bo.names["kr"].get(tag, "")
        chars.append([tag, re.sub(r"_\(.*\)$", "", tag).replace("_", " ").title(), i,
                      mt.get("media", "unknown"), mt.get("country", "unknown"),
                      ja if isinstance(ja, str) else "", ko if isinstance(ko, str) else ""])
    return idx[tag]


dan = {}
for m in bo.DM:
    rows = bo.dan[m]
    dan[m] = [[cid(c) for c, *_ in rows], [n for _, n, _, _ in rows], [a for _, _, _, a in rows]]
src = {}
for s in bo.SOURCES:
    src[s] = {}
    for m, row in bo.src[s].items():
        if m in bo.MI and row:
            items = sorted(row.items(), key=lambda x: -x[1])
            src[s][m] = [[cid(c) for c, _ in items], [round(v, 2) for _, v in items]]
ipser = collections.defaultdict(lambda: collections.defaultdict(dict))
gal = load_json(os.path.join(RAW, "dc_galleries.json"), {})
for k, lst in gal.items():
    for g in lst:  # several galleries of one IP are summed
        st = load_json(os.path.join(RAW, "dc", f"{g[1]}.json"), None)
        if st and st.get("monthly"):
            for m, n in st["monthly"].items():
                ipser[k]["dc"][m] = ipser[k]["dc"].get(m, 0) + n
comm = []  # [ip, platform, id, label, opened, {month: n}]
for k, lst in gal.items():
    for g in lst:
        st = load_json(os.path.join(RAW, "dc", f"{g[1]}.json"), None)
        if st and st.get("monthly"):
            opened = min(st["samples"].values())[:7] if st.get("samples") else ""
            comm.append([k, "dc", g[1], f"{g[2]} ({g[1]})", opened, {m: round(n) for m, n in st["monthly"].items()}])
for k, lst in load_json(os.path.join(RAW, "reddit_subs.json"), {}).items():
    for s in lst[:1]:
        st = load_json(os.path.join(RAW, "reddit", f"sub_{s}.json"), None)
        if st and st.get("monthly"):
            ipser[k]["reddit"] = st["monthly"]
            nz = sorted(m for m, n in st["monthly"].items() if n)
            comm.append([k, "reddit", s, "r/" + s, (nz[0] if nz else ""), st["monthly"]])
for m in bo.DM:
    for k, n in bo.ipsum[m].items():
        if k:
            ipser[k]["danbooru"][m] = n
ipser = {k: v for k, v in ipser.items() if sum(v.get("danbooru", {}).values()) > 2000 or "dc" in v or "reddit" in v}

payload = {"market": load_json(os.path.join(RAW, "market.json"), {}), "stats": load_json(os.path.join(RAW, "stats.json"), {}), "extra": load_json(os.path.join(RAW, "extra.json"), {}), "hyp": load_json(os.path.join(RAW, "hypothesis.json"), {}), "M": M, "chars": chars, "dan": dan, "src": src, "ip": ipser, "comm": comm,
           "posts": bo.posts, "built": __import__("datetime").date.today().isoformat()}
html = open(os.path.join(os.path.dirname(__file__), "dashboard_template.html"), encoding="utf-8").read()
html = html.replace("/*__DATA__*/null", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
open(OUT, "w", encoding="utf-8").write(html)
print(OUT, round(len(html) / 1e6, 2), "MB")
