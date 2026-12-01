"""Collectors added 2026-12-01 (curl only unless noted). Same candidate shape as sources2.py."""
import json, re
from common import curl, html_text
from sources2 import _get, _c

NINEHIRE = {  # site -> (companyId, company_id, name)
    "careerbandainamco": ("762ed530-2d8f-11f1-8efc-6569138f14ee", "bandainamcokr", "반다이남코코리아"),
    "lionheart": ("98ee94f0-fa9f-11ed-b5ba-1536259098fa", "c-lionheart", "라이온하트 스튜디오"),
    "npixel": ("d69b6820-917a-11ed-ae38-7ba87f0f7180", "c-npixel", "엔픽셀"),
}


def ninehire():
    """Public JSON behind the ninehire homepage: /_backend/identity-access/homepage/recruitments (all open postings, no login)."""
    out = []
    for site, (uid, cid, name) in NINEHIRE.items():
        d = json.loads(_get(f"https://{site}.ninehire.site/_backend/identity-access/homepage/recruitments?companyId={uid}&page=1&countPerPage=100") or "{}")
        for x in d.get("results", []):
            if not x.get("jobPostingIsActive", True):
                continue
            meta = " ".join(str(v) for v in [(x.get("jobGroup") or {}).get("title"), x.get("deadlineType"), x.get("endAt")] if v)
            out.append(_c("Ninehire", cid, name, x.get("externalTitle") or x.get("title"), f"https://{site}.ninehire.site/job_posting/{x['addressKey']}",
                          "KR", key=f"nh-{x['addressKey']}", raw=meta, deadline=(x.get("endAt") or "")[:10]))
    return out


def anycolor_items(rows):
    """pw.js anycolor (the API needs the page's own app key header, so the page makes the call) -> candidates with HRMOS links."""
    out, seen = [], set()
    for r in rows:
        if r["url"] not in seen:
            seen.add(r["url"])
            out.append(_c("ANYCOLOR", "anycolor", "ANYCOLOR", r["title_original"], r["url"], "JP", key=r["url"], raw=r.get("ctx")))
    return out


def mihoyo_items(rows):
    """pw.js mihoyo -> candidates."""
    out = []
    for r in rows:
        x = r["raw_item"]
        addr = ",".join(a.get("addressDetail", "") for a in x.get("addressDetailList", []))
        out.append(_c("miHoYo", "mihoyo", "미호요 (miHoYo)", x["title"], f"https://jobs.mihoyo.com/#/position/{x['id']}", "CN", key=r["key"],
                      raw=f"{x.get('competencyType','')} {x.get('jobNature','')} {x.get('projectName','')} {addr}"))
    return out


def feishu_items(rows, cid, name):
    return [_c("Feishu", cid, name, r["title_original"], r["url"], "CN", key=r["key"], raw=r.get("raw"), place=r.get("ctx")) for r in rows]


def moka_items(rows, cid, name):
    return [_c("Moka", cid, name, r["title_original"], r["url"], "CN", key=r["key"], raw=r.get("ctx")) for r in rows]
