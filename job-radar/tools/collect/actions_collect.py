#!/usr/bin/env python3
"""Job Radar collection for GitHub Actions (no Claude session needed).

usage (repo root): python3 job-radar/tools/collect/actions_collect.py
  1. builds an export-like dir from job-radar/pwa/data/jobs.json
  2. runs run.py (candidates) and close.py (closures)
  3. new candidates -> Claude Haiku (ANTHROPIC_API_KEY) review + Korean title/summary,
     or the free fallback (rule filter already applied by run.py + free Google MT)
  4. writes job-radar/pwa/data/{jobs,news,meta}.json
Never touches personal data (no profile, no per-user fields).
"""
import datetime, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "job-radar" / "pwa" / "data"
HERE = Path(__file__).resolve().parent
MODEL = "claude-haiku-5-5"
MAX_NEW = int(os.environ.get("JR_MAX_NEW", "80"))
KST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = NOW.astimezone(KST).date().isoformat()

PREFIX = {"gamejob": "gj", "jobkorea": "jk", "saramin": "sr", "hrmos": "hr", "netease": "ne", "tencent": "tc", "famitsu": "fm",
          "hoyoverse": "hoyo", "greenhouse": "gh", "lever": "lv", "shiftup": "su", "smilegate": "sg", "greeting": "gt", "greenjp": "gj-jp",
          "levelinfinite": "li", "level5": "l5", "atlus": "at", "axol": "ax", "herp": "hp", "jobcan": "jc", "wantedly": "wt",
          "mihoyo": "mhy", "ninehire": "nh", "anycolor": "ac"}
JT = [("local", r"현지화|로컬라이|ローカライズ|本地化|Locali[sz]"), ("ip", r"(?-i:\bIP\b)|라이선|ライセンス|版権|授权|Licens|굿즈|グッズ|周边|Merch|(?-i:\bMD\b)|콜라보|コラボ"),
      ("mkt", r"마케팅|마케터|홍보|(?-i:\bPR\b)|브랜드|マーケ|宣伝|広報|プロモ|市场|营销|品牌|Marketing|Brand|Community|커뮤니티|コミュニティ|社区"),
      ("publish", r"퍼블리싱|パブリッシ|发行|Publishing"), ("devpm", r"개발 ?PM|プロジェクトマネ|项目经理|Project Manager|Producer|프로듀서|プロデュー"),
      ("bizpm", r"사업|事業|商务|Business|(?-i:\bBD\b)|제휴|アライアンス|パートナー|Partnership|(?-i:\bPM\b)|プロダクトマネ|产品经理"),
      ("service", r"운영|運営|運用|运营|서비스|(?-i:\bCS\b)|고객|カスタマー|サポート|Operations|Player Support|Customer|(?-i:\bGM\b)")]
CNAME = {"KR": "한국", "JP": "일본", "CN": "중국", "US": "미국", "SG": "싱가포르", "TW": "대만"}
LANG_OF = {"JP": "ja", "CN": "zh", "TW": "zh", "US": "en", "SG": "en", "UK": "en"}


# extra rule filter for the free mode (Haiku judges this itself when a key is set)
NOT_RE = re.compile(r"Account|FP&A|Financ|Tax|Payroll|Treasury|Audit|People|Talent Acq|Recruit|\bHR\b|Legal|Counsel|Compliance|Technical|Technology|"
                    r"Enterprise|Engineer|Software|Data Scien|Security|IT\b|Corporate Develop|T&E|Facilit|Office|Administrat|Executive Assist|"
                    r"회계|재무|세무|인사|채용|법무|총무|경리|기술|엔지니어|会計|経理|財務|人事|法務|総務|技術|财务|会计|人力|法务|行政|技术", re.I)


def jtype(t):
    for k, rx in JT:
        if re.search(rx, t or "", re.I):
            return k
    return "service"


def years(text):
    m = re.search(r"(\d+)\s*(?:年以上|년\s*이상|\+?\s*years?)", text or "", re.I)
    return int(m.group(1)) * 12 if m else 0


def mt(texts):
    """Free Google MT (same endpoint as the news app). Returns originals when it fails."""
    import requests
    out = []
    for i in range(0, len(texts), 30):
        chunk = [t.replace("\n", " ")[:300] for t in texts[i:i + 30]]
        try:
            r = requests.post("https://translate.googleapis.com/translate_a/single", params={"client": "gtx", "sl": "auto", "tl": "ko", "dt": "t"},
                              data={"q": "\n".join(chunk)}, timeout=20)
            r.raise_for_status()
            got = "".join(x[0] for x in r.json()[0] if x and x[0]).split("\n")
            out += got if len(got) == len(chunk) else chunk
        except Exception:
            out += chunk
    return out


SYS = ("You review job postings for a Korean game-business PM job seeker (subculture/anime games focus). "
       "Keep: business/publishing/service PM, live ops, ops, community/CS, marketing, PR, localization, IP/licensing, goods/MD, collabs, events, BD, "
       "UX/data analysis, dev PM, producer, interns. Reject: art/design, engineering, QA, game/level/system/scenario planners, voice/sound, "
       "HR/finance/legal/admin, UA/performance ads, webtoon, K-pop, sports/casual/casino games, non-game companies. "
       "Return ONLY a JSON array, one object per input in order: "
       '{"keep":bool,"title":"natural Korean title","summary":"1-2 Korean sentences","job_type":"bizpm|publish|service|mkt|local|ip|devpm",'
       '"career_req":"Korean e.g. 경력 3년 이상 / 경력무관 / 신입","min_years_months":int,"langs":[{"lang":"en|ja|zh|ko","min":"원어민|비즈니스|회화|기초","kind":"must|plus"}],'
       '"duties":["Korean, max 4"],"quals":["Korean, max 4"],"prefs":["Korean, max 3"]}')


def haiku(cands):
    import anthropic
    client = anthropic.Anthropic()
    res = []
    for i in range(0, len(cands), 12):
        chunk = cands[i:i + 12]
        body = [{"n": k, "company": c.get("company"), "title": c.get("title_original"), "country": c.get("country"),
                 "text": (c.get("raw") or "")[:1500]} for k, c in enumerate(chunk)]
        try:
            r = client.messages.create(model=MODEL, max_tokens=6000, system=SYS,
                                       messages=[{"role": "user", "content": json.dumps(body, ensure_ascii=False)}])
            txt = r.content[0].text
            arr = json.loads(txt[txt.index("["): txt.rindex("]") + 1])
            res += arr if len(arr) == len(chunk) else [None] * len(chunk)
        except Exception as e:
            print("haiku failed:", e, file=sys.stderr)
            res += [None] * len(chunk)
    return res


def make_job(c, ai):
    src = (c.get("src") or "x").split(":")[0].lower()
    key = str(c.get("key") or "")
    jid = f"{PREFIX.get(src, 'a')}-{re.sub(r'[^A-Za-z0-9_-]', '', key)[:24]}" if key and len(key) < 40 and not key.startswith("http") \
        else "a-" + hashlib.sha1((c.get("url") or "").encode()).hexdigest()[:10]
    t0, raw, ctry = c.get("title_original") or "", c.get("raw") or "", c.get("country") or ""
    ai = ai or {}
    langs = ai.get("langs")
    if langs is None:
        langs = [{"lang": LANG_OF[ctry], "min": "비즈니스", "kind": "must"}] if ctry in LANG_OF else []
        if c.get("ko") and ctry != "KR":
            langs.append({"lang": "ko", "min": "원어민", "kind": "plus"})
    reqs = [{"kind": l.get("kind", "must"), "text": f"{ {'en': '영어', 'ja': '일본어', 'zh': '중국어', 'ko': '한국어'}.get(l.get('lang'), l.get('lang'))} {l.get('min', '비즈니스')} 수준",
             "rule": {"type": "lang", "any": [l.get("lang")], "min": l.get("min", "비즈니스")}} for l in langs if l.get("lang")]
    mym = ai.get("min_years_months", years(raw))
    return jid, {
        "company_id": c.get("company_id") or "", "company": c.get("company") or "", "game": "",
        "title": ai.get("title") or c.get("_mt") or t0, "title_original": t0, "job_type": ai.get("job_type") or jtype(t0),
        "country": ctry, "location": c.get("location") or CNAME.get(ctry, ctry), "tags": [],
        "career_req": ai.get("career_req") or (f"경력 {mym // 12}년 이상" if mym else "원문 확인"), "min_years_months": mym,
        "deadline": "마감일 원문 확인" if not c.get("deadline_date") else c["deadline_date"], "deadline_date": c.get("deadline_date"),
        "posted": TODAY, "added": TODAY, "checked": TODAY, "url": c.get("url"), "source": c.get("src"),
        "summary": ai.get("summary") or f"{CNAME.get(ctry, ctry)} · 자동 수집. 상세 내용은 원문에서 확인.",
        "duties": ai.get("duties") or [], "quals": ai.get("quals") or [], "prefs": ai.get("prefs") or [], "conditions": [],
        "reqs": reqs, "needs": [], "raw": raw[:600], "lite": ctry != "KR", "lang_original_label": "" if ctry == "KR" else "원문",
        "via": "actions",
    }


def main():
    jobs = json.loads((DATA / "jobs.json").read_text("utf-8"))
    byid = {j["id"]: j for j in jobs}
    tmp = Path(tempfile.mkdtemp())
    (tmp / "exp" / "jobs").mkdir(parents=True)
    for j in jobs:
        d = dict(j); d.pop("id")
        (tmp / "exp" / "jobs" / f"{j['id']}.json").write_text(json.dumps(d, ensure_ascii=False), "utf-8")
    env = dict(os.environ, JR_TODAY=TODAY)
    r = subprocess.run([sys.executable, str(HERE / "run.py"), "--export", str(tmp / "exp"), "--out", str(tmp / "cand.json")] + (["--only", os.environ["JR_ONLY"]] if os.environ.get("JR_ONLY") else []),
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=3000)
    print(r.stderr[-3000:], file=sys.stderr)
    cands = json.loads((tmp / "cand.json").read_text()) if (tmp / "cand.json").exists() else []
    subprocess.run([sys.executable, str(HERE / "close.py"), "--export", str(tmp / "exp"), "--listed", str(tmp / "listed.json"), "--out", str(tmp / "close")],
                   cwd=ROOT, env=env, timeout=600)
    closed = 0
    for f in (tmp / "close").glob("*.json"):
        if f.name.startswith("writes_") or f.stem not in byid:
            continue
        d = json.loads(f.read_text())
        byid[f.stem].update(closed=True, deadline=d.get("deadline"), checked=TODAY); closed += 1

    cands = sorted(cands, key=lambda c: not c.get("ko"))[:MAX_NEW]
    ais = haiku(cands) if os.environ.get("ANTHROPIC_API_KEY") and cands else [None] * len(cands)
    need_mt = [c for c, a in zip(cands, ais) if not a]
    for c, t in zip(need_mt, mt([c.get("title_original") or "" for c in need_mt])):
        c["_mt"] = t
    added = []
    for c, a in zip(cands, ais):
        if a is not None and a.get("keep") is False:
            continue
        if a is None and NOT_RE.search(c.get("title_original") or ""):
            continue
        jid, j = make_job(c, a)
        if jid in byid:
            continue
        byid[jid] = {"id": jid, **j}; added.append(byid[jid])

    out = list(byid.values())
    (DATA / "jobs.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), "utf-8")
    meta = json.loads((DATA / "meta.json").read_text()) if (DATA / "meta.json").exists() else {}
    meta.update(finished_at=NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), status="완료", last_status="완료", by="actions",
                ai="haiku" if os.environ.get("ANTHROPIC_API_KEY") else "free")
    (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), "utf-8")
    if added or closed:
        news = json.loads((DATA / "news.json").read_text("utf-8"))
        nid = "n-auto-" + TODAY.replace("-", "")
        from collections import Counter
        by = Counter(CNAME.get(j["country"], j["country"] or "기타") for j in added)
        top = "; ".join(f"{j['company']} {j['title']}" for j in added[:5])
        doc = {"id": nid, "title": f"자동 수집 ({TODAY.replace('-', '.')})", "kind": "hiring", "date": TODAY,
               "summary": f"새 공고 {len(added)}건 ({', '.join(f'{k} {v}' for k, v in by.items()) or '-'}), 마감 처리 {closed}건." + (f" 주요: {top}" if top else ""),
               "source": "GitHub Actions"}
        news = [n for n in news if n.get("id") != nid] + [doc]
        (DATA / "news.json").write_text(json.dumps(news, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"candidates {len(cands)}, added {len(added)}, closed {closed}")


if __name__ == "__main__":
    main()
