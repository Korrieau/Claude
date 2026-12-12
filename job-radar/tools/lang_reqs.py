#!/usr/bin/env python3
"""Language requirements from the full posting text, written into job-radar/pwa/data/jobs.json as reqs (auto:true).

Two kinds, both free (no model):
1. implied: the posting itself is written in Japanese/Chinese (or English for a non-Korean office) -> that language at
   business level (native level when the text asks for a native speaker).
2. explicit: sentences that name a language (일본어/日本語/Japanese, 중국어/中文/Chinese, 영어/English) -> must or plus
   (우대/歓迎/优先/preferred = plus), level from the wording (원어민/native/ネイティブ/母语 = 원어민, 회화/conversational = 일상 회화).
Existing language rules from the app DB are kept; this only adds languages that have no rule yet.

usage: python3 job-radar/tools/lang_reqs.py [--ids a,b]   (reads pwa/data/body/<id>.json when present)
"""
import argparse, json, re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "pwa" / "data"
NAMES = {"ja": "일본어", "zh": "중국어", "en": "영어"}
KW = {"ja": r"일본어|日本語|Japanese|일어(?!나)|JLPT|N1|N2",
      "zh": r"중국어|中文|汉语|普通话|Chinese|Mandarin|HSK|中国語",
      "en": r"영어|English|英語|英文|英语|TOEIC|토익|OPIc|오픽"}
PLUS = re.compile(r"우대|선호|가산|있으면 좋|plus|preferred|nice to have|bonus|歓迎|尚可|优先|加分|望ましい|あれば", re.I)
MUST = re.compile(r"필수|필요|가능(한|자)|능통|유창|required|must|fluent|proficien|business|비즈니스|업무|必須|必要|以上|流利|熟练|精通|能力|できる|堪能|native|원어민|ネイティブ|母语|母語|level", re.I)
NATIVE = re.compile(r"원어민|native|ネイティブ|母语|母語|母国語", re.I)
CONV = re.compile(r"일상 ?회화|회화 ?가능|conversational|日常会話|日常会话|基础", re.I)
NEG = re.compile(r"필수 ?(조건)?이? ?아닙|필수 아님|not required|불필요|무관|不要|不問|不限", re.I)
ENV = re.compile(r"환경입니다|環境です|環境で|팀 운영|지원할 경우|応募の場合", re.I)
GENERIC_EN = re.compile(r"english\s+(version|ver\.?|title|name)", re.I)


def has_rule(j, c):
    return any((r.get("rule") or {}).get("type") == "lang" and c in (r["rule"].get("any") or []) for r in j.get("reqs") or [])


def body_of(j):
    f = DATA / "body" / f"{j['id']}.json"
    if f.exists():
        d = json.loads(f.read_text("utf-8"))
        return d.get("raw") or "", d.get("raw_ko") or ""
    return (j.get("raw") or j.get("bx") or ""), ""


def implied(j, raw):
    t = (j.get("title_original") or "") + " " + raw[:2500]
    kana = len(re.findall(r"[぀-ヿ]", t)); han = len(re.findall(r"[一-鿿]", t)); hangul = len(re.findall(r"[가-힣]", t))
    if hangul > 40:
        return None
    if kana > 15 or (j.get("country") == "JP" and kana > 3):
        c = "ja"
    elif han > 40 or (j.get("country") in ("CN", "TW", "HK") and han > 10):
        c = "zh"
    else:
        return None
    nat = bool(re.search(r"ネイティブ|母国語|日本語を母語" if c == "ja" else r"母语|母語|native", t, re.I))
    return {"kind": "must", "auto": True, "implied": True, "rule": {"type": "lang", "any": [c], "min": "원어민" if nat else "비즈니스"},
            "text": f"{NAMES[c]} {'원어민급' if nat else '업무 수준'} (공고가 {NAMES[c]}로 작성됨)"}


def explicit(j, text):
    out = {}
    for s in re.split(r"[\n。•·ㆍ▶■◆●\-]\s*|(?<=[.!?])\s+", text):
        s = s.strip()
        if not (4 <= len(s) <= 220):
            continue
        langs = [c for c, rx in KW.items() if re.search(rx, s, re.I)]
        if not langs or (langs == ["en"] and GENERIC_EN.search(s)) or NEG.search(s) or ENV.search(s):
            continue
        multi = len(langs) > 1 and re.search(r"등|또는|or|/|、|,|중 ?(1|하나)|もしくは|または|或|及び", s)  # "중국어, 일본어 등 제2외국어" = any one of them
        kind = "plus" if PLUS.search(s) else ("must" if MUST.search(s) else None)
        if not kind:
            continue
        lv = "원어민" if NATIVE.search(s) else ("일상 회화" if CONV.search(s) else "비즈니스")
        key = tuple(sorted(langs)) if multi else None
        for c in ([key] if multi else langs):
            k = c if isinstance(c, tuple) else (c,)
            prev = out.get(k)
            if not prev or (prev["kind"] == "plus" and kind == "must"):
                out[k] = {"kind": kind, "auto": True, "rule": {"type": "lang", "any": list(k), "min": lv}, "text": s[:120]}
    return list(out.values())


def main():
    a = argparse.ArgumentParser(); a.add_argument("--ids"); a = a.parse_args()
    want = set(a.ids.split(",")) if a.ids else None
    f = DATA / "jobs.json"; jobs = json.loads(f.read_text("utf-8"))
    added = 0
    for j in jobs:
        if j.get("closed") or (want and j["id"] not in want):
            continue
        raw, raw_ko = body_of(j)
        text = "\n".join([j.get("title_original") or "", j.get("title") or "", "\n".join(map(str, j.get("quals") or [])),
                          "\n".join(map(str, j.get("prefs") or [])), raw[:6000]])
        new = []
        im = implied(j, raw)
        if im and not has_rule(j, im["rule"]["any"][0]):
            new.append(im)
        for r in explicit(j, text):
            cs = r["rule"]["any"]
            if len(cs) == 1 and (has_rule(j, cs[0]) or any(cs[0] in x["rule"]["any"] and len(x["rule"]["any"]) == 1 for x in new)):
                continue
            if len(cs) > 1 and any(has_rule(j, c) for c in cs):
                continue
            new.append(r)
        if new:
            j["reqs"] = (j.get("reqs") or []) + new
            added += len(new)
    f.write_text(json.dumps(jobs, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print("lang reqs added", added)


if __name__ == "__main__":
    main()
