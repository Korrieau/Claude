"""Danbooru copyright -> parent copyright implications (IP / franchise tree)."""
import os

from common import RAW, Polite, save_json

http = Polite(min_interval=0.7)
out, cursor = {}, None
while True:
    p = {"search[status]": "active", "search[antecedent_tag][category]": 3,
         "search[consequent_tag][category]": 3, "limit": 1000,
         "only": "id,antecedent_name,consequent_name"}
    if cursor:
        p["page"] = f"b{cursor}"
    d = http.get("https://danbooru.donmai.us/tag_implications.json", p).json()
    if not d:
        break
    for x in d:
        out.setdefault(x["antecedent_name"], []).append(x["consequent_name"])
    cursor = min(x["id"] for x in d)
save_json(os.path.join(RAW, "danbooru_copyright_parents.json"), out)
print(len(out), "copyright tags with parents")
