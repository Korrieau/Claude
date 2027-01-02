"""Character -> (subreddit of its IP, English title term) for Reddit mention counts.

Term rule (Danbooru tags are family_given for Japanese names):
- Japanese name written in kanji/kana without '・'  -> last token (given name)
- katakana name with '・' (western order)          -> first token
- single token                                    -> that token
Short terms (<=3 chars) are flagged ambiguous.
in : trends_top200.json, master_top50.json, reddit_subs.json, names_jp.json, chosen_jp.json
out: data/raw/reddit_chars.json
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, load_json, save_json

top = load_json(os.path.join(RAW, "trends_top200.json"), [])
master = load_json(os.path.join(RAW, "master_top50.json"), {})
subs = load_json(os.path.join(RAW, "reddit_subs.json"), {})
chosen = load_json(os.path.join(RAW, "chosen_jp.json"), {})
names = load_json(os.path.join(RAW, "names_jp.json"), {})

out = {}
for tag in top:
    m = master.get(tag, {})
    ip = m.get("ip")
    lst = subs.get(ip) or []
    if not lst:
        continue
    base = re.sub(r"_\(.*\)$", "", tag)
    toks = [t for t in base.split("_") if t]
    ja = chosen.get(tag) or next(iter(names.get(tag) or []), "")
    if len(toks) == 1:
        term = toks[0]
    elif "・" in ja or re.fullmatch(r"[\u30a0-\u30ffー・]+", ja or "x"):
        term = toks[0]
    else:
        term = toks[-1]
    term = term.replace("'", "").capitalize()
    out[tag] = {"sub": lst[0], "term": term, "ip": ip, "ambiguous": len(term) <= 3}
import collections
dup = collections.Counter((v["sub"], v["term"]) for v in out.values())
for v in out.values():
    if dup[(v["sub"], v["term"])] > 1:
        v["ambiguous"] = True
save_json(os.path.join(RAW, "reddit_chars.json"), out)
print(len(out), "of", len(top))
for t, v in list(out.items())[:30]:
    print(t, v["sub"], v["term"])
