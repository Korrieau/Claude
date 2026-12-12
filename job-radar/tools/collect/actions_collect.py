#!/usr/bin/env python3
"""Job Radar collection for GitHub Actions (no Claude session needed).

usage (repo root): python3 job-radar/tools/collect/actions_collect.py
  1. builds an export-like dir from job-radar/pwa/data/jobs.json
  2. runs run.py (candidates) and close.py (closures)
  3. new candidates -> rule-based scope filter (run.py + NOT_RE) and free machine translation
     of the titles (the same no-key Google MT the otaku-news collector uses). No API key.
  4. writes job-radar/pwa/data/{jobs,news,meta}.json
Never touches personal data (no profile, no per-user fields).
"""
import datetime, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "job-radar" / "pwa" / "data"
HERE = Path(__file__).resolve().parent
MAX_NEW = int(os.environ.get("JR_MAX_NEW", "1500"))   # was 80: 500+ in-scope candidates a day were dropped
KST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = NOW.astimezone(KST).date().isoformat()

PREFIX = {"gamejob": "gj", "jobkorea": "jk", "saramin": "sr", "hrmos": "hr", "netease": "ne", "tencent": "tc", "famitsu": "fm",
          "hoyoverse": "hoyo", "greenhouse": "gh", "lever": "lv", "shiftup": "su", "smilegate": "sg", "greeting": "gt", "greenjp": "gj-jp",
          "levelinfinite": "li", "level5": "l5", "atlus": "at", "axol": "ax", "herp": "hp", "jobcan": "jc", "wantedly": "wt",
          "mihoyo": "mhy", "ninehire": "nh", "anycolor": "ac", "wanted": "wt"}
JT = [("local", r"현지화|로컬라이|ローカライズ|本地化|Locali[sz]"), ("ip", r"(?-i:\bIP\b)|라이선|ライセンス|版権|授权|Licens|굿즈|グッズ|周边|Merch|(?-i:\bMD\b)|콜라보|コラボ"),
      ("mkt", r"마케팅|마케터|홍보|(?-i:\bPR\b)|브랜드|マーケ|宣伝|広報|プロモ|市场|营销|品牌|Marketing|Brand|Community|커뮤니티|コミュニティ|社区"),
      ("publish", r"퍼블리싱|パブリッシ|发行|Publishing"), ("devpm", r"개발 ?PM|プロジェクトマネ|项目经理|Project Manager|Producer|프로듀서|プロデュー"),
      ("bizpm", r"사업|事業|商务|Business|(?-i:\bBD\b)|제휴|アライアンス|パートナー|Partnership|(?-i:\bPM\b)|プロダクトマネ|产品经理"),
      ("service", r"운영|運営|運用|运营|서비스|(?-i:\bCS\b)|고객|カスタマー|サポート|Operations|Player Support|Customer|(?-i:\bGM\b)")]
CNAME = {"KR": "한국", "JP": "일본", "CN": "중국", "US": "미국", "SG": "싱가포르", "TW": "대만"}
LANG_OF = {"JP": "ja", "CN": "zh", "TW": "zh", "US": "en", "SG": "en", "UK": "en"}


# rule-based scope filter: drop non-business roles that run.py lets through
NOT_RE = re.compile(r"웹툰|Webtoon|WEBTOON|웹소설|세로 ?만화|タテヨミ|縦読み|ウェブトゥーン|네이버 ?웹툰|NAVER ?WEBTOON|카카오페이지|카카오 ?엔터|레진|Lezhin|태피툰|Tappytoon|코미코|comico|키다리|LINE ?マンガ|라인 ?망가|ピッコマ|piccoma|(?<![가-힣])리디(?![가-힣])|RIDI|투믹스|봄툰|만화경|미스터블루|탑툰|NHN ?(Cloud|Enterprise|KCP|PAYCO|AD|SERVICE|Service)|엔에이치엔(클라우드|케이씨피|페이코|애드|엔터프라이즈|서비스)|IDC ?운영|데이터센터|모의해킹|매장직|게임매장|매장\(|매장 ?(매니저|직원|운영|관리|스태프)|바리스타|파티[셰쉐]|제과|생산직|판매직|캐셔|카페 .{0,10}(점|매장)|Accounting|Accountant|FP&A|Financ|\bTax\b|Payroll|Treasury|Audit|People (?:Ops|Partner|Business)|(?-i:\bHR\b)|Talent Acq|Recruiter|Recruiting|HRBP|Legal|Counsel|Compliance|"
                    r"Engineer|Software|Developer|Data Scien|Security|(?-i:\bIT\b)|Corporate Develop|Facilit|Office Manager|Administrat|Executive Assist|"
                    r"특허|상표|지식재산|회계|재무|세무|인사 ?(?:팀|담당|기획|총무|노무|관리|운영|제도|HR)|채용 ?담당|리크루터|법무|총무|경리|엔지니어|개발자|"
                    r"会計|経理|財務|(?<!法)人事|採用担当|法務|総務|(?<![(（])エンジニア|财务|会计|人力资源|招聘专员|法务|行政|开发工程师|(?<!管理)工程师", re.I)

# general job boards (keyword search) return unrelated postings ("넥슨" -> 넥슨 사내카페, IPX 아르바이트 …):
# keep a candidate from these only when its title, company or listing card (ctx: company + industry) is game/entertainment related
GENERAL = {"JobKorea", "Saramin", "GreenJP"}
REL_RE = re.compile(r"게임|게이밍|game|gaming|ゲーム|游戏|e-?sports|e스포츠|엔터|entertain|エンタメ|娱乐|(?<![A-Za-z])IP(?![A-Za-z])|라이선|ライセンス|애니|アニメ|动漫|"
                    r"버추얼|VTuber|버튜버|웹툰|webtoon|만화|マンガ|漫画|캐릭터|キャラクター|굿즈|グッズ|피규어|フィギュア|아이돌|アイドル|K-?POP|음반|음악|공연|"
                    r"퍼블리싱|パブリッシ|현지화|로컬라이|ローカライズ|locali[sz]|라이브 ?서비스|스트리머|MCN|메타버스|언리얼|unreal|유니티|unity", re.I)


# game / IP companies whose names carry no game word (checked against company + listing card)
GAME_CO_RE = re.compile(r"반다이 ?남코|세가 ?퍼블리싱|(?<!다이스)세가(?!사미|지)|코에이 ?테크모|KOEI|스퀘어 ?에닉스|캡콤|닌텐도|Nintendo|소니 ?인터랙티브|Sony Interactive|유비소프트|Ubisoft|블리자드|사이게임즈|Cygames|애니메이트|무빅|Movic|굿스마일|Good ?Smile|대원 ?(미디어|씨아이)|학산문화사|서울미디어코믹스|디앤씨미디어|애니플렉스|크런치롤|엔픽셀|플레이위드|펄어비스|컴투스|위메이드|엔씨소프트|NHN ?(Link|게임|Games|빅풋|Bugs)|엔에이치엔링크|엔에이치엔벅스|데브시스터즈|라인게임즈|님블뉴런|조이시티|쿡앱스|하이브 ?IM|이엔피게임즈|나딕게임즈|스튜디오 ?비사이드|라프텔|애니맥스|투니버스|원스토어|코그노스피어|Cognosphere|호요버스|HoYoverse|미호요|miHoYo|그리프라인|GRYPHLINE|하이퍼그리프|Hypergryph|엘리멘타|Elementa|페이퍼게임즈|Papergames|인폴드|Infold|쿠로게임즈|Kuro ?Games|빌리빌리|bilibili|넷이즈|NetEase|요스타|Yostar|선본|Sunborn|릴리스 ?게임즈|Lilith|퍼펙트 ?월드|Perfect World|텐센트|Tencent|레벨 ?인피니트|Level Infinite|37 ?게임즈|37GAMES|4399|엑스디 ?글로벌|X\.?D\. ?Global|즈롱|Zlongame|펀플러스|FunPlus|블루포치|Bluepoch|문톤|Moonton|하오플레이|룽청|클로버게임즈|만쥬|Manjuu|"
                        r"넥슨(?:게임즈|코리아)|NEXON|네오플|엔씨소프트|NCSOFT|넷마블|크래프톤|Krafton|스마일게이트|펄어비스|카카오게임즈|컴투스|위메이드|데브시스터즈|시프트업|"
                        r"네오위즈|그라비티|웹젠|라이엇|Riot|블리자드|Blizzard|Electronic Arts|EA Korea|111퍼센트|슈퍼센트|넵튠|베이글코드|드림에이지|하이브|HYBE|위버스|"
                        r"SM엔터|JYP|YG엔터|CJ ENM|씨제이이엔엠|라프텔|Laftel|리디|RIDI|태피툰|Tappytoon|콘텐츠퍼스트|키다리|레진|Lezhin|모드하우스|메이크스타|"
                        r"サイバーエージェント|CyberAgent|バンダイ|BANDAI|セガ|SEGA|コナミ|KONAMI|スクウェア|SQUARE ENIX|カプコン|CAPCOM|KADOKAWA|アニプレックス|Aniplex|"
                        r"ANYCOLOR|にじさんじ|COVER|ホロライブ|hololive|DMM|Cygames|ミクシィ|MIXI|DeNA|グリー|GREE|KLab|Aiming|Yostar|HoYoverse|miHoYo|NetEase|Tencent", re.I)


MMO_RE = re.compile(r"\bMMO|오딘|ODIN|발할라|리니지|Lineage|아키에이지|ArcheAge|アーキエイジ|나이트 ?크로우|Night ?Crows|로한|ROHAN|(?<![가-힣A-Za-z])롬(?![가-힣])|뮤 ?(오리진|온라인|모나크)|MU ?(Origin|Online|Monarch)|R2M|에오스|히트 ?2|HIT ?2|아레스|미르 ?(4|M)|MIR ?(4|M)|레이븐 ?2|프라시아|아이온|AION|쓰론 ?앤 ?리버티|THRONE AND LIBERTY|TL ?(사업|운영|라이브)|로스트 ?아크|Lost ?Ark|검은 ?사막|Black ?Desert|이미르|Ymir|라그나로크|Ragnarok|ラグナロク|메이플 ?스토리|MapleStory|바람의 ?나라|데카론|엘리온|블레스 ?언리쉬드|아스달|RF 온라인|던전앤파이터 ?모바일 ?MMO", re.I)


def in_scope(c):
    if c.get("src") == "Wanted" and (c.get("q") or "") in ("게임", "서브컬처"):
        return True   # Wanted's own search matches these against the company's industry too
    if c.get("src") not in GENERAL | {"Wanted"}:
        return True
    t = " ".join(str(c.get(k) or "") for k in ("title_original", "company", "ctx", "raw"))
    return bool(REL_RE.search(t) or GAME_CO_RE.search(" ".join(str(c.get(k) or "") for k in ("company", "ctx"))))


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


REGION = r"(?:서울|경기|인천|부산|대구|대전|광주|울산|세종|강원|충북|충남|전북|전남|경북|경남|제주|전국|아시아|해외|미국|일본|중국)"


def company_of(c):
    """company name for listings that only carry it in the card text (GameJob: before the title, JobKorea: after it)"""
    if c.get("company"):
        return c["company"]
    ctx, t = re.sub(r"\s+", " ", c.get("ctx") or "").strip(), re.sub(r"\s+", " ", c.get("title_original") or "").strip()
    if not ctx or not t or t not in ctx:
        return ""
    if c.get("src") == "GameJob":
        name = ctx[:ctx.index(t)].strip()
    elif c.get("src") == "JobKorea":
        m = re.match(r"\s*(.+?)\s+" + REGION + r"\b", ctx[ctx.index(t) + len(t):])
        name = m.group(1) if m else ""
    else:
        name = ""
    name = re.sub(r"^\(?주\)|^㈜|㈜$|\(주\)$|주식회사\s*", "", name).strip()
    return name if 1 < len(name) <= 40 else ""


def _watch_index():
    try:
        out = []
        for w in json.loads((DATA / "watch.json").read_text("utf-8")):
            for part in re.split(r"\s*[()/]\s*", w.get("name") or ""):
                part = part.strip()
                if len(part) >= 2:
                    out.append((re.sub(r"\s+", "", part).lower(), w["id"], w["name"]))
        return out
    except Exception:
        return []


WATCH_IX = _watch_index()


def company_id_of(name):
    n = re.sub(r"\s+", "", name or "").lower()
    if not n:
        return ""
    for key, wid, _ in WATCH_IX:
        if key == n or (len(key) >= 3 and (n.startswith(key) or key.startswith(n) and len(n) >= 3)):
            return wid
    return ""


def make_job(c, ai):
    if not c.get("company"):
        c = {**c, "company": company_of(c)}
    if not c.get("company_id") and c.get("company"):
        c = {**c, "company_id": company_id_of(c["company"])}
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

    n0 = len(cands)
    cands = [c for c in cands if not NOT_RE.search(c.get("title_original") or "") and in_scope(c)]
    # Lineage-style games and MMORPGs: never collected (same list as LINLIKE_RE in tools/gk_ui.js)
    cands = [c for c in cands if not MMO_RE.search(" ".join(str(c.get(k) or "") for k in ("title_original", "title", "game")))]
    # postings that can never score well (tools/pwa_prune.py): far work places are skipped right here,
    # native-language and 5+ year postings after their text is read (prune below)
    sys.path.insert(0, str(ROOT / "job-radar" / "tools"))
    import pwa_prune
    nf = len(cands); cands = [c for c in cands if not pwa_prune.is_far(c)]
    print(f"far work place: {nf} -> {len(cands)}")
    print(f"scope filter: {n0} -> {len(cands)}")
    if len(cands) > MAX_NEW:
        print(f"WARNING: {len(cands)} candidates, only {MAX_NEW} kept (JR_MAX_NEW)")
    cands = sorted(cands, key=lambda c: not c.get("ko"))[:MAX_NEW]
    for c, t in zip(cands, mt([c.get("title_original") or "" for c in cands])):
        c["_mt"] = t
    added = []
    for c in cands:
        jid, j = make_job(c, None)
        if jid in byid:
            continue
        byid[jid] = {"id": jid, **j}; added.append(byid[jid])

    out = list(byid.values())
    (DATA / "jobs.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), "utf-8")
    meta = json.loads((DATA / "meta.json").read_text()) if (DATA / "meta.json").exists() else {}
    meta.update(finished_at=NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), status="완료", last_status="완료", by="actions", ai="free",
                added=len(added), closed=closed)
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
    # full posting text + Korean translation + images for the new postings (data/body/<id>.json, see tools/pwa_bodies.py)
    if added:
        r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "pwa_bodies.py"), "--ids", ",".join(j["id"] for j in added)],
                           cwd=ROOT, capture_output=True, text=True, timeout=2400)
        print("bodies:", (r.stderr or "").strip()[-300:])
        # image-only postings: OCR their text (tesseract, installed by the workflow) and translate
        r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "pwa_bodies.py"), "--ocr", "--ids", ",".join(j["id"] for j in added)],
                           cwd=ROOT, capture_output=True, text=True, timeout=1800)
        print("ocr:", (r.stderr or "").strip()[-200:])
        # language requirements from the full text (data/jobs.json reqs, auto:true)
        r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "lang_reqs.py"), "--ids", ",".join(j["id"] for j in added)],
                           cwd=ROOT, capture_output=True, text=True, timeout=600)
        print("lang:", (r.stdout or "").strip()[-200:])
    # Korean titles for non-Korean postings (data/titles_ko.json), free MT
    r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "pwa_bodies.py"), "--titles"], cwd=ROOT, capture_output=True, text=True, timeout=900)
    print("titles:", (r.stderr or "").strip()[-200:])
    print("prune:", pwa_prune.prune())
    # keep jobs.json small: posting text the phone app already has in data/body/ (tools/pwa_slim.py)
    r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "pwa_slim.py")], cwd=ROOT, capture_output=True, text=True, timeout=300)
    print("slim:", (r.stdout or r.stderr or "").strip()[-200:])
    # CBT / beta-test sign-ups from KR + JP game news (data/tests.json), MMORPGs skipped
    r = subprocess.run([sys.executable, str(ROOT / "job-radar" / "tools" / "collect" / "tests_collect.py")], cwd=ROOT, capture_output=True, text=True, timeout=300)
    print("tests:", (r.stderr or "").strip()[-200:])


if __name__ == "__main__":
    main()
