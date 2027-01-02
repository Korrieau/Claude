"""Character name recognition shared by v2 collectors (same rules as build_native.py, v1).

Dictionary: Danbooru character wiki names (127,255 characters, multilingual) + names_jp.json.
Used only to RECOGNISE names in text/tags, never to choose candidates.
Rules: work (copyright) names are removed first; a name used by more than one character is skipped;
qualified tags like rem_(re:zero) count only if a word of the qualifier appears in the same text;
single-word names without qualifier need >= 6 letters;
a name shared by several characters resolves to the one whose qualifier appears, else to the unqualified tag.
"""
import collections
import os
import re

from common import RAW, load_json

names = load_json(os.path.join(RAW, "danbooru_char_names_all.json"), {}).get("names", {})
for t, v in load_json(os.path.join(RAW, "names_jp.json"), {}).items():
    names[t] = list(dict.fromkeys(names.get(t, []) + v))

WORD = re.compile(r"[a-z0-9'\-]+")
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
_cp = load_json(os.path.join(RAW, "danbooru_copyright_parents.json"), {})
COPY = {re.sub(r"[^a-z0-9' ]", " ", c.replace("_", " ").lower()).strip() for k, v in _cp.items() for c in [k, *v]}
COPY = {c for c in COPY if c}
STOP = {"original", "girl", "boy", "maid", "witch", "angel", "demon", "princess", "nurse", "student"}

IMPL = load_json(os.path.join(RAW, "danbooru_implications.json"), {})  # costume variant -> base character


def canon(tag):
    seen = set()
    while tag in IMPL and tag not in seen:
        seen.add(tag)
        tag = IMPL[tag]
    return tag


QUAL, en, jp, ALIAS = {}, collections.defaultdict(set), collections.defaultdict(set), set()
for tag, ns in names.items():
    tag = canon(tag)
    for n in ns:
        n = n.strip()
        if len(n) >= 2 and JP.search(n) and not re.search(r"\d{4}|誕生祭|users入り", n):
            jp[n].add(tag)
        nl = n.lower().replace("_", " ").strip()
        # full Latin-script names from the wiki (e.g. "anya forger"): two or more words, not a work title
        if re.fullmatch(r"[a-z][a-z' .\-]+ [a-z' .\-]+", nl) and nl not in COPY:
            en[nl].add(tag)
            ALIAS.add(nl)
    base = re.sub(r"_\([^)]*\)$", "", tag).replace("_", " ").strip().lower()
    if re.fullmatch(r"[a-z0-9' .\-]+", base) and (" " in base or len(base) >= 4) and base not in COPY:
        en[base].add(tag)
        q = re.search(r"_\(([^)]*)\)$", tag)
        QUAL[tag] = (set(WORD.findall(q.group(1).replace("_", " ").lower()))
                     - {"series", "game", "the", "no", "to", "of", "wa", "in", "a", "an", "and", "de", "ga", "x", "on", "at", "for", "is", "ni", "s", "1", "2", "3"} - set(base.split())) if q else set()
ENMAP = {n: next(iter(t)) for n, t in en.items() if len(t) == 1 and n not in STOP}
# names shared by several different characters: resolved only when exactly one qualifier matches the text
AMBIG = {n: sorted(t) for n, t in en.items() if len(t) > 1 and n not in STOP}
JPMAP = {n: next(iter(t)) for n, t in jp.items() if len(t) == 1}
BASE = {c: n for n, c in ENMAP.items()}
for n, ts in AMBIG.items():
    for c in ts:
        BASE.setdefault(c, n)


def en_hits(text):
    """Set of character tags named in an English text."""
    t = text.lower()
    ctx = set(WORD.findall(t))
    body = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", t)
    w = WORD.findall(" " + re.sub(r"[^a-z0-9'\- ]", " ", body) + " ")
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
            if not c and ph in AMBIG:
                ok = [t for t in AMBIG[ph] if QUAL.get(t) and QUAL[t] & ctx]
                plain = ph.replace(" ", "_")
                # Danbooru convention: the unqualified tag is the main character of that name
                c = ok[0] if len(ok) == 1 else (plain if not ok and plain in AMBIG[ph] else None)
            if not c:
                continue
            q = set() if ph in ALIAS else QUAL.get(c, set())
            if q and not (q & ctx):
                continue
            if k == 1 and not q and len(ph) < 6:
                continue
            hit.add(c)
            used.update(range(i, i + k))
    return hit


def tag_hits(tags):
    """Set of character tags from a list of site tags (Japanese/English exact names)."""
    out = set()
    for t in tags:
        c = JPMAP.get(t) or ENMAP.get(t.lower().replace("_", " "))
        if c:
            out.add(c)
    return out
