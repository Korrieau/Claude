"""Standard monthly tables for every site, with the same columns, plus a data dictionary check.

Output: data/standard/<site>.csv  (one row per site x sub-source x month x character, or x work for DCinside)
Columns (see data-schema.md):
  site, subsource, unit, month, month_tz, rank, character, name_en, name_ja, name_ko, ip, ip_name_ko, media,
  ip_country, items, share, month_total, score_sum, adult_items, first_month_site, depth, depth_ok,
  method, method_version, flags
Also data/standard/_depth.json {site: depth} and data/standard/_unmatched/<site>.csv where available.
Sites without collected data are skipped with a message.
"""
import collections
import csv
import glob
import json
import os

from common import CSV, RAW, load_json, save_json
import cleaning

ROOT = os.path.dirname(RAW)
OUT = os.path.join(ROOT, "standard")
os.makedirs(OUT, exist_ok=True)
COLS = ["site", "subsource", "unit", "month", "month_tz", "rank", "character", "name_en", "name_ja", "name_ko",
        "ip", "ip_name_ko", "media", "ip_country", "items", "share", "month_total", "score_sum", "adult_items",
        "first_month_site", "depth", "depth_ok", "method", "method_version", "flags"]
GAPS = {"nico": {"2024-06", "2024-07"}, "reddit": {"2023-06"}}

master = {}
with open(os.path.join(CSV, "character-master.csv"), encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        master[r["tag"]] = r
char_ip = load_json(os.path.join(RAW, "char_ip.json"), {})
ip_meta = load_json(os.path.join(ROOT, "ip_meta.json"), {})
ko_extra = load_json(os.path.join(ROOT, "ip-name-ko-extra.json"), {})
extra = {}
if os.path.exists(os.path.join(ROOT, "ip_meta_extra.tsv")):
    with open(os.path.join(ROOT, "ip_meta_extra.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            extra[r["ip"]] = r


def _known(v):
    return v if v and v != "unknown" else ""


def info(tag):
    ip, _src, m = cleaning.resolve(tag)
    m = m if (m and m.get("tag") == tag) else (cleaning.MASTER.get(tag) or {})
    meta = ip_meta.get(ip, {})
    ex = extra.get(ip, {})
    fill = cleaning.FILL.get(ip, {})
    same_ip = m.get("ip") == ip  # master media/country describe the master IP only
    return {"name_en": m.get("name_en") or tag.split("_(")[0].replace("_", " ").title(),
            "name_ja": m.get("name_ja", ""), "name_ko": m.get("name_ko", ""), "ip": ip,
            "ip_name_ko": meta.get("ko", "") or ko_extra.get(ip, ""),
            "media": (same_ip and _known(m.get("media"))) or _known(meta.get("media")) or _known(ex.get("media"))
            or _known(fill.get("media")) or ("unknown" if ip else ""),
            "ip_country": (same_ip and _known(m.get("ip_country"))) or _known(meta.get("country"))
            or _known(ex.get("country")) or _known(fill.get("country")) or ("unknown" if ip else "")}


CLEAN_LOG = {}


def depth_of(table):
    """Deepest rank N where >= 90% of months have >= 5 items at rank N (spec 4-2)."""
    by_month = collections.defaultdict(list)
    for r in table:
        by_month[r["month"]].append(r["items"])
    ms = [sorted(v, reverse=True) for v in by_month.values()]
    if not ms:
        return 0
    n = 0
    while True:
        ok = sum(1 for v in ms if len(v) > n and v[n] >= 5)
        if ok < 0.9 * len(ms):
            return n
        n += 1


def emit(site, table, method, version, unit="character", month_tz="UTC"):
    """table: list of dicts with subsource, month, character, items, month_total, score_sum, adult_items."""
    if unit == "character":
        table, log = cleaning.clean_table(site, table)
        CLEAN_LOG[site] = dict(log)
    depth = depth_of(table)
    first = {}
    for r in sorted(table, key=lambda r: r["month"]):
        first.setdefault((r["subsource"], r["character"]), r["month"])
    groups = collections.defaultdict(list)
    for r in table:
        groups[(r["subsource"], r["month"])].append(r)
    path = os.path.join(OUT, f"{site}.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLS)
        w.writeheader()
        for (sub, m), rows in sorted(groups.items()):
            rows.sort(key=lambda r: (-r["items"], -(r.get("score_sum") or 0), r["character"]))
            top = sum(r["items"] for r in rows[:depth]) if depth else sum(r["items"] for r in rows)
            for i, r in enumerate(rows, 1):
                base = info(r["character"]) if unit == "character" else {
                    "name_en": "", "name_ja": "", "name_ko": r.get("name_ko", ""), "ip": r.get("ip", ""),
                    "ip_name_ko": r.get("name_ko", ""), "media": "", "ip_country": ""}
                flags = [f for f in [("gap" if m in GAPS.get(site, ()) else ""), r.get("flag", "")] if f]
                w.writerow({"site": site, "subsource": sub, "unit": unit, "month": m, "month_tz": month_tz,
                            "rank": i, "character": r["character"], **base, "items": r["items"],
                            "share": round(r["items"] / top, 6) if top and i <= max(depth, 1) else "",
                            "month_total": r.get("month_total", ""), "score_sum": r.get("score_sum", ""),
                            "adult_items": r.get("adult_items", ""), "first_month_site": first[(sub, r["character"])],
                            "depth": depth, "depth_ok": int(i <= depth), "method": method,
                            "method_version": version, "flags": ";".join(flags)})
    print(f"{site}: {len(table)} rows, {len(groups)} sub-months, depth {depth}")
    return depth


def read_csv(name):
    p = os.path.join(CSV, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


depths = {}

# Danbooru: every post of the month, character tags (costume variants merged), upload date (UTC)
rows = read_csv("danbooru-monthly-ranks.csv")
if rows:
    depths["danbooru"] = emit("danbooru", [
        {"subsource": "all", "month": r["month"], "character": r["tag"], "items": int(r["posts"]),
         "adult_items": int(r["posts_adult"]), "month_total": ""} for r in rows],
        "all posts, character tag", "v1 2026-12-17")

# Pixiv daily illust ranking (all ages), works per character tag, ranking day (JST)
rows = read_csv("pixiv-native-monthly-ranks.csv")
if rows:
    depths["pixiv_ranking"] = emit("pixiv_ranking", [
        {"subsource": "daily_illust_all_ages", "month": r["month"], "character": r["character"],
         "items": int(r["ranked_works"]), "score_sum": int(r["days_in_ranking"])} for r in rows],
        "daily ranking top 200, tag dictionary", "v2 2026-12-20", month_tz="JST ranking day")

# Niconico and Reddit (build_native.py output)
for site, f, col in [("nico", "nico-native-monthly-ranks.csv", "score"), ("reddit", "reddit-native-monthly-ranks.csv", "score")]:
    rows = read_csv(f)
    if rows:
        depths[site] = emit(site, [
            {"subsource": "top3000_by_views" if site == "nico" else "general_subreddits", "month": r["month"],
             "character": r["character"], "items": int(r["items"]), "score_sum": int(float(r[col] or 0))}
            for r in rows],
            "video tags, dictionary" if site == "nico" else "post titles, dictionary", "v2 2026-12-20")

# 4chan: candidates from a daily one-hour sample, exact monthly counts by text search
GENERIC = load_json(os.path.join(RAW, "fourchan", "generic_exclude.json"), {}) or {}  # from fourchan_generic.py
for board in ("a", "v", "vg"):
    st = load_json(os.path.join(RAW, "fourchan", f"{board}.json"), None)
    if st and st.get("count"):
        table = []
        skip = GENERIC.get(board, {})
        for m, d in st["count"].items():
            for tag, (n, q) in d.items():
                if tag in skip or not n:  # ordinary-English search phrase, or no hits
                    continue
                table.append({"subsource": board, "month": m, "character": tag, "items": n,
                              "month_total": st["total"].get(m, ""), "flag": f"query={q}"})
        depths[f"fourchan_{board}"] = emit(f"fourchan_{board}", table,
                                           "sample->candidates, exact text-search count", "v2 2026-12-20")

# e-hentai: every gallery (selected categories), character tags, posted date (UTC)
files = sorted(glob.glob(os.path.join(RAW, "ehentai", "????-??.json")))
if files:
    from namematch import AMBIG, ENMAP, QUAL
    table, unmatched = [], collections.Counter()
    for f in files:
        m = os.path.basename(f)[:7]
        st = load_json(f, {})
        cnt, orig = collections.Counter(), collections.Counter()
        for gid, (posted, cat, tags, title) in st.items():
            ctx = {w for t in tags if t.startswith("parody:") for w in t[7:].split()}
            translated = "language:translated" in tags
            for t in tags:
                if not t.startswith("character:"):
                    continue
                name = t[10:]
                c = ENMAP.get(name)
                if not c and name in AMBIG:
                    ok = [x for x in AMBIG[name] if QUAL.get(x) and QUAL[x] & ctx]
                    c = ok[0] if len(ok) == 1 else None
                if c:
                    cnt[c] += 1
                    orig[c] += 0 if translated else 1
                else:
                    unmatched[name] += 1
        total = len(st)
        table += [{"subsource": "galleries", "month": m, "character": c, "items": n, "month_total": total,
                   "adult_items": n, "score_sum": orig[c], "flag": ""} for c, n in cnt.items()]
    depths["ehentai"] = emit("ehentai", table, "all galleries, character tag (score_sum = originals only)",
                             "v2 2026-12-20")
    os.makedirs(os.path.join(OUT, "_unmatched"), exist_ok=True)
    with open(os.path.join(OUT, "_unmatched", "ehentai.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "galleries"])
        w.writerows(unmatched.most_common(2000))

# DCinside: every animation/game gallery, monthly visible posts (work level)
files = glob.glob(os.path.join(RAW, "dc_all", "*.json"))
if files:
    gal = load_json(os.path.join(RAW, "dc_all_galleries.json"), {})
    table = []
    for f in files:
        gid = os.path.basename(f)[:-5]
        st = load_json(f, {})
        for m, n in (st.get("monthly") or {}).items():
            if n:
                table.append({"subsource": (gal.get(gid) or [""])[0], "month": m, "character": gid, "items": n,
                              "name_ko": st.get("name", ""), "ip": "", "flag": ""})
    for r in table:
        r["subsource"] = "all"
    depths["dcinside"] = emit("dcinside", table, "all galleries, visible posts per month", "v2 2026-12-20",
                              unit="work")

save_json(os.path.join(OUT, "_depth.json"), depths)
save_json(os.path.join(OUT, "_clean_log.json"), CLEAN_LOG)
print(json.dumps(depths))
