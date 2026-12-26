"""All Danbooru character wiki pages that list other names (JP/ZH/KO aliases).

Used only as a dictionary to recognise character tags inside Pixiv's own data,
so the Pixiv ranking does not depend on Danbooru popularity.
Resumable: data/raw/danbooru_char_names_all.json holds {"cursor": id, "names": {tag: [names]}}.
"""
import json
import os

from common import RAW, Polite, load_json, save_json

OUT = os.path.join(RAW, "danbooru_char_names_all.json")
http = Polite(1.0)
st = load_json(OUT, {"cursor": None, "names": {}})
if not isinstance(st.get("cursor"), int) or st.get("mode") != "page":
    st = {"mode": "page", "cursor": 0, "names": {}}
while True:
    params = {"search[tag][category]": 4, "search[other_names_present]": "true",
              "limit": 1000, "only": "id,title,other_names"}
    params["page"] = st["cursor"] + 1
    params["search[order]"] = "created_at"
    rows = http.get("https://danbooru.donmai.us/wiki_pages.json", params=params).json()
    if not rows:
        break
    for r in rows:
        st["names"][r["title"]] = r.get("other_names") or []
    st["cursor"] += 1
    save_json(OUT, st)
    print(len(st["names"]), "names, cursor", st["cursor"], flush=True)
print("done", len(st["names"]))
