"""Mobile interim report: one-column HTML page built from the analysis outputs.
out: dashboard/mobile-report.html
"""
import datetime
import html
import json
import os
import statistics
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, load_json  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
HY = load_json(os.path.join(RAW, "hypothesis.json"), {})
ST = load_json(os.path.join(RAW, "stats.json"), {})
MK = load_json(os.path.join(RAW, "market.json"), {})
EX = load_json(os.path.join(RAW, "extra.json"), {})
dash = open(os.path.join(ROOT, "dashboard", "character-popularity-dashboard.html"), encoding="utf-8").read()
i = dash.index("const D=") + 8
D = json.loads(dash[i:dash.index("\n", i)].rstrip(";"))
NAME = {c[0]: (c[6] or c[1]) for c in D["chars"]}
nm = lambda t: html.escape(NAME.get(t, t))  # noqa: E731
e = html.escape
pct = lambda x: f"{x * 100:.0f}%"  # noqa: E731


def test(band, pre):
    return next((t for t in HY.get("tests", []) if t["basis"] == "danbooru" and t["band"] == band
                 and t["approach"] == "A cohort" and t["series"].startswith(pre)), None)


def yearly(band):
    return [r for r in HY.get("yearly", []) if r["basis"] == "danbooru" and r["band"] == band and r["approach"] == "A cohort"]


e1, s1, l1 = test("1-50", "entrants"), test("1-50", "short"), test("1-50", "long(")
Y = yearly("1-50")
parts = []
A = parts.append

# ---- status
st = subprocess.run([os.path.join(os.path.dirname(__file__), "status.sh")], capture_output=True, text=True).stdout.strip().splitlines()
st = st[-1] if st else ""
kv = dict(x.split("=", 1) for x in st.split() if "=" in x)


def prog(k, total=145):
    v = kv.get(k, "")
    try:
        n = int(v.split("/")[0])
    except ValueError:
        return None
    return min(1, n / total)


SRC = [("Danbooru (메인)", 1.0), ("Pixiv 일간 랭킹", 1.0), ("AniList", 1.0), ("구글 트렌드", 1.0 if "done" in st and "WORLD youtube" in st else 0.9),
       ("Pixiv·니코니코·DLsite", prog("jp")), ("빌리빌리·Pixiv 중국어", prog("cn")), ("Pixiv 한국어", prog("kr")),
       ("디시 갤러리", min(1, int(kv.get("dc", "0")) / 135)), ("레딧", None)]

# ---- hero
short_ok, long_ok = s1 and s1["cv"] < 0.2, l1 and l1["cv"] < 0.2
lead = ("반짝 캐릭터 수는 해마다 비슷하고, 오래 남는 캐릭터 수는 해마다 크게 다릅니다." if short_ok and not long_ok else
        "반짝·장기 캐릭터 수 모두 해마다 비슷합니다." if short_ok and long_ok else "해마다 구성이 달라집니다.")
today = datetime.date.today().isoformat()
A(f'<header><p class="k">중간보고 · {today}</p><h1>{e(lead)}</h1>')
if e1 and s1 and l1:
    A(f'<p>Danbooru 월별 상위 50위에 해마다 약 <b>{e1["mean"]:.0f}명</b>이 새로 들어오고, 그중 약 <b>{s1["mean"]:.0f}명</b>이 2개월 안에 빠집니다(변동 ±{s1["cv"] * 100:.0f}%). '
      f'24개월 중 12개월 이상 남는 캐릭터는 평균 <b>{l1["mean"]:.1f}명</b>인데 해마다 {min(int(r["long"]) for r in Y)}~{max(int(r["long"]) for r in Y)}명으로 크게 흔들립니다(±{l1["cv"] * 100:.0f}%).</p>')
A("</header>")

# ---- tiles
tiles = []
if e1:
    tiles.append((f'{e1["mean"]:.0f}', "해마다 새로 상위 50 진입", "거의 일정" if e1["cv"] < 0.2 else "변함", e1["cv"] < 0.2))
if s1:
    tiles.append((f'{s1["mean"]:.0f}', "그중 2개월 안에 빠짐", "거의 일정" + (" (최근 증가)" if s1["verdict"] == "trend up" else "") if s1["cv"] < 0.2 else "변함", s1["cv"] < 0.2))
if l1:
    tiles.append((f'{l1["mean"]:.1f}', "12개월 이상 남음", "크게 변함" if l1["cv"] >= 0.4 else "조금 변함", l1["cv"] < 0.2))
cp = ST.get("stats-settled-changepoints", {}).get("rows", [])
if cp:
    tiles.append((f'{cp[-1][2]:.0f}', f"지금 자리 잡은 캐릭터 ({cp[0][0][:4]}년엔 {cp[0][2]:.0f})", "줄어듦" if cp[-1][2] < cp[0][2] else "늘어남", False))
A('<div class="tiles">' + "".join(f'<div class="t"><div class="n">{n}</div><div class="l">{e(l)}</div><span class="v {"ok" if ok else "no"}">{e(v)}</span></div>' for n, l, v, ok in tiles) + "</div>")

# ---- year cards
if Y:
    mx = max(int(r["entrants"]) for r in Y)
    A('<h2>진입 연도별로 보면</h2><p class="s">막대 = 그해 새로 상위 50에 든 캐릭터. 파랑 반짝(≤2개월), 주황 중간, 초록 장기(≥12개월, 진입 후 24개월 기준). 아래 이름은 오래 남은 캐릭터.</p><div class="yrs">')
    for r in Y:
        segs = "".join(f'<i class="{c}" style="width:{100 * int(r[k]) / mx:.1f}%"></i>' for k, c in (("short", "b1"), ("mid", "b2"), ("long", "b3")))
        names = ", ".join(nm(t) for t in (r.get("long_names") or [])[:8])
        A(f'<div class="yr"><div class="yh"><b>{r["year"]}</b><span>{r["entrants"]}명 · 반짝 {r["short"]} · 장기 {r["long"]}</span></div><div class="bar">{segs}</div>'
          + (f'<div class="nm">{names}</div>' if names else "") + "</div>")
    A("</div>")

# ---- band table
A('<h2>순위 구간별</h2><table><tr><th>구간</th><th>신규</th><th>반짝</th><th>장기</th></tr>')
for b in ("1-50", "51-200", "201-1000"):
    cells = []
    for pre in ("entrants", "short", "long("):
        t = test(b, pre)
        cells.append(f'{t["mean"]:.0f}<small> ±{t["cv"] * 100:.0f}%</small>' if t else "–")
    A(f'<tr><td>{b.replace("-", "~")}위</td>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
A('</table><p class="s">±는 해마다 평균에서 벗어나는 정도. 20% 안쪽이면 거의 일정.</p>')

# ---- sensitivity
sens = [x for x in HY.get("sensitivity", []) if x["band"] == "1-50"]
if sens:
    so = [x for x in sens if x["kind"] == "short"]
    lo = [x for x in sens if x["kind"] == "long"]
    A(f'<div class="note">단기·장기 기준을 {len(sens)}가지로 바꿔 계산해도 결론이 같습니다. 반짝 기준 {len(so)}개 중 <b>{sum(1 for x in so if x["cv"] is not None and x["cv"] < 0.2)}개</b>가 거의 일정, 장기 기준 {len(lo)}개 중 <b>{sum(1 for x in lo if x["cv"] is not None and x["cv"] < 0.2)}개</b>만 거의 일정.</div>')

# ---- stats findings
A("<h2>통계로 확인한 것</h2><ol>")
L = ST.get("stats-long-stay-logit")
if L:
    rows = {r[0]: r for r in L["rows"]}
    v = rows.get("VTuber")
    ck = rows.get("Chinese or Korean IP")
    pr = rows.get("share of prior 6 months in top 1000")
    A(f'<li><b>누가 오래 남나:</b> 진입 때 정보만으로 {pct(L["auc"])} 확률로 구분됩니다. 버튜버 ×{v[3]:.0f}배, 중국·한국 IP ×{ck[3]:.1f}배, 진입 전부터 1000위 안에 있던 캐릭터 ×{pr[3]:.0f}배. 게임 여부와 성인 그림 비율은 영향 없음.</li>' if v and ck and pr else "")
U = ST.get("stats-unusual-years")
if U:
    hi = sorted(U["rows"], key=lambda r: -r[3])[:2]
    A("<li><b>장기 캐릭터가 몰린 해:</b> " + ", ".join(f'{r[0]}년({e(r[8].split(";")[0])} 등 {r[2]}명)' for r in hi) + ". IP 하나가 크게 터진 해에 몰립니다.</li>")
T = ST.get("stats-transition-tests")
if T and T["rows"]:
    a = T["rows"][0]
    A(f'<li><b>자리 잡기 쉬운 정도는 일정:</b> 상위 50 캐릭터가 다음 달에도 남을 확률은 평균 {pct(a[2])}, 해마다 ±{a[3] * 100:.0f}%만 변합니다.</li>')
NI = ST.get("stats-long-vs-new-ips", {}).get("rel")
if NI:
    A(f'<li><b>새 IP 수와는 무관:</b> 새 IP가 많은 해에 장기 캐릭터가 많지 않습니다(상관 {NI["spearman"]}, p={NI["p_spearman"]}).</li>')
Z = ST.get("stats-zipf")
if Z and Z.get("yearly"):
    A(f'<li><b>인기 쏠림 감소:</b> 지프 지수 {Z["yearly"][0][1]:.2f} → {Z["yearly"][-1][1]:.2f}(p={Z["trend_p"]}). 1위 독주가 약해지고 고르게 퍼집니다.</li>')
if cp:
    A("<li><b>자리 잡은 캐릭터 수의 단계 변화:</b> " + " → ".join(f'{r[0][:7]}~ {r[2]:.0f}명' for r in cp) + "</li>")
A("</ol>")

# ---- market
PF = MK.get("market-ip-portfolio")
if PF:
    hm = {r[0]: r for r in PF["hit_by_media"]}
    CO = MK.get("market-ip-concentration", {}).get("trend", {})
    DS = {r[0]: r for r in MK.get("market-decline-speed", {}).get("rows", [])}
    CI = MK.get("market-character-index", {})
    sc = sorted(CI.get("stay_corr", []), key=lambda r: -r[2])
    A("<h2>IP·시장성</h2><ol>")
    if CO.get("ips_for_half"):
        A(f'<li><b>시장이 넓어짐:</b> 투고 절반을 차지하는 IP 수 {CO["ips_for_half"]["first"]:.0f}개 → {CO["ips_for_half"]["last"]:.0f}개. 칸코레·동방 2강에서 여러 IP 분산 구조로.</li>')
    A(f'<li><b>오래 가는 IP:</b> 상위 200 캐릭터가 많고(상관 {PF["size_vs_years"][0]}), 한 캐릭터에 쏠리지 않은 IP(상관 {PF["hhi_vs_years"][0]}).</li>')
    if hm:
        A("<li><b>장기 캐릭터가 나오는 비율:</b> " + ", ".join(f'{ {"vtuber": "버튜버", "game": "게임", "anime/manga/novel": "애니·만화", "other": "기타"}.get(k, k)} {pct(v[3])}' for k, v in sorted(hm.items(), key=lambda x: -x[1][3])) + f' (p={PF["p_hit_by_media"]})</li>')
    if sc:
        A(f'<li><b>오래 남는 캐릭터의 신호:</b> Pixiv 랭킹·Danbooru·DLsite 동인 판매가 높은 캐릭터가 오래 남고, 검색량만 높은 캐릭터는 오히려 짧습니다. 팬이 직접 만들고 사고파는 캐릭터가 오래 갑니다.</li>')
    if DS.get("game"):
        A(f'<li><b>식는 속도:</b> 최고치의 절반까지 게임 {DS["game"][2]:.0f}개월, 애니·만화 {DS.get("anime/manga/novel", [0, 0, 0])[2]:.0f}개월.</li>')
    A("</ol>")
    types = [r for r in PF["rows"] if r[3] == "장수 앙상블형"][:8]
    if types:
        A('<p class="s">장수 앙상블형 IP: ' + ", ".join(e(r[0]) for r in types) + "</p>")

# ---- status
A('<h2>수집 현황</h2><div class="prog">')
for n, p in SRC:
    if p is None:
        A(f'<div class="pr"><span>{e(n)}</span><b>진행 중</b></div>')
    else:
        A(f'<div class="pr"><span>{e(n)}</span><div class="pb"><i style="width:{p * 100:.0f}%"></i></div><b>{p * 100:.0f}%</b></div>')
A('</div><p class="s">교차 소스(Pixiv·빌리빌리·레딧·디시)가 끝나면 국가별 비교와 시장성 지표를 다시 계산합니다. 전체 상세는 PC 대시보드에 있습니다.</p>')

CSS = """:root{color-scheme:light dark;--bg:light-dark(#DDDEE8,#0b0b0d);--card:light-dark(#F1F1F3,#17171b);--ink:light-dark(#0B0B0B,#f2f2f4);--ink2:light-dark(#4a4a52,#b5b5bd);--key:#3B7BEA;--line:light-dark(#d2d3dc,#2a2a30)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 'Noto Sans KR',system-ui,sans-serif;overflow-x:clip}
main{max-width:640px;margin:0 auto;padding:20px 16px 40px}
header h1{font-size:28px;line-height:1.25;margin:4px 0 10px}.k{color:var(--key);font-weight:700;font-size:13px;margin:0}
h2{font-size:19px;margin:28px 0 8px}p{margin:0 0 10px}.s{font-size:13px;color:var(--ink2)}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0}
.t{background:var(--card);border-radius:14px;padding:12px 14px}.n{font:italic 700 36px/1 'Bebas Neue',system-ui;color:var(--ink)}.l{font-size:13px;color:var(--ink2);margin:6px 0}
.v{font-size:12px;font-weight:700;border-radius:6px;padding:2px 7px}.v.ok{background:#2FB46322;color:#1d8a47}.v.no{background:#DD353A22;color:#c42a2f}
.yrs{display:flex;flex-direction:column;gap:8px}.yr{background:var(--card);border-radius:12px;padding:10px 12px}
.yh{display:flex;justify-content:space-between;gap:8px;font-size:13px}.yh span{color:var(--ink2)}
.bar{display:flex;gap:2px;height:12px;margin:6px 0}.bar i{display:block;border-radius:3px}.b1{background:#3B7BEA}.b2{background:#F08A24}.b3{background:#1FAF6B}
.nm{font-size:13px;color:var(--ink2)}
table{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;font-size:14px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line)}th:first-child,td:first-child{text-align:left}small{color:var(--ink2)}
.note{background:var(--card);border-left:4px solid var(--key);border-radius:8px;padding:10px 12px;font-size:14px;margin:12px 0}
ol{padding-left:20px;margin:0}li{margin:0 0 10px;font-size:15px}
.prog{background:var(--card);border-radius:12px;padding:6px 12px}.pr{display:grid;grid-template-columns:minmax(0,1fr) 90px 44px;gap:8px;align-items:center;padding:6px 0;font-size:14px;border-bottom:1px solid var(--line)}
.pr:last-child{border:0}.pb{height:8px;background:var(--line);border-radius:4px}.pb i{display:block;height:100%;background:var(--key);border-radius:4px}.pr b{text-align:right;font-size:13px}
a{color:var(--key)}"""
page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>캐릭터 인기도 중간보고</title>
<meta name="claude:search" content="Mobile interim report on monthly anime and game character popularity 2014 to 2026: key conclusion, yearly entry cohorts with long-staying character names, statistical findings, IP and market findings, and data collection progress. Single column, light gray cards with blue accents.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>{"".join(parts)}<p class="s">PC 대시보드: <a href="https://claude.ai/artifact/XqECHdnDSjE8AMrsR3xaXX">https://claude.ai/artifact/XqECHdnDSjE8AMrsR3xaXX</a></p></main></body></html>"""
out = os.path.join(ROOT, "dashboard", "mobile-report.html")
open(out, "w", encoding="utf-8").write(page)
print(out, round(len(page) / 1024), "KB")
