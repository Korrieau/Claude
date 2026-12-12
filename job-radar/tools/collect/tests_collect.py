#!/usr/bin/env python3
"""Daily CBT / beta-test sign-ups from Google News RSS (KR + JP), into job-radar/pwa/data/tests.json.

Free, no key. One entry per game (name taken from the quotes in the headline). MMORPG / Lineage-style games are
skipped (MMO_RE from actions_collect). Entries found by this script carry "src":"news" and drop out 30 days after
they were first seen; hand-written entries are never touched.
"""
import datetime, email.utils, hashlib, html, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "job-radar" / "pwa" / "data" / "tests.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from actions_collect import MMO_RE  # noqa: E402

QUERIES = [("CBT 모집 게임", "ko", "KR"), ("테스터 모집 게임 베타", "ko", "KR"), ("비공개 테스트 참가자 모집", "ko", "KR"),
           ("クローズドβテスト 参加者募集", "ja", "JP"), ("CBT 参加者募集 ゲーム", "ja", "JP")]
WANT = re.compile(r"CBT|β|ベータ|베타|테스터|비공개 ?테스트|クローズド|テスト参加", re.I)
SIGNUP = re.compile(r"모집|신청|募集|受付|사전 ?등록", re.I)
EVENT = re.compile(r"(TGA|G-?STAR|지스타|BIC|TGS|東京ゲームショウ|ゲームショウ|Game Awards|게임스컴|gamescom)", re.I)
QUOTE = re.compile(r"[‘'\"“「『《](.{2,40}?)[’'\"”」』》]")


def rss(q, hl, gl):
    url = ("https://news.google.com/rss/search?q=" + urllib.parse.quote(q + " when:14d")
           + f"&hl={hl}&gl={gl}&ceid={gl}:{hl}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    x = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        g = lambda t: html.unescape((re.search(rf"<{t}>(.*?)</{t}>", it, re.S) or [None, ""])[1]).strip()
        yield g("title"), g("link"), g("pubDate")


def slug(s):
    return re.sub(r"[^0-9a-z가-힣ぁ-んァ-ヶ一-龯]+", "-", s.lower()).strip("-")[:60]


def main():
    tests = json.loads(OUT.read_text("utf-8")) if OUT.exists() else []
    today = datetime.date.today()
    tests = [t for t in tests if t.get("src") != "news"
             or (today - datetime.date.fromisoformat(t.get("added", today.isoformat()))).days <= 30]
    have = {slug(t.get("game", "")) for t in tests}
    names = [n.lower() for t in tests for n in [re.split(r"[:：(（]", t.get("game", ""))[0].strip()] + t.get("aliases", []) if len(n.strip()) >= 2]
    new = 0
    for q, hl, gl in QUERIES:
        try:
            items = list(rss(q, hl, gl))
        except Exception as e:  # one feed failing must not stop the others
            print("tests feed failed:", q, e, file=sys.stderr)
            continue
        for title, link, pub in items:
            head = re.sub(r"\s+-\s+[^-]+$", "", title)  # drop " - outlet"
            if not (WANT.search(head) and SIGNUP.search(head)) or MMO_RE.search(head):
                continue
            if any(n in head.lower() for n in names):  # already listed (any language)
                continue
            qs = [q.strip() for q in QUOTE.findall(head) if not EVENT.match(q.strip())]
            if not qs:
                continue
            game = qs[0]
            k = slug(game)
            if not k or k in have:
                continue
            try:
                d = email.utils.parsedate_to_datetime(pub).date().isoformat()
            except Exception:
                d = today.isoformat()
            co = head.split(",")[0].strip() if "," in head[:20] else ""
            tests.append({"id": "n-" + hashlib.md5(k.encode()).hexdigest()[:10], "game": game, "kind": "CBT", "company": co if len(co) <= 15 else "",
                          "platform": "", "start": d, "end": None, "url": link, "note": head, "added": today.isoformat(),
                          "src": "news"})
            have.add(k); names.append(re.split(r"[:：(（]", game)[0].strip().lower())
            new += 1
    OUT.write_text(json.dumps(tests, ensure_ascii=False, indent=0), "utf-8")
    print("tests", len(tests), "new", new, file=sys.stderr)


if __name__ == "__main__":
    main()
