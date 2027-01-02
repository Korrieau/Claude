"""List 4chan candidate names whose search phrase is an ordinary English word.

The 4chan collector counts posts by exact text search. A phrase such as
"the human" (lin_(changed)) or "nice" (nice_(to_be_hero_x)) matches ordinary
posts, so its count says nothing about the character. A tag is excluded when
its quoted phrase starts with "the", or is one word with English Zipf
frequency >= 4.0 (wordfreq), e.g. "king", "world", "thing", "batman".
Multi-word names (e.g. "all might", "killer queen") are kept.

Writes data/raw/fourchan/generic_exclude.json  {board: {tag: phrase}}.
Needs: pip install wordfreq
"""
import json
import os
import re

from wordfreq import zipf_frequency

from common import RAW

OUT = os.path.join(RAW, "fourchan", "generic_exclude.json")


def phrase(q):
    m = re.search(r'"([^"]+)"', q)
    return (m.group(1) if m else q).strip().lower()


def generic(p):
    w = p.split()
    if w and w[0] == "the":
        return True
    return len(w) == 1 and zipf_frequency(w[0], "en") >= 4.0


def main():
    res = {}
    for board in ("a", "v", "vg"):
        st = json.load(open(os.path.join(RAW, "fourchan", f"{board}.json"))) if os.path.exists(os.path.join(RAW, "fourchan", f"{board}.json")) else {}
        bad = {}
        for d in (st.get("count") or {}).values():
            for tag, (_, q) in d.items():
                p = phrase(q)
                if generic(p):
                    bad[tag] = p
        res[board] = dict(sorted(bad.items()))
        print(board, len(bad), list(bad.items())[:40])
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
