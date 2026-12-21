"""Character-list cleaning shared by build_standard.py (spec 5-2, 2026-12-21 audit).

Rules, in order:
1. Exclude tags that are not fictional characters (real people, voice actors, generic words).
   data/csv/clean-exclude.csv (tag, reason, note, sites; empty sites = every site).
2. Drop rows dated before the IP or character first appeared (name collisions with older words).
   data/csv/ip-debut.csv (key, kind=ip|char, debut YYYY-MM).
3. Resolve the IP of every tag: manual override > character master > costume implication to a
   master tag > qualifier "_(x)" seen in master > none.
   data/csv/char-ip-override.csv (tag, ip, media, ip_country, note).
4. Split honkai_(series) into Honkai Impact 3rd and Honkai: Star Rail.
"""
import collections
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSVDIR = os.path.join(ROOT, "data", "csv")
RAWDIR = os.path.join(ROOT, "data", "raw")


def _rows(name):
    p = os.path.join(CSVDIR, name)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


MASTER = {r["tag"]: r for r in _rows("character-master.csv")}
EXCLUDE = {}
for r in _rows("clean-exclude.csv"):
    EXCLUDE[r["tag"]] = set((r.get("sites") or "").split()) or None  # None = all sites
DEBUT_IP, DEBUT_CHAR = {}, {}
for r in _rows("ip-debut.csv"):
    (DEBUT_IP if r["kind"] == "ip" else DEBUT_CHAR)[r["key"]] = r["debut"]
OVERRIDE = {r["tag"]: r for r in _rows("char-ip-override.csv")}
FILL = {r["ip"]: r for r in _rows("ip-meta-fill.csv")}
try:
    IMPL = json.load(open(os.path.join(RAWDIR, "danbooru_implications.json"), encoding="utf-8"))
except FileNotFoundError:
    IMPL = {}

HSR = "honkai:_star_rail"


def _split_honkai(tag, ip, copyright_=""):
    if ip != "honkai_(series)":
        return ip
    if "star_rail" in tag or copyright_ == HSR:
        return HSR
    return "honkai_impact_3rd"


def _qualifier(tag):
    if tag.endswith(")") and "_(" in tag:
        return tag[tag.rindex("_(") + 2:-1]
    return ""


def _build_qual_map():
    votes = collections.defaultdict(collections.Counter)
    for t, r in MASTER.items():
        q = _qualifier(t)
        if q and r["ip"] and r["ip"] not in ("original", "unknown"):
            votes[q][_split_honkai(t, r["ip"], r["copyright"])] += 1
    out = {}
    for q, c in votes.items():
        ip, n = c.most_common(1)[0]
        if n >= 2 and n / sum(c.values()) >= 0.8:
            out[q] = ip
    # a qualifier that is itself an IP tag in master maps to that IP
    ips = {r["ip"] for r in MASTER.values()}
    for ip in ips:
        out.setdefault(ip, ip)
    out.setdefault(HSR, HSR)
    out.setdefault("honkai_impact", "honkai_impact_3rd")
    return out


QUAL = _build_qual_map()


def resolve(tag):
    """Return (ip, source, master_row_or_None). source tells how the IP was found."""
    if tag in OVERRIDE:
        return OVERRIDE[tag]["ip"], "override", OVERRIDE[tag]
    m = MASTER.get(tag)
    if m:
        return _split_honkai(tag, m["ip"], m["copyright"]), "master", m
    base = IMPL.get(tag)
    seen = set()
    while base and base not in MASTER and base not in seen:
        seen.add(base)
        base = IMPL.get(base)
    if base in MASTER:
        b = MASTER[base]
        return _split_honkai(base, b["ip"], b["copyright"]), "implication", b
    q = _qualifier(tag)
    if q in QUAL:
        return QUAL[q], "qualifier", None
    return "", "none", None


def excluded(site, tag):
    if _qualifier(tag) in ("person", "voice_actor", "real_life"):
        return True
    if tag not in EXCLUDE:
        return False
    sites = EXCLUDE[tag]
    return sites is None or site in sites


def before_debut(tag, ip, month):
    d = DEBUT_CHAR.get(tag) or DEBUT_IP.get(ip)
    return bool(d) and month < d


def clean_table(site, table):
    """Filter a list of row dicts (keys character, month). Returns (kept, log Counter)."""
    kept, log = [], collections.Counter()
    for r in table:
        t = r["character"]
        if excluded(site, t):
            log["excluded"] += 1
            continue
        ip = resolve(t)[0]
        if before_debut(t, ip, r["month"]):
            log["before_debut"] += 1
            continue
        kept.append(r)
    return kept, log
