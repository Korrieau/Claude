"""AniList favourites (current value) for the tracked characters. Resumable.
in : master_top50.json, chosen_jp.json   out: data/raw/anilist.json {tag: {...}}"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_mapping import anilist
from common import RAW, load_json, save_json

path = os.path.join(RAW, "anilist.json")
out = load_json(path, {})
master = load_json(os.path.join(RAW, "master_top50.json"), {})
chosen = load_json(os.path.join(RAW, "chosen_jp.json"), {})
todo = [t for t in sorted(master, key=lambda t: master[t]["best_rank"]) if t not in out]
for i, tag in enumerate(todo):
    en = re.sub(r"_\(.*\)$", "", tag).replace("_", " ")
    ja = chosen.get(tag) if isinstance(chosen.get(tag), str) else None
    out[tag] = anilist(ja, en)
    if i % 10 == 0:
        save_json(path, out)
        print(i, len(todo), tag, out[tag].get("anilist_fav"), flush=True)
save_json(path, out)
print("anilist done", sum(1 for v in out.values() if v.get("anilist_id")), "/", len(out))
