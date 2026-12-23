# job-radar 데이터 갱신 방법

- 앱 주소: https://claude.ai/artifact/7BgqVVRH6AbAXK7dsHK8Vg (본인만 열람·수정 가능)
- 데이터 위치: 앱 안의 데이터베이스 (컬렉션 5개)
- 갱신 방법 (지금): Claude에게 "공고 채워줘", "이 링크 공고 추가해줘"라고 요청 → Claude가 검색하고 정리해서 바로 넣음
- 갱신 방법 (나중, A 단계): n8n → 구글 시트. 열 이름은 아래 표와 같게 맞춤
- 시트로 옮기기: 공고 탭 오른쪽 위 **CSV** 버튼 → 구글 시트에서 가져오기

---

## 컬렉션 구조

### jobs (공고 1개 = 문서 1개)
| 필드 | 뜻 | 예시 |
|---|---|---|
| company_id / company | 회사 키 / 회사 이름 | epid / 에피드게임즈 |
| game | 대표 게임 | 트릭컬 리바이브 |
| title | 공고 제목 | [트릭컬 리바이브] 글로벌 사업PM 추가 모집 |
| job_type | 공고 종류 (색이 바뀜) | bizpm, publish, service, design, local, mkt, ip |
| country | 국가 | KR, JP, CN, US |
| tags | 태그 목록 | 서브컬처, 정규직 |
| career_req / min_years_months | 경력 조건 글 / 최소 경력(개월) | 무관 / 0 |
| deadline / deadline_date | 마감 글 / 마감일 | 채용시 마감 / null |
| posted, added, checked | 등록일, 앱에 넣은 날, 확인한 날 | 2026-10-27 |
| url / apply_url | 원문 / 회사 지원 페이지 | |
| summary | 카드에 보이는 2줄 요약 | |
| duties, quals, prefs, conditions | 담당 업무, 지원 자격, 우대 사항, 근무 조건 (외국어 공고는 한글 번역) | |
| reqs | 적합도 계산용 조건 목록 (아래) | |
| needs | 지원에 필요한 스탯 (title, detail) | |

| lite / raw / title_original | 자동 수집 공고 표시 / 원문 전체(번역 전) / 원래 제목. lite 공고는 duties가 비어 있고 앱이 원문을 펼쳐 보여줌 | |

**reqs 한 줄**: `kind`(must 필수 / plus 우대), `text`, `status`(ok / part / no / ask), `reason`.
내 스펙과 연결되는 조건은 `rule`을 붙이면 앱이 바로 다시 계산함:
- 언어: `{"type":"lang","any":["ja","zh"],"min":"원어민"}`
- 해외 출장: `{"type":"travel"}` / 해외 근무: `{"type":"overseas"}`
- 그 외 `status:"ask"` 조건은 앱에서 "있음 / 조금 있음 / 없음" 버튼으로 답함 → `profile.answers["q:조건 텍스트"]`에 저장, 같은 텍스트 조건 전체에 반영
- 홈 "답할 질문"에 답이 없는 조건이 공고 수 많은 순으로 뜸

### companies (회사 1개 = 문서 1개)
name, address, size, titles, work, benefits_posting, benefits_other, sources, checked

### tests (CBT·베타테스트 1개 = 문서 1개)
game, company, kind(CBT/베타), platform, start, end(모집 마감일), test_period, region, url, note, tone(색: job_type 값 중 하나)

### profile/me (내 스펙)
lang(en, ko, ja, zh: 못 함 / 학습 중 / 기초 / 일상 회화 / 비즈니스 / 원어민), learn, travel, overseas, place, career, notes, answers
앱의 "내 스펙" 탭에서 바꾸면 여기에 저장됨

### status (공고별 지원 상태)
문서 이름 = 공고 id. status(관심 / 지원함 / 결과 대기 / 종료), updated

---

## 적합도 계산
- 상한 규칙 (앱): 필수 언어 부족이면 요구 수준별 최대 원어민급 20 · 업무 45 · 회화 55 · 기초 65점 (한국어도 함께 요구하면 +15), 경력 부족이면 차이에 따라 75/55/40/25점, 둘 다면 5점 더 깎음.
- 언어 조건이 데이터에 없어도 공고 원문이 일본어·중국어면 그 언어 비즈니스 수준을 필수로 봄 (한국어 공고는 제외).
- 연차가 `min_years_months`에 없으면 본문의 "N년 이상/N年以上/N+ years" (우대·歓迎 문구는 제외)를 쓰고, 경력 조건이 비어 있을 때만 직급(시니어·리드 4년, 디렉터·부장 7년)으로 추정함. 수집 때 `min_years_months`를 꼭 채울 것.
필수 조건 60점 + 우대 조건 30점 + 경력 조건 10점. 충족은 만점, 일부는 절반, 부족과 확인 필요는 0점.
"확인 필요"가 모두 충족될 때의 최대 점수를 같이 표시.

### news (홈 화면 "주요 소식" 1건 = 문서 1개)
| 필드 | 뜻 |
|---|---|
| kind | job(신규 공고), deadline(마감 임박), industry(업계 소식), hiring(채용 동향), test(테스트), update |
| date | 소식 날짜 |
| title / body | 제목 / 2~3줄 요약 |
| job_id 또는 url | 앱 안 공고로 연결하거나, 외부 원문(https) 또는 앱 화면(#tests 등)으로 연결 |
| source | 출처 |
| pin | true면 맨 앞에 고정 |

마감 14일 이내 공고는 앱이 자동으로 "마감 임박" 소식을 만듦 (따로 저장하지 않음).

### watch (추적 회사 1곳 = 문서 1개, 문서 id = companies·jobs의 company_id와 같음)
| 필드 | 뜻 |
|---|---|
| name, category(game·vtuber·ip·goods·webtoon·platform), category_label, country | 기본 정보 |
| careers_url / candidate_urls | 확인된 채용 페이지 / 확인 못 한 후보 주소 |
| method | api(채용 시스템 데이터), page(채용 페이지 확인), page+gamejob, gamejob(게임잡으로 추적), wanted(원티드로 추적), manual(자동 접속 불가) |
| logo / minor | 로고 이미지(240x120 PNG data URI) / 중소 회사 표시 |
| ip_focus | IP 사업 관련 회사 (우선 표시) |
| open_count | 마지막 확인 때 채용 페이지의 관련 공고 수 (모르면 null) |
| new_count / closed_count | 마지막 확인에서 새로 생긴 / 내려간 공고 수 |
| last_checked, history | 마지막 확인일, [{date, open, new, closed}] 기록 (최근 30개) |

### jobs 추적 필드
- `closed: true` + `deadline: "공고 내려감 (확인 날짜)"`: 공고가 내려감. 삭제하지 않음
- `added`: 처음 발견한 날 (3일 이내면 앱에 NEW 표시)

---

## 묶음(pack) 컬렉션
- `jobpacks/pNNN` = `{items:{<job id>: <jobs 문서>}, updated}` (문서 1개당 170KB 이하). `watchpacks/wNNN`도 같은 형식.
- 앱은 jobs + jobpacks, watch + watchpacks를 합쳐서 보여줌. 같은 id가 단독 문서에도 있으면 단독 문서가 우선 → 공고 1건을 고칠 때는 `jobs/<id>`에 전체 문서를 쓰면 됨 (pack은 그대로 둬도 됨).
- 대량 추가는 새 pack 문서로 (쓰기 횟수 절약).
- lite 공고 중 지원 자격 목록이 없고 필수 조건도 없으면 앱이 점수를 70점으로 제한함.

## 수집 경로 (자동 추적용)
| 경로 | 방법 |
|---|---|
| miHoYo | jobs.mihoyo.com을 브라우저로 연 뒤 페이지 안에서 `ats.openout.mihoyo.com/ats-portal/v1/job/list`·`/job/info` POST |
| HoYoverse | `api.ashbyhq.com/posting-api/job-board/hoyoverse` |
| Crunchyroll·NC America·크래프톤 | `boards-api.greenhouse.io/v1/boards/{crunchyroll,ncamerica,krafton}/jobs?content=true` |
| 텐센트 | `careers.tencent.com/tencentcareer/api/post/Query?keyword=...` / `ByPostId` (키워드: 二次元, 发行, 海外运营, IP, 周边 등) |
| 게임잡 (전체) | 브라우저로 게임잡 목록 페이지를 연 뒤 페이지 안에서 `POST /Recruit/_GI_Job_List/` body `page=N&condition%5Bmenucode%5D=&condition%5Btabcode%5D=1&direct=0&order=1&pagesize=100&tabcode=1` (N=1.. 빈 페이지까지, 전체 약 1,300건). 상세 meta description(경력·고용형태·마감), 로고 `//file.gamejob.co.kr/net/Corp/CoImage/LogoView?FN=` |
| 사람인 (국내 중소 회사) | `https://www.saramin.co.kr/zf_user/search/recruit?searchword=KW&recruitPageCount=100` curl 가능. `.item_recruit` 안 `.job_tit a`(rec_idx), `.corp_name a`, `.job_condition span`, `.job_date .date`, `.job_sector` |
| Green (일본 중소 회사) | Playwright로 `https://www.green-japan.com/search?keyword=KW&page=N`, 공고 링크 `/company/ID/job/JID`, 상세 페이지 본문 "仕事内容" 구간 (지원 자격은 로그인 필요) |
| 해외 중견 Greenhouse | riotgames, epicgames, scopely, 2k, roblox, twitch, neteasegames, hasbro, vizmedia, bungie / Lever: neowiz |
| 잡코리아 | `https://www.jobkorea.co.kr/Search/?stext=KW&tabType=recruit&Page_No=N` curl 가능. 카드 `[data-sentry-component=CardJob]`, 본문 `/Recruit/GI_Read_Comt_Ifrm?Gno=ID`, 로고 `imgs.jobkorea.co.kr` (Referer 필요) |
| GreetingHR 회사 페이지 | Playwright로 사이트를 열고 응답·`__NEXT_DATA__` 안의 `openingId`·`title`·`dueDate` 수집. 상세 `https://{사이트}/ko/o/{openingId}` 본문 텍스트. 사이트: careers.hybecorp.com, recruit.kakaogames.com, supercent / 111percent / antstudio / kstd-lezhin / epidgames `.career.greetinghr.com` |
| 시프트업 | `https://shiftup.co.kr/recruit/recruit.php?searchkey=&category=0` curl 한 번에 전체(약 200건). `<div class="recruit_list">` 블록마다 `status ing/end`, `<h4>` 제목, `<li>` 직무·연차·고용형태, `recruit_desc` 본문. career.shiftup.co.kr은 빈 페이지(사용하지 않음) |
| 스마일게이트 | careers.smilegate.com/apply/announce를 연 뒤 페이지 안에서 `POST /api/apply/announce/guest` (pageIndex, pageSize 50). 상세 `/apply/announce/view?seq=ID` |
| 쿠로게임즈 · 릴리스 (Feishu) | `https://kurogame.jobs.feishu.cn/index/position/list?current=N&limit=100`을 페이지마다 열고 `/api/v1/search/job/posts` 응답 수집 (요청 서명 때문에 직접 호출 불가). 상세 `/index/position/{id}/detail`. lilithgames도 같은 방식 |
| 하이퍼그리프 (Moka) | `https://jobs.hypergryph.com/apply/hypergryph/26325/#/jobs`를 Playwright로 열고 `button[data-page=N]`을 눌러 페이지마다 `a[href*="#/job/"]` 수집 (약 330건, API 응답은 암호화돼서 화면에서 읽음). 상세 `#/job/{id}` 본문의 "职位描述" ~ "申请职位" 구간 |
| HRMOS (일본) | `https://hrmos.co/pages/{회사}/jobs?page=N` curl로 목록 (`<a href=".../jobs/ID"> ... <h2>제목</h2>`), 상세도 curl. 회사: cover-corp, bravegroup, cygames, sega, square-enix, colopl, klab, gungho, sumzap, yostar, nexon(재팬), gree. ANYCOLOR는 recruit.anycolor.co.jp/career/ 에 있는 hrmos 링크로 수집 |
| axol (일본) | 목록 `job.axol.jp/{x}/c/{회사}/job/list` (도호는 `/public/job/list`), 상세 `/job/detail/ID`. 회사: toho(bx), sonymusic(hy, 애니플렉스 모회사), kadokawa(jn). "【社員紹介】" 붙은 공고는 중복이라 제외 |
| HERP / jobcan (일본) | 굿스마일 `herp.careers/v1/goodsmile`, Donuts `recruit.jobcan.jp/donuts/list/all/all/N` (게임사업부·ANYLAND만) |
| 페이퍼게임즈·빌리빌리·요스타(상하이) | (페이퍼게임즈는 수집 제외 — 2026-12-01 사용자 결정) 페이퍼게임즈 Feishu `papergames.jobs.feishu.cn/social/position/list?current=N&limit=100` (응답 수집), 빌리빌리 jobs.bilibili.com 페이지 안에서 `POST /api/srs/position/positionList` (pageSize 100, workTypeList ["3"]), 요스타 Moka `app.mokahr.com/social-recruitment/yostar/145292#/jobs` |
| NHN·SOOP·넥슨 아메리카·반다이남코 미국 | NHN `careers.nhn.com/v1/job-postings?page=0&size=200`, SOOP `recruit.sooplive.com/recruit_list.php`, 넥슨 아메리카 `careers.jobscore.com/careers/nexonamericainc`, 반다이남코 미국 Greenhouse `bandainamco` |
| 산바오 (Moka) | `jobs.sunborngame.com/social-recruitment/micateam/142158/#/` 홈에서 직무 분류(市场运营类·商务类·项目管理类·本地化类·产品策划类·质量管理类)를 하나씩 눌러 목록 수집 (페이지 넘김만으로는 일부 누락) |
| MIXI / DeNA | MIXI HERP `herp.careers/v1/mixigroup`, DeNA Green `green-japan.com/company/1324`, DeNA Games Tokyo HERP `herp.careers/v1/dgtrecruit` |
| KAMITSUBAKI (THINKR) | Wantedly `wantedly.com/companies/thinkr/projects` |
| 레벨 인피니트 | `levelinfinite.com/careers/` 목록(`a.career-item[data-index]`, 66건 전부 DOM에 있음)을 JS로 클릭해 팝업 본문 수집 |
| 스퀘어 에닉스 유럽 | Workable `POST apply.workable.com/api/v3/accounts/square-enix/jobs` |
| 넷이즈 게임즈 | `hr.163.com/job-list.html`을 열고 페이지 안에서 `POST /api/hr163/position/queryPage` {currentPage,pageSize:100} (전체 약 2,600건). productName이 网易游戏（互娱）·网易游戏（雷火）·网易元气·星间/烈酷工作室, firstPostTypeName이 市场·运营·产品·内容·项目管理·客服인 것만 |
| 엔씨소프트 | careers.ncsoft.com/apply/list 를 열어 첫 `/interface/apply/list` 요청의 헤더·본문을 잡은 뒤 page=2,3..로 같은 요청 반복 (pagesize 20 고정, 50으로 바꾸면 거부). 상세 `/apply/view/{jopenId}?companyId={regOpId}` (자주 빈 화면 → 재시도) |
| 만쥬 (벽람항로) | Feishu `ooia5293gn.jobs.feishu.cn/index/position/list` (career.manjuu.com 연결) |
| 넥슨 그룹 | careers.nexon.com은 Cloudflare 봇 차단 → 게임잡 전체 목록의 넥슨·넥슨게임즈·네오플·민트로켓·엔엑스쓰리 공고로 수집. "라이브(서비스) 기획자", "UX 분석가"는 포함 |
| 원티드 | 브라우저로 wanted.co.kr을 연 뒤 페이지 안에서 `/api/chaos/search/v1/position?query=...` 검색, `/api/v4/jobs/{id}` 상세 (curl은 차단됨) |

제외: 넷마블 계열, 디자인·아트·개발·QA·재무·인사 직군. 언어 때문에 거르지 않음.

## 로고 수집 순서
1. 게임잡 공고 페이지의 회사 로고 (LogoView)
2. 사람인 회사 페이지 `company-info/view?csn=` 의 og:image (주소에 logo가 있을 때만. 사람인 기본 이미지는 버림)
3. Green 회사 페이지 `alt="企業メインロゴ"` 이미지
4. 공식 사이트 apple-touch-icon / Google favicon (128px)
- 240x120 흰 바탕 PNG로 맞춰 `logo`에 저장. 앱은 watch 로고 → companies 로고 → 회사 이름 글자 순으로 표시.

## 중복 정리
- 같은 공고가 게임잡·사람인·원티드에 동시에 올라오는 경우가 많음. 회사명 앞 4글자 + 제목(공백·괄호·"모집/채용" 제거)이 같으면 하나만 남김 (게임잡 > 원티드 > 잡코리아 > 사람인 순).

## 공고 원문 (bodypacks)
- `bodypacks/bNNN` = `{items:{<job id>:{raw, duties?, quals?, prefs?, ocr?}}}` (문서 1개당 200KB 이하).
- 본문 주소: 게임잡·잡코리아 `/Recruit/GI_Read_Comt_Ifrm?gno=ID`, 사람인 `/zf_user/jobs/relay/view-detail?rec_idx=ID&rec_seq=0`, 해외 ATS는 상세 API의 본문.
- 본문 글자가 400자 미만이고 이미지가 있으면 `tesseract -l kor+eng --psm 4`로 이미지 글자를 읽어 `ocr:true`로 저장 (오타 가능).
- 제목 패턴(담당업무/자격요건/우대사항)으로 나눠 duties·quals·prefs에 넣음. 앱은 "공고 원문 전체"를 펼친 상태로 보여줌.
- 새 공고만 기존 pack 뒤에 새 pack으로 추가.
- **PWA(폰 앱)**: bodypacks는 PWA에 그대로 올리지 않음. DB 내보내기 폴더에 `bodypacks/`도 함께 받아 두면 `export_pwa.py`가 본문이 bodypacks에만 있는 공고(rb)에 원문 앞 600자 + 업무·자격·우대(각 10줄, 줄당 200자)를 `bx` 필드에 넣음 (상세 화면 표시 전용. raw·quals에 넣으면 적합도·필터 결과가 바뀌므로 넣지 않음). 이미 만든 jobs.json에만 넣을 때: `python3 job-radar/tools/export_pwa.py --fill-bodies <bodypacks 폴더>`. 이게 빠지면 PWA 상세가 요약 한 줄만 나오는 빈 화면이 됨.

## 번역 (tr)
- `tr/<job id>` = `{summary, duties, quals, prefs, at}`. 앱의 번역 버튼이 만들어 저장. 미리 채워둬도 됨.

## 회사 정보
- watch 문서 `info` = `{summary, size, founded, address, site}`. 사람인 `company-info/view?csn=` 의 `.company_summary`·`.company_details`에서 수집.

## 마감일
- 날짜가 보이면 항상 `deadline_date`(YYYY-MM-DD)를 채움. 게임잡·사람인 목록 날짜, 잡코리아 페이지 meta "마감일 : YYYY.MM.DD", 원티드 due_time, 해외 ATS 필드.
- "오늘마감/내일마감/D-3/~12/05" 같은 상대 표현은 수집한 날 기준으로 실제 날짜로 바꿔 저장.
- 날짜가 정말 없을 때만 `deadline`에 "상시채용" 또는 "채용시 마감".
- 앱은 `deadline_date`가 지난 공고를 자동으로 "마감됨" 처리해서 지원 가능 목록에서 뺌. 매일 추적 때는 마감·내려간 공고를 `closed:true`로 기록하고, 마감일이 바뀐 공고는 새 날짜로 고침.

## 회사별 점검 원칙
- 관심 회사(watch)마다 실제 채용 사이트(ATS)를 찾아 직접 수집. 채용 사이트를 모르면 홈페이지의 recruit/career/採用/招聘 링크를 따라가 ATS 주소를 찾음 (HRMOS, axol, HERP, jobcan, GreetingHR, Moka, Feishu, Greenhouse, Lever, Ashby, JobScore 등).
- 회사 공고가 0~2건이면 수집이 빠졌을 가능성부터 의심하고 회사 사이트를 확인.
- 카카오엔터테인먼트·데브시스터즈: GreetingHR 사이트 확인 결과 2026-11-24 기준 공개 공고 없음.

## 확인 못 하는 곳 (회사 사이트에서 직접 확인)
- 엔씨소프트 careers.ncsoft.com: 목록이 불안정하게 뜸 (게임잡 등으로 수집).
- 넥슨 careers.nexon.com·CareerCross(만쥬 재팬): Cloudflare 봇 차단. 서산쥐: 공식 채용 사이트 없음(위챗). 774 inc.·코단샤 USA·Aniplex USA·스튜디오비사이드·스텔라이브: 공개 공고 목록 없음.
- 애니메이트·코토부키야·무빅·세가 아메리카·Square Enix US(Workable): 사이트가 막혀 있거나 오류. 넥슨 career.nexon.com, 세가, KADOKAWA: 프록시에서 접속 차단. Cygames, 반다이남코: 403.

## 숨긴 회사·공고
- `profile/me`의 `hidden_cos`(회사 id 목록), `hidden_jobs`(공고 id 목록). 앱에서 사용자가 "이 회사 숨기기/이 공고 숨기기"로 저장.
- 매일 추적 때 `hidden_cos` 회사는 새 공고를 수집·추가하지 않고, 보고와 소식(news)에도 넣지 않음. `hidden_jobs`는 소식·보고에서 제외.

## 번역 묶음 (trpacks) — 매주
- `trpacks/tNNN` = `{items:{<job id>:{summary,duties,quals,prefs,at,by}}}`. 앱은 trpacks + tr(앱 번역 버튼 결과)를 합쳐 공고 화면에 한국어로 보여줌 (tr가 우선).
- 매주: `python3 tools/trprep.py IN.json` → 우선순위 순 최대 60건(한국 관련 → IP·굿즈 → 최근 8일 사업 직군)의 업무·자격·우대 줄만 뽑은 압축 입력.
- 번역 결과는 `{"id":{"s":요약,"d":[업무],"q":[자격],"p":[우대]}}` 형식, 줄당 짧게 (업무 ≤5, 자격 ≤4). → `python3 tools/trpack.py OUT.json` → 새 `data/trpacks/tNNN.json` → ArtifactData set (trpacks).
- 이미 번역된 id는 trprep가 자동으로 건너뜀. 나머지 공고는 앱의 "한국어로 번역하기" 버튼으로 필요할 때 번역.

## 키아트 (카드 배경 이미지)

- 파일: `art/<key>.webp` (960x540, webp q68). 앱과 함께 Artifact `files`로 게시 (`{"art/x.webp":"art/x.webp"}`).
- 연결: 앱 HTML의 `ART_GAME`(공고 game·제목에 들어간 게임 이름 → key)과 `ART_CO`(company_id → 회사 대표 게임 key).
- 우선순위: 공고의 게임 → 회사 대표 게임 → 없으면 다크 패널 + 로고.
- 출처: Steam `IStoreBrowseService/GetItems` 의 `library_hero` (글자 없는 키아트) → 없으면 공식 사이트 og:image.
- 로고만 있는 이미지·이벤트 배너·다른 게임 콜라보 이미지는 쓰지 않음. 새로 넣을 땐 시트로 한 번 눈으로 확인.

### 관련 이미지 (키아트가 없는 회사·공고)

- 순서: 공고의 게임 키아트(`ART_GAME`) → 회사 대표작(`ART_CO`, 여러 개면 공고마다 돌아가며) → 공고/회사 관련 이미지(`ART_X`) → 장르 참고 이미지(`ART_KW`/`ART_POOL`, 카드에 "참고 이미지" 표시).
- `ART_X` 채우기 (새 회사·새 공고가 생길 때):
  1. 키아트 없는 열린 공고를 JSON 목록(missing_jobs.json: id,url,company_id)으로 만든다.
  2. `python3 tools/art_fill.py missing_jobs.json cand.json` — 사람인 상세 이미지, 게임잡 회사 사진, 그린 재팬 사진, 원티드 회사 이미지, 그 밖은 og:image 후보를 모은다.
  3. `python3 tools/art_pick.py cand.json missing_jobs.json art/c <tmpdir>` 후 `--relax`로 한 번 더 — 로고·글자뿐인 이미지를 거르고 회사별(헤드헌팅은 공고별 `j-<id>`) 1장을 `art/c/<key>.webp`(640x360)로 저장, `art/c/_map.json` 갱신.
  4. 앱 HTML의 `const ART_X=` 를 `_map.json` 내용으로 바꾸고, 새 이미지 파일을 Artifact publish `files`(root `job-radar`, 한 번에 255개 이하)로 같이 올린다.
  5. 그래도 없는 회사: 네이버 이미지 검색 "<회사명> 사옥"(해외는 "<name> headquarters office") 상위 3장 중 회사 건물·사무실·회사 활동 사진을 눈으로 골라 쓴다. 다른 회사 건물이거나 무관하면 쓰지 않는다. 헤드헌팅(회사명 없음)은 참고 이미지 유지.

## 범위 밖 공고·중복 (앱에서 자동 처리)

- 앱의 `OUT_RE`에 걸리는 공고는 화면에 안 나온다: UA·퍼포먼스 마케터, 컨셉·배경·시네마틱 아티스트, 디자이너, 엔지니어·개발자·QA, 급여, 시스템·전투 기획, 레벨 디자인. (엔터 업계 "아티스트"=가수는 범위 안이라 걸지 않음)
- 인턴(`INTERN_RE`)은 기본으로 숨기고, 공고 탭 "인턴 포함" 버튼으로 볼 수 있다.
- 같은 회사의 같은 공고(괄호·대괄호 태그 제거 후 제목 일치)가 다른 채용 사이트에 또 있으면 하나만 남긴다: 공식 채용 사이트 > 게임잡·잡코리아·사람인. 같은 사이트 안의 같은 제목은 다른 공고로 보고 둔다. 헤드헌팅은 헤드헌팅 회사 이름 단위.
- 수집 단계에서도 위 직군은 넣지 않는다. 앱 필터는 안전망이다.

## 관심 회사 채용 주소 점검

- watch의 careers_url이 회사 홈페이지(채용 시스템이 아님)이거나 method가 manual이면 실제로는 수집이 안 된다. 예: Lilith는 lilith.com으로 되어 있어 0건이었음 → lilithgames.jobs.feishu.cn 으로 수정.
- 매일 실행 때 공고 0~2건 회사는 실제 ATS(GreetingHR, Feishu, Moka, HRMOS, Greenhouse, Workday 등)를 찾아 careers_url·method를 고친다.

## 추가 수집 경로 (2026-11-25)

| 회사 | 경로 | 비고 |
|---|---|---|
| 반다이남코 엔터테인먼트 (일본 본사) | https://hrmos.co/pages/bandainamcoent/jobs | 게임 프로듀스·마케팅·현지화·IP 브랜딩·홍보. 페이지의 JSON-LD(application/ld+json)에 제목·본문 있음 |
| 사이버에이전트 그룹 (QualiArts, 아프리봇, CA Soa, 넬케 플래닝 등) | https://hrmos.co/pages/cyberagent-group/jobs | 그룹 전체라 게임·애니·IP 계열사 공고만 고른다 |
| 애니메이트 그룹 (무빅, 프론티어웍스, 게이머즈 등) | https://hrmos.co/pages/animate-group/jobs | 굿즈 기획·이벤트·게임 프로듀스 |
| 릴리스 게임즈 | https://lilithgames.jobs.feishu.cn/ | `/api/v1/search/job/posts` 응답 캡처. 대부분 개발·아트라 범위 내는 소수 |
| 반다이남코코리아 | https://careerbandainamco.ninehire.site/ | 나인하이어 |
| DeNA | https://career.dena.com/ | Green 1324와 함께 |
| 라인게임즈 | https://recruit.line.games/ | |
| 슈퍼크리에이티브 | https://recruit.supercreative.kr/ | |
| SEGA of America | careers.sega.com → Paycom | |
| 부시로드 | https://hrmos.co/pages/bushiroad/jobs | TCG·굿즈·출판·음악·애니. 아르바이트(PART_TIME)·법무·경리·SE·디자이너 제외 |
| 포켓몬센터 | https://hrmos.co/pages/pokemoncenter/jobs | 해외 사업·EC 마케팅·글로벌 종합직. 매장 계약직·점장 제외 |
| Cygames 전체 | https://recruit.cygames.co.jp/career/ (→ hrmos cygames) | 프로모션·현지화(일영·일한 코디네이터)·GM 등이 빠져 있었음. 목록 전체를 범위 기준으로 다시 확인 |
| 프로젝트문 | 사람인·게임잡·잡코리아 검색 "프로젝트문" | 자체 채용 페이지 없음 |
| 일본 게임업계 구인 (파미통 커리어) | API `https://syscareer.famitsu.com/api/job_search?page_number=N&count=100` (Referer career.famitsu.com/job-search), 상세 페이지 `https://career.famitsu.com/job-detail/<id>`, 상세 API `https://syscareer.famitsu.com/api/job_detail?job_id=<id>` → job_detail.display_duties(업무)·display_experiences(지원 자격: 【求める】 필수 / 【歓迎】 우대)·display_location | 약 1,800건. 제목 기준으로 범위 내만. 캡콤·코나미·코에이테크모·EXNOA·플래티넘·TMS 등 |
| XD (심동) | https://xd-legacy.jobs.feishu.cn/ | Feishu |
| 퍼펙트월드 게임즈 | https://app.mokahr.com/social-recruitment/pwrd/142341 (게임 필터) | Moka DOM 페이징. jobs.games.wanmei.com 은 응답 없음. 서브컬처(이환·타워 오브 판타지 등) 관련 공고만 |
| 히어로게임즈 | https://careers.hero.com/ | |


## 수집 우선순위

- 서브컬처 게임·IP 회사가 우선이다. 서브컬처가 아닌 캐주얼·전략·SLG 위주 회사(Century Games, FunPlus, Moonton 등)는 새로 찾지 않는다.

## 수집 우선 대상 (사용자 지시)
- 서브컬처 게임사를 가장 먼저, 특히 해외 서브컬처 게임사와 그 한국 지사를 꼼꼼히 본다.
- 한국 지사 이름 검색(사람인·잡코리아·게임잡): 코그노스피어(호요버스), 그리프라인, 요스타, 쿠로게임즈, 인폴드(페이퍼게임즈), 빌리빌리, 레벨인피니트, 넷이즈, 세가퍼블리싱, 반다이남코, 스퀘어에닉스, 코에이테크모, 엘리멘타, 산바오(선본), 릴리스, 4399, 37게임즈, 하오플레이, 퍼펙트월드 등.
- 해외 본사 ATS 목록에서는 제목·본문에 韩国/韓国/Korea/서울이 있는 공고를 따로 다시 확인한다.
- 레드브릭하우스(c-417195cb)는 사용자가 지정해서 항상 포함.
- 너무 작은 회사·게임은 적당히 거름: 게임사가 아닌 소규모 회사(굿즈숍·MCN·광고대행·소규모 IP 업체)는 수집하지 않는 쪽으로. 앱도 기본으로 숨김("소규모 회사 포함" 버튼). 작은 서브컬처 게임사는 유지.
- 사이버에이전트 그룹 HRMOS(cyberagent-group, 약 335건)에서는 QualiArts·CAM·ABEMA 애니·흥행본부·넬케 플래닝만. CyberZ·광고사업본부(대행)·피구 등은 제외.
- 라센글 HRMOS `hrmos.co/pages/lasengle/jobs?page=N`, 네오위즈 Lever API `api.lever.co/v0/postings/neowiz?mode=json`, 굿스마일 HERP는 Playwright로 열어야 목록이 보임, Donuts jobcan은 게임·ANYLAND·VR/VTuber 사업부만.

## 수집 메모 (2026-11-25)
- 아틀라스: SONAR `atlus-recruit.snar.jp/index.aspx?id=OxnbAIS-2P8`(중도 비개발직) curl 한 번에 전체 본문.
- 코에이테크모: `koeitecmo.co.jp/recruit/career/` 직무별 정적 페이지 (`system/ip*.html` = IP 비즈니스, `system/post-2x.html` = 비즈니스 개발·스토어).
- 반다이남코 스튜디오: HRMOS `bandainamcostudios`. DeNA: HERP `denacareer`(게임 그룹은 개발 위주), IRIAM(버튜버 앱): HRMOS `iriam`.
- 캡콤·포켓몬 컴퍼니: 채용 페이지가 자동 접속에서 비어 있음(확인 불가).
- 넥슨 통합 채용(careers.nexon.com)은 보안 검사(봇 차단) 화면 → 우회하지 않음. 넥슨·넥슨게임즈·네오플 공고는 게임잡·잡코리아 경로.
- 아카츠키 게임즈: `storage.googleapis.com/hr-ats-public-hr-jinji-prd/games/jobs/index.html` (2026-11-25 기준 QA 1건뿐).
- 스튜디오비사이드 `studiobside.com/recruit/lists/ct/kr`, 프로젝트문·클로버게임즈: 공개 공고 없음 / 접속 불가.
- 원티드: CloudFront가 자동 접속을 403으로 막음. 우회하지 않고 건너뜀.
- 엔씨소프트 careers: /interface/apply/list 재현 실패 (새 페이지에서 요청을 못 잡음). 게임잡·잡코리아로 대체.
- 수동 수집 묶음은 p100~ / b100~ 번호를 씀 (자동 수집 p047~와 겹치지 않게).

## 서브컬처 필터 (앱)
- 인턴 공고도 수집함 (체험형·전환형 포함). 앱은 인턴을 기본으로 보여줌. 아르바이트는 제외.
- 웹툰·웹소설 회사와 공고는 수집하지 않음 (앱에서도 항상 숨김). 라이트노벨·일본 만화 출판은 서브컬처로 유지.
- IP·라이선스·굿즈 공고는 IP가 서브컬처(게임·애니·버튜버·피규어·TCG·라이트노벨)일 때만 포함. 일반 캐릭터·브랜드·스포츠·K-pop IP는 제외.

- `SUB_CO`(서브컬처 핵심 회사)는 공고 전체를 보여준다. 그 밖의 회사는 공고 제목·게임·요약·본문 앞부분에 `SUB_RE` 단서(애니, 미소녀, 수집형, IP, 굿즈, 버튜버, 웹툰, 二次元, アニメ, 작품명 등)가 있을 때만 보인다.
- 캐릭터·IP 공고는 항상 포함: 직군이 ip이거나 제목·요약·본문에 IP·캐릭터·라이선스·굿즈·MD·상품화·licensing·merchandise·character 등이 있으면 서브컬처가 아니어도 보인다.
- 숨긴 공고는 공고 탭 "서브컬처 외 포함" 버튼으로 볼 수 있다. 회사 탭도 서브컬처 공고가 없는 회사는 숨긴다.
- 새 서브컬처 회사를 넣으면 `SUB_CO`에 id를 추가한다.

- K-POP은 범위 밖: `KPOP_CO` 회사와 제목에 K-POP·케이팝이 있는 공고는 숨긴다. 단 버추얼·VTuber·버튜버가 언급되면 남긴다. 수집 때도 K-POP 기획사 공고는 넣지 않는다 (VTuber 사무소는 넣는다).

### HRMOS 전체 페이지 확인 (2026-11-25 추가)
- HRMOS는 1페이지에 최대 100건만 보임. `hrmos.co/pages/{org}/jobs?page=N`으로 끝까지 넘길 것 (cygames 357건, bravegroup 100건+).
- 추가 확인된 org slug: capcom, pokemon, hal, aiming, klab, gree, enish, pokemoncenter, animate-group.
- Aiming(c-aiming, 『陰の実力者になりたくて!』 운영)은 서브컬처 게임사로 분류.

### 한국어 공고 우선 수집 (2026-11-26 추가)
- 메이저 서브컬처사는 채용 사이트에서 `韩语` / `韩国` / `韓国` / `Korean` 키워드로 따로 검색해 빠진 공고를 확인할 것.
  - NetEase: `POST hr.163.com/api/hr163/position/queryPage {"currentPage":1,"pageSize":100,"keyword":"韩语"}`
  - Tencent: `careers.tencent.com/tencentcareer/api/post/Query?keyword=韩语&pageIndex=1&pageSize=100`
  - Moka(퍼펙트월드 pwrd/142341, 요스타, 하이퍼그리프): `#/jobs?keyword=韩国`
  - Feishu(쿠로): `/index/position/list?keywords=韩语`
- 한국 시장 마케팅·운영·현지화 인턴은 무조건 포함 (예: 아난타 한국 마케팅 인턴).
- 성우·보이스·사운드 공고는 제외 (앱에서도 자동 숨김: VOICE_RE).
- 가챠 매출 순위(eog.gg/revenue)로 빠진 회사 확인. revenue.ennead.cc는 Cloudflare 차단이라 사용 안 함.
- 새로 추가: 레벨5(c-level5, 공식 사이트), 블루포치(c-bluepoch, Moka blueinteractive/38433), 퍼펙트월드(c-pwrd).
- 데브시스터즈는 수집 제외.
- 넥슨·넥슨게임즈 공식 채용(careers.nexon.com)은 403 차단 → 잡코리아 검색(`jobkorea.co.kr/Search/?stext=넥슨&tabType=recruit`)으로 확인. 본문은 `/Recruit/GI_Read_Comt_Ifrm?Gno=`.
- 디나미스원(c-dynamisone)은 게임잡 기업 페이지 M=44438003으로 추적. 릴리스·데브시스터즈는 제외 (앱 EXCL_CO).
- 신생 서브컬처 스튜디오 추적: 컨트롤나인(c-control9, 게임잡 M=41909341), 빅게임스튜디오(c-biggame), 슈퍼크리에이티브(c-supercreative), 디나미스원, 라이온하트(lionheart.ninehire.site), 엔픽셀(npixel.ninehire.site). 대부분 게임잡·나인하이어에 개발직만 올림 → 사업직 나오면 수집.
- 리멤버(career.rememberapp.co.kr)는 Cloudflare 차단.

## 수집 도구 (tools/collect) — 토큰 절약용
매번 사이트 접근법을 새로 찾지 말고 이 도구부터 돌릴 것.
1. DB 내보내기: ArtifactData list → jobs, jobpacks, profile (limit 1000, out_dir=<scratch>/export).
2. `python3 job-radar/tools/collect/run.py --export <scratch>/export --out <scratch>/cand.json`
   - 소스: HRMOS 전체 org·전체 페이지, NetEase·Tencent 한국어 키워드, Famitsu(韓国 포함), HoYoverse Ashby, GameJob 전체, JobKorea 검색(넥슨·신생 스튜디오 등), Moka(퍼펙트월드·요스타·하이퍼그리프) 韩语/韩国 검색, Feishu(쿠로·XD·만쥬)는 게시판 전체.
   - `--only hrmos,netease` 로 일부만 실행 가능.
   - 범위 필터(직군·웹툰·성우 제외), 숨긴 회사·공고, 제외 회사(EXCL_CO), 기존 공고(url·제목 유사도), `data/skip.json`(검토 후 제외한 공고)를 모두 걸러서 한 줄 목록만 출력.
3. 후보만 상세 확인(sources.hrmos_detail / jobkorea_detail, `node pw.js page <url>`) → 번역·팩 작성.
4. 검토 후 넣지 않은 공고는 `data/skip.json`에 url을 추가 → 다음 수집 때 다시 안 나옴.

## PC/모바일 공통 규칙 (2026-11-26)
- 화면은 하나의 마크업을 폭에 따라 CSS로만 바꿔서 보여 줌. PC 전용 기능 복사본을 만들지 않음.
- 폭 기준
  - 768px 미만: 폰. 기본 화면이고 여기서 보이는 그대로가 기준.
  - 768~1023px: 태블릿. 같은 화면을 760px 넓이 한 줄로 넓힘. 상세는 폰처럼 전체 화면.
  - 1024px 이상: PC. 왼쪽 메뉴(`#side`, `sideHtml()`) + 가운데 목록(`#app`) + 오른쪽 상세 창(`#pane`). 1280px 이상은 메뉴·상세 창을 더 넓게 씀.
- 상세 창은 폰 상세와 같은 `viewJob()`을 그대로 넣음. 그래서 상세에 기능을 넣으면 PC에도 자동으로 보임.
- 목록·홈·회사·스펙 화면도 같은 `viewXxx()` 함수 하나를 씀. PC는 `body.dk` 아래 CSS로 배치만 바꿈.
- 새 기능을 넣을 때
  1. `viewXxx()` 안에 한 번만 만든다 (폰 기준으로).
  2. PC에서 배치만 다르면 `@media (min-width:1024px)` 블록 안에 `body.dk ...` 규칙을 추가한다. 폰 규칙은 건드리지 않는다.
  3. 새 메뉴 화면이면 `NAV`·`readHash()`·`routeOf()`·`viewFor()`에 같이 등록 → 폰 탭바와 PC 왼쪽 메뉴에 둘 다 나옴. 햄버거 메뉴(`menuHtml()`)에만 있는 항목은 `sideHtml()`에도 넣는다.
  4. 고정 위치(`position:fixed`) 요소는 PC에서 왼쪽 메뉴(`--sideW`)·상세 창(`--paneW`)과 겹치지 않는지 확인.
  5. 화면 상태(펼침, 가로 스크롤, 스크롤 위치)는 기존 uiSnap/uiRestore 규칙을 따른다 (`data-k`, `data-sx`).
- 확인: 390·820·1024·1440px 폭에서 가로 스크롤 없음, 콘솔 오류 없음, 목록→상세→닫기 후 위치 유지.

## 회사 정보·사진 (2026-11-26)
- watch 문서 `info.hq` = `{city, address, kr}` (본사 도시·주소, 한국 지사), `info.benefits` = 복지 짧은 목록, `info.benefits_src` = 출처 페이지, `info.info_checked` = 확인일. `info.size`·`info.founded`는 비어 있을 때만 채움.
- `photos` = `[{file, src_page, kind(hq|office), cap}]`. 파일은 `art/office/<회사id>-<n>.webp` (가로 1200px 이하, 약 150KB 이하). 회사 공식 채용·회사소개 페이지의 사옥·사무실 사진만. 스톡·뉴스·다른 회사 사진, 게임 키아트, 인물 인터뷰 컷은 쓰지 않음. 없으면 비워 둠.
- 앱: 공고 상세 "회사 정보"와 회사 탭 카드에 사진 줄(누르면 크게, ←→·Esc), 본사·규모·설립, 복지 칩. 데이터가 없으면 아무것도 안 나옴.
- 아티팩트 파일 수 한도 511개. 새 사진을 올리기 전 Artifact list `scope:"files"`로 개수를 확인하고, 넘치면 `art/c` 중 내용이 같은 이미지를 하나로 합친다(ART_X 값을 대표 파일로 바꾸고 나머지는 publish `files`에 null).
- 1차 수집(42곳): 본사 40, 복지 22, 사진 25곳. 공식 자료 없음: 프로젝트문, 빅게임스튜디오(본사·복지·사진 모두), 사진 없음: 미호요, 하이퍼그리프, 넷이즈, 레벨 인피니트, 산바오, 서산쥐, 블루포치, 레벨5, KLab, 아프리봇, 반다이남코코리아, 스퀘어 에닉스, Aiming, EXNOA, 네오플, 요스타(CN 외) 등.

### 2차 보강 (2026-11-29)
- 사진·복지가 비어 있던 서브컬처 회사를 다시 수집. 출처: 회사 채용 사이트, 회사가 직접 올린 Green·Famitsu 회사 페이지와 공고(待遇・福利厚生 / display_welfare), 게임잡 기업 페이지 사진, 자사 ATS 공고 원문(HRMOS·Ashby·Moka)의 복지 항목.
- Famitsu 공고 API `syscareer.famitsu.com/api/job_detail?job_id=JN...` 의 `job_detail.display_welfare`·`display_holiday`, `company.number_employees`·`date_establishment`에서 복지·규모·설립을 읽는다.
- 아티팩트 파일 수 한도 때문에 2차 사진(49장)은 **에셋 저장소**에 올림 (페이지 capabilities에 `assets` 추가). DB `photos[].file`은 `/_blob/<id>`, `photos[].asset`은 id. 원본은 repo `art/office/`에 백업.
- 앞으로 사진은 모두 에셋으로 올린다: Artifact publish `asset:true` + `file_paths`(한 번에 25개) → 결과 url을 `photos[].file`에 저장.
- 아직 없음: 하이퍼그리프·넷이즈·서산쥐·블루포치·페이퍼게임즈(사진 추가분)·요스타 CN 복지 (공식 사이트에 사진·복지 글이 없거나 위챗에만 있음), 프로젝트문, 빅게임스튜디오, 아프리봇(사이버에이전트 그룹 공통), 애니플렉스·Aniplex USA·BNEA·SEGA of America·퍼펙트월드.

## 수집 진행 표시 (meta/collect) — 2026-12-01
- 앱 수집 버튼은 커넥터 없이 DB 문서 `meta/collect`를 읽어 게이지를 보여줌 (사용자 계정에 Claude Code Remote 커넥터가 없음 → 앱에서 직접 실행 불가, 채팅에서 "수집" 요청으로 실행).
- 수집 작업은 시작 시 `{started_at, stage, pct:0}`, 단계마다 `stage`(짧은 한국어)·`pct`(0~100) 갱신, 끝나면 `finished_at`(ISO)·`status`("완료"/"중단") 기록.
- ArtifactData file_path는 반드시 세션 scratchpad 안의 실제 파일 경로 사용 (밖의 심볼릭 링크 → 승인 대기에 걸려 수집이 멈춤).
- 시간 단축: run.py는 소스를 동시에 4개씩 실행하고 `listed.json`(소스별 전체 목록)을 남김. 기존 공고 마감 확인은 공고를 하나씩 열지 말고 `python3 job-radar/tools/collect/close.py --export <export> --listed <dir>/listed.json --out <dir>/close` → 나온 writes_N.json(25건씩)을 그대로 batch로 보냄 (기존 single doc은 if_version 추가). 마감일 지난 공고 + 게임잡·HRMOS 목록에서 사라진 공고를 한 번에 처리.
- run.py 추가 소스 (2026-12-01, tools/collect/sources2.py): Greenhouse(crunchyroll·ncamerica·neteasegames·vizmedia·bandainamco), Lever neowiz, 시프트업(진행중만), 스마일게이트 API(curl 직접 호출 됨), GreetingHR(카카오게임즈·더앤트·에피드, `__NEXT_DATA__`), 사람인(검색어 8개, UA Mozilla/5.0), Green Japan(검색어 6개×2쪽, 목록만), 레벨 인피니트, 레벨5, 아틀라스 SONAR, axol(도호·소니뮤직·카도카와), HERP(굿스마일·MIXI·DeNA Games Tokyo), jobcan(Donuts), Wantedly(thinkr), Moka 산바오(키워드 검색), Feishu 만쥬. 소스 안에서 한 번 재시도, 실패하면 건너뜀.
- 전체 목록을 받는 소스(greenhouse·lever·smilegate·greeting·axol·herp·jobcan·wantedly·level5)는 listed.json의 `full`에 기록 → close.py가 목록에서 사라진 공고도 "공고 내려감"으로 처리 (회사·호스트가 같은 공고만).
- 2차 개선 (2026-12-01):
  - **Feishu 0건 원인**: `?keywords=` 주소 값은 API에 적용되지 않음(항상 0건). 목록 API(`/api/v1/search/job/posts`)는 페이지가 직접 서명해서 호출하고 첫 요청은 405, 재요청이 200. → `pw.js feishu <host>`가 `/index/position/list?current=N&limit=100`을 페이지마다 열어 200 응답을 잡아 전체 공고를 받음(쿠로·XD·만쥬). 한국어 여부는 본문 KO_RE로 표시. 상세 주소 `/index/position/{id}/detail`.
  - **페이퍼게임즈(Infinity Nikki)는 수집 대상에서 뺌** (사용자 결정). run.py FEISHU 목록에서 제거.
  - miHoYo: `pw.js mihoyo` — jobs.mihoyo.com을 연 뒤 페이지 안에서 `/ats-portal/v1/job/list` POST (hireType 1, channelDetailIds [1], pageSize 100, 총 약 211건). 주소 `https://jobs.mihoyo.com/#/position/{id}` (DB 기존 주소와 동일).
  - 블루포치 Moka(blueinteractive/38433): `pw.js mokaall <url>` — 목록 하단 `next-page` 버튼(클래스에 next-page 포함)를 눌러 전체 수집(키워드 검색 아님). company_id c-bluepoch.
  - ninehire(반다이남코코리아·라이온하트·엔픽셀): 홈페이지가 부르는 공개 JSON `https://{site}.ninehire.site/_backend/identity-access/homepage/recruitments?companyId=<uuid>&page=1&countPerPage=100` 를 curl로 호출(로그인 불필요). 공고 주소 `/job_posting/{addressKey}`. companyId: 반다이 762ed530-2d8f-11f1-8efc-6569138f14ee, 라이온하트 98ee94f0-fa9f-11ed-b5ba-1536259098fa, 엔픽셀 d69b6820-917a-11ed-ae38-7ba87f0f7180. 라이온하트·엔픽셀 company_id는 c-lionheart·c-npixel(DB에 없으면 새로 만들 것).
  - ANYCOLOR: `pw.js anycolor` — 채용 페이지가 앱 키 헤더를 붙여 부르는 `api.anycolor.co.jp/recruits` 응답을 페이지에서 잡음(키 없이 curl 하면 Invalid App Key). 카테고리별 `recruitLinks` = HRMOS 공고 주소.
  - 테스트(2026-12-01, 원본 수): 쿠로 393·XD 50·만쥬 56·블루포치 57·miHoYo 211·ninehire 35·ANYCOLOR 129 / 후보 총 582. 브라우저 소스가 비어 오면 run.py가 한 번 재시도.
- 코드: tools/collect/sources3.py (ninehire·ANYCOLOR·miHoYo·Feishu·Moka 변환).
- **여전히 run.py 밖**: NCSOFT careers (페이지가 `/interface/apply/list`를 불러오지만 목록이 "총 0건"으로 뜨는 때가 많고, 같은 요청을 다시 보내면 403, 페이지 넘김 방법도 못 찾음 → 한 번 재시도 후 건너뜀. 게임잡 등으로 수집), 산바오 Moka 전체(직무 분류를 눌러야 함, 키워드 검색만), 시프트업 마감 공고(일부러 제외).
- **마감 공고 보관** `tools/collect/archive.py`: `python3 job-radar/tools/collect/archive.py --export <export> --out <dir> [--days 30] [--versions v.json]`. 마감일(deadline_date → deadline 문자열 날짜 → checked)이 30일 넘은 닫힌 공고를 찾아 `full/`(전체 복사본 → 새 컬렉션 `jobs_archive`)와 `stub/`(원본 자리에 `{archived:true, closed:true, id, company_id, title}`)을 만들고, 12건씩(쓰기 24개) `writes_N.json` 배치 파일을 씀. 스크립트는 DB에 쓰지 않음. 원본 doc 쓰기는 if_version 필수 → ArtifactData list 결과의 버전을 `{doc_id: version}` JSON으로 만들어 `--versions`에 넘길 것. jobpacks 안의 공고는 대상 아님.

## 디자인 기준 (학마스) — 2026-12-12
학원 아이돌마스터 공식 사이트(gakuen.idolmaster-official.jp — 홈·프로듀서과·학원안내 페이지)를 Playwright로 열어 스크린샷과 계산된 CSS를 보고 정함. 로고·캐릭터·그림은 쓰지 않고 색·글꼴·모양·배치만 가져옴.

**색 (사이트에서 측정한 값)**
| 쓰임 | 값 | 사이트 |
|---|---|---|
| 주황 그라데이션 | `#FF7600 → #F39800` (90deg) | 헤더 메뉴, 탭 버튼, 하단 메뉴 카드, 로딩 |
| 주황 (제목·선) | `#F39800` | h2 제목 글자, 영상 썸네일 1px 테두리 |
| 크림 | `#FFE7BF` (앱 연한 바탕 `#FFF5E6`) | 강조 글자 바탕 |
| 본문 회색 | `#535353` (앱 진한 글자 `#333`) | 본문 대부분 |
| 바탕 | `#FFFFFF` + 무늬 `#F0F0F0~#F4F4F4` | 흰 바탕 위 옅은 도형 |
| 빨강 (마감 임박만) | `#E30F25` | 사이트 강조 |
| 초록 (조건 충족) | `#008969` | 캐릭터 이름표 |
- 앱 작은 주황 글자는 대비 때문에 `#C25E00` 사용 (흰 바탕에서 `#F39800`은 큰 글자·선에만).

**글꼴**: 사이트 = IBM Plex Sans JP(본문·제목) + Poppins(영문·숫자). 앱 = IBM Plex Sans KR + Poppins (Google Fonts).

**모양·배치 (사이트 → 앱)**
- 잎사귀 모서리: 버튼·탭 `border-radius:0 20px`(왼쪽 위·오른쪽 아래만 각짐), 썸네일 `51px 0`. → 앱 카드·버튼·칩 `0 16px 0 16px`, 큰 그림 `30px 0 30px 0`.
- 그림 테두리: 1px 주황 선 + 안쪽 여백 5px의 이중 틀 → 홈 대표 그림, 공고 상세 그림.
- 제목(h2): 얇은 글씨(weight 200~300) + 넓은 자간(0.3em) 주황 글자, 앞에 빗금 2줄 + 반짝이 표시, 뒤에 큰 영문 외곽선 글자("Game System", "Media") → 앱 섹션 제목 `.g-h` (예: 추천 공고 + "Pick Up").
- MORE 버튼: 흰 바탕 + 주황 1px 테두리, Poppins 자간 넓게, 오른쪽에 꺾인 화살 선 → `.g-more-b`.
- 탭: 주황 테두리 버튼, 선택은 주황 그라데이션 채움(학원안내 Movie/Fankit/Comics) → 공고 분류·회사 분류 탭.
- 페이지 이동 카드: 주황 그라데이션 + 흰 안쪽 선 + 흰 이름표 + 큰 반투명 영문(사이트 아래 메뉴) → 홈 아래 바로가기 4개.
- 바탕: 흰색 위 아주 옅은 사각형·1/4원·삼각형·X 무늬 타일 → `.g-root::before` SVG 타일.
- 점 표시: 기울인 마름모 점(◆◇) → 홈 추천 넘김 점, 목록 글머리.

**화면 구조 (2026-12-12 개편)**
- 폰: 위 머리줄(제목 + 수집 상태 + ≡) / 아래 탭 5개 홈·공고·관심·회사·내 스펙. PC(1024px 이상): 같은 `gNav()`가 왼쪽 메뉴로 바뀌고 CBT·홈 화면에 추가·제외 목록·CSV·수집 상태도 그 아래에 나옴. 공고를 열면 오른쪽 상세 창(`#pane`), 목록 자리 유지.
- 목록 카드 한 장에: 회사(로고) · 나라·도시 / 제목(2줄) / 마감 D-n·상시 · 등록 MM.DD · 적합 점수 / 언어+수준 · 경력 · 직군. 목록 위 칩: 조건(시트) · 한국어 공고 · 나라 · (전체 탭) 정렬.
- 그림: 키아트 원본이 600×300·900×500이므로 화면에서 600px보다 크게 늘리지 않음 (상세·홈 그림 최대 600px, 목록 썸네일 104px·160px). 비율 고정 + `object-fit:cover`. 그림이 없으면 썸네일 자리에 로고.
- 로고: 원본이 240×120 흰 바탕 안에 작게 들어 있음 → 앱이 처음 그릴 때 캔버스로 흰 여백을 잘라(`gTrim`) 타일을 채우고, 옅은 회색 타일 위에 `mix-blend-mode:multiply`로 흰 바탕을 없앰.
- 상세: 그림 → 회사·제목·마감·적합도 → 사실 표(등록일·마감·근무지·언어·경력·직군) → 지원 단계 → 담당 업무·지원 자격·우대 사항·근무 조건 → 공고 원문(업무 목록이 없으면 펼친 상태) → 출처. 아래 고정: 관심 / 원문 보기. 위 줄: 목록(PC는 닫기) + ‹ n/N ›.
- 코드: `tools/gk_ui.css`, `tools/gk_ui.js` → `python3 job-radar/tools/apply_ui.py`로 앱에 넣고 `build_pwa.py`.

## 폰 앱 스펙·관심 공고 전달 (2026-12-12)
- `profile.enc`에 DB `status`(관심 공고)도 같이 넣을 수 있음: `encrypt_profile.py <me.json> <status 폴더>` → 암호화된 `_status`. 폰 앱은 폰에 없는 관심 공고만 추가하고, 폰에서 더 늦게 지운 것은 다시 넣지 않음.
- 폰 앱은 폰 쪽 스펙이 더 새것이어도 `profile.enc`의 숨긴 회사·공고(hidden_cos·hidden_jobs)는 항상 합침 → 제외 기록이 사라지지 않음. (폰에서 제외를 풀어도 DB에 남아 있으면 다시 숨겨짐: 제외 해제는 claude.ai 앱에서.)
- 2026-12-12 매일 작업(09:31)은 `Korrieau/Claude` 쓰기 권한이 없어 profile.enc를 push하지 못함(403). 동기화 저장소 job-radar-sync도 없음.

## 자동 수집 범위 보강 (2026-12-12)
- **하루 80건 상한 제거** (`JR_MAX_NEW` 기본 1500): 그전에는 후보 600건 중 한국어 공고 우선 80건만 넣고 나머지를 버려서 해외 공고가 계속 밀렸음.
- **제외 필터(NOT_RE) 정밀화**: '채용', '인사이트', 'Campus Recruitment', 'Unit'까지 걸던 규칙을 직무 단어(회계·재무·인사팀·엔지니어·개발자·특허 등)로 좁힘. 项目管理工程师·制作進行(エンジニア) 같은 PM 직무는 통과.
- **일반 구인 사이트 게임·엔터 확인** (`in_scope`): 잡코리아·사람인·Green·원티드는 검색어가 넓어서(예: 잡코리아 "넥슨" → 넥슨 사내카페, IPX 아르바이트) 제목·회사·목록 카드(업종)에 게임/IP/애니/버튜버/현지화 등 단어나 주요 게임·IP 회사 이름(`GAME_CO_RE`)이 있을 때만 넣음. 원티드 "게임"·"서브컬처" 검색 결과는 그대로 넣음.
- **새 소스**: 원티드(`pw.js wanted`, 브라우저 안 API. 직접 호출은 CDN이 막음, `wanted-user-*` 헤더 필요, 한 번에 20건) — 검색어 `WANTED_QUERIES`. Greenhouse 보드 추가: riotgames·scopely·hasbro·2k·krafton·epicgames·roblox·bungie·twitch (예전엔 손으로만 수집). Greenhouse 공고 나라는 근무지로 정함(`place_cc`).

## 폰 앱 스펙 반영 (수동, 2026-12-12)
- 매일 Claude 작업(09:31)은 저장소 쓰기 권한이 없어 스펙 파일을 갱신하지 않음. 사용자가 스펙을 바꾸면 Claude 세션이 직접 반영:
  1. ArtifactData get profile/me (out_dir scratchpad)
  2. 키는 예약 작업 trig_01JbYvM7kkXKmzULs67YEmco 이전 프롬프트에만 있었음 → 사용자에게 받은 1회용 링크(#k=…)의 값을 `JR_SPEC_KEY`로 넣고 `python3 job-radar/tools/encrypt_profile.py <me.json>` (키는 파일·커밋·로그에 남기지 말 것)
  3. job-radar/pwa/data/profile.enc 커밋 → main과 작업 브랜치에 push
- 앱 수집 버튼의 "요청 확인" 예약 작업 2개는 꺼둠 (수집은 GitHub Actions 매일 08:43).
## 공고 전문·번역·이미지 (폰 앱, 2026-12-12)
- 공고마다 `pwa/data/body/<공고 id>.json` = `{raw(전문, 최대 12,000자), raw_ko(한국어 기계 번역), duties/quals/prefs, tr(Claude 번역 묶음 있으면 그것), images(이미지 공고 원본 주소), lang}`. 앱은 공고를 열 때만 이 파일을 받음 → 첫 화면 데이터는 그대로.
- 만들기: `python3 job-radar/tools/pwa_bodies.py --bodypacks <DB bodypacks 폴더> --trpacks <DB trpacks 폴더>` (없는 파일만 만듦, `--force`로 다시, `--ids a,b`로 일부만). 매일 자동 수집(actions_collect.py)이 새 공고에 대해 자동 실행.
- 본문 출처 순서: DB bodypacks → 게임잡·잡코리아·사람인 본문 iframe(글자+이미지) → Greenhouse API → 나머지는 브라우저로 페이지 글자(`pw.js page`, 원티드도 됨. 단 GitHub 서버에서는 원티드 403). 페이지 위쪽 메뉴 글자는 '포지션 상세/职位描述/Job Description/仕事内容…' 제목 앞을 잘라냄.
- 번역: Claude 번역(trpacks)이 있으면 업무·자격·우대는 그것, 전문은 무료 Google 기계 번역(키 없음). 상세 화면에서 '한국어 번역 / 원문' 전환.
- 이미지 공고: 원본 이미지 주소를 그대로 보여줌(`referrerpolicy=no-referrer`). 글이 500자 미만이거나 OCR 공고면 이미지를 글보다 먼저 보여줌.
- claude.ai 아티팩트는 DB bodypacks를 그대로 씀(이 파일은 폰 앱 전용).

## 화면 테마 (2026-12-12)
- 내 스펙 → 화면 테마 → 라이트/다크. 다크는 `html[data-theme="dark"]` 색 변수(배경 #0E1117, 카드 #161A22, 글자 #E9EDF3, 파랑 글자 #7DB4FF). 키컬러는 파랑(#2B7FE0, 글자 #1A5FC2).

- **원티드: GitHub 서버 차단, 수집 안 함** (2026-12-12 사용자 결정). run.py 소스에서 뺌. `pw.js wanted` 모드는 남아 있지만 자동 수집에서 부르지 않음.

## 2026-12-12 추가
- 그림 없는 공고: 회사 공식 사이트 첫 화면의 큰 배너를 받아 `art/c/<회사id>.webp`로 저장(tools/art_pick.py), 앱의 ART_X에 등록. 사무실·인물 사진 등 게임과 무관한 그림은 제외.
- 회사 이름은 한국에서 쓰는 이름으로 표시(gk_ui.js KO_CO 표). 새 해외 회사가 생기면 표에 추가.
- 카드 ⋯ 버튼: 이 공고만 제외 / 이 회사 공고 전부 제외. 상세의 지원 단계 바는 없앰.
- 내 스펙 › 게임 경력: 앱에서 직접 추가·수정·삭제(회사, 직무, 개월, 메모, 게임 경력 포함 여부).
- 폰 앱에서 #k= 키가 없으면 홈에 "내 데이터가 연결되지 않았습니다" 안내가 뜸(관심 공고·제외 목록·스펙이 안 들어오는 원인).
- CBT 모집: 매일 08:43 수집 때 `tools/collect/tests_collect.py`가 한국·일본 게임 뉴스(구글 뉴스 RSS)에서 CBT·베타 테스터 모집을 찾아 `pwa/data/tests.json`에 추가(게임별 1건, MMORPG 제외, 30일 뒤 자동 삭제). 09:31 루틴이 앱 DB `tests`에도 넣음. 같은 게임의 다른 이름은 `aliases`에 적어 두면 중복으로 안 들어옴.
- 린라·MMORPG: 앱(LINLIKE_RE, gk_ui.js)과 수집(MMO_RE, actions_collect.py)에서 항상 제외.
- 폰 복구: `JR_RESTORE=<새 값> JR_SPEC_KEY=… encrypt_profile.py profile.json STATUS_DIR` → 폰이 다음 실행 때 관심 공고·스펙을 앱 DB 기준으로 한 번 되살림(값이 바뀔 때마다 1회).

## 장기 사용 정리 (2026-12-12)
- **아티팩트 파일 한도(511개)**: 회사 배너(`art/c`)·사무실 사진(`art/office`)은 아티팩트에 낱개로 올리지 않고 `python3 job-radar/tools/art_pack.py`로 `artpack/aNN.json`(약 0.9MB씩) + `artpack/index.json`으로 묶어서 올림. 앱(gk_ui.js, 아티팩트에서만)이 화면의 `art/c/…`·`art/office/…` 주소를 묶음 안의 이미지로 바꿔 보여줌. 폰 앱(PWA)은 낱개 파일 그대로.
  - 새 배너·사진을 넣은 뒤: art_pack.py 실행 → 아티팩트 publish `files`에 `artpack/*` 전부(바뀐 것만이 아니라 index.json 포함). 게임 키아트(`art/*.webp`)는 낱개 유지.
- **폰 앱 jobs.json 줄이기** `tools/pwa_slim.py`: 공고 본문 파일(`pwa/data/body/<id>.json`)이 있는 공고는 `bx`를 빼고, 마감 30일 지난 공고는 raw·업무·자격·우대도 뺌(본문은 공고를 열 때 body 파일에서 읽음). 공고 자체는 지우지 않음(관심 공고 유지). 매일 수집(actions_collect.py)과 export_pwa.py가 자동 실행. 2026-12-12 기준 11.3MB → 7.6MB.
- **jobcan 수집**: `sources2.JOBCAN` 목록(Donuts, 아크시스템웍스 `arcsy`)에 회사 추가만 하면 됨.
- 부시로드(`bushiroad`, HRMOS)·QualiArts(`qualiarts`, 사이버에이전트 그룹 HRMOS)는 이미 추적 중. `data/watch/bushiroad.json`·`qualiarts.json`은 예전 내보내기의 빈 파일이라 무시(실제 값은 DB watch·`pwa/data/watch.json`).

## 제외 규칙 (사용자 제외 기록에서 학습, 2026-12-12)
- 앱(job-radar-app.html, applyHide + gk_ui.js의 점수 60+ 되살리기)에서 항상 제외:
  - `HIDE_CO`: 사용자가 지정한 회사 (갤럭시코퍼레이션·비앤비플레이·더블랙레이블·비엔에이·메타플러그). 수집 쪽은 `common.EXCL_CO`.
  - `TRANS_RE`: 번역가·Linguist·번역 프리랜서·에디터 모집 (현지화 PM·매니저는 남김).
  - `isNonGame`: 일반 구인 사이트(잡코리아·사람인·원티드·Green·Wantedly) 공고 중 게임 회사 목록(SUB_CO·BIG_CO·GAME_CO·SUBGAME_CO)에 없는 회사이면서 크리에이터·MCN·K-POP·아이돌·애니 제작·웹툰·커머스·광고 판촉 단어가 있는 것.
- 기본 숨김, 필터 "계약직·프리랜서"로 켬: `CONTRACT_RE` (계약직·단기 계약·프리랜서·파견·업무위탁·육아휴직 대체·contract).
- 근거: profile/me `hidden_cos` 39곳·`hidden_jobs` 39건 중 다수가 위 유형(웹툰·MCN·애니 스튜디오·굿즈 커머스, 계약직 CS·현지화, 번역 프리랜서, 서구 대형사 Scopely·Roblox·Hasbro).
- **매주 재학습**: 예약 작업 "Job Radar 제외 규칙 주간 갱신"이 일요일 밤 새 hidden_cos·hidden_jobs를 보고 공통점이 있으면 위 규칙을 넓히거나 회사를 HIDE_CO에 추가함. 한두 건뿐인 패턴은 규칙으로 만들지 않음.

## 적합도 상한 규칙 (2026-12-12 사용자 결정)
- 필수 언어 부족 상한 (`score()`의 LANG_CAP): 원어민 20 / 비즈니스 70 / 일상 회화 80 / 기초·학습 중 상한 없음. 준비하면 노려볼 공고("목표")가 묻히지 않게 함. 원어민 요구만 강하게 막음.
- 한국어를 요구·우대하는 공고(koWanted): +12점(다른 언어가 부족하면 +15), 언어 상한도 20~30 올림(KO_LIFT, 제목에 한국이 있으면 30).
- 서브컬처 게임사 우선: SUBGAME_CO +14점, SUB_CO +5점. 한국어 가산과 함께 상한을 적용한 뒤에 더함(상한에 걸린 공고끼리도 순서가 바뀌게). 최대 100점, 먼 근무지에는 가산 없음.
- 근무지: 미국·유럽 등(`FAR_CC`, 나라 미상이면 지명 `FAR_LOC_RE`)은 상한 30, 추천 탭 제외, 기본 숨김. 한국 근무·한국 사무소 공고(`KO_BASE_RE`)는 예외. 필터 "미국·유럽 근무" 버튼(또는 내 스펙 설정)으로 보이기.
- 추천 탭: 필수 조건 미충족 0개 + (60점 이상이면서 부족한 필수 조건이 원어민 아닌 언어뿐인 공고 = 목표 후보). 미국·유럽 제외.
- 효과(실제 스펙 기준, 화면 공고 약 1,600개): 80점↑ 16→48, 60~79점 76→629, 추천 129→746.
- 경력 하한(2026-12-12): 점수 계산은 게임 경력을 최소 12개월로 셈(`monthsFit()`). 내 스펙 화면·DB에는 실제 개월 수 그대로.

## 수집 단계 제외 (2026-12-12, `tools/pwa_prune.py`)
- 점수가 오를 수 없는 공고는 폰 앱 데이터에 넣지 않음(비공개 스펙 없이 판단):
  - far: 미국·유럽 등 먼 근무지(한국 근무·한국 사무소 예외) — 수집 후보 단계에서 바로 거름
  - native: 한국어·영어가 아닌 언어를 원어민 수준으로 요구 (사용자는 한국어·영어 원어민)
  - years: 필요 경력 5년 이상(`min_years_months` ≥ 60)
- 매일 수집(actions_collect.py)이 자동 실행. 열린 공고만 대상, 빠진 공고는 `pwa/data/pruned.json`에 사유와 함께 보관(삭제 아님).
- 2026-12-12 첫 실행: far 215 · native 38 · years 311 = 564건 이동. claude.ai 앱 DB의 공고는 그대로(앱에서 상한·숨김으로 처리됨).
- 직무 가중(2026-12-12): 사업PM·퍼블리싱·IP·사업개발(BD)·마케팅(`job_type` bizpm·publish·ip·bd·mkt)이 핵심. 그 밖의 직무(운영·CS·현지화·개발PM 등)는 −10점, 한국어·서브컬처 가산도 절반.
- 경력 요구(가산 뒤에 적용, 내 경력은 1년으로 셈): 2년 요구 −5점, 3~4년 요구 최대 70점, 5년↑는 수집에서 제외.

### 사용자 목표 (2026-12-13, 설문 답변)
- 나라: 한국·중국·일본·싱가포르 차이 없음(국가 가중 없음). 미국·유럽 처리는 그대로.
- 직무(`roleTier`): 핵심 0점 = 사업PM·서비스/라이브 PM(`LIVEPM_RE`)·IP·라이선스·콜라보·퍼블리싱·BD / 마케팅·커뮤니티 −5 / 그 밖(운영·CS·현지화·데이터·개발PM·제작진행 등) −10 + 가산 절반.
- 언어(`langCap`): 일본어 비즈니스 부족 상한 80, 일본어 일상 회화 이하 상한 없음(일본어 공부 중). 중국어 비즈니스 70, 한국어·영어 외 원어민 20. 한국어 가산 유지(+12/+15).
- 회사 등급(`coTier`, 서브컬처 가산 대체):
  - S +16: HoYoverse·miHoYo, 쿠로, 하이퍼그리프(그리프라인), 넷이즈(아난타 등), 시프트업, 넥슨·넥슨게임즈·넥슨 재팬, 에피드게임즈(트릭컬), 프로젝트문(림버스), COVER(홀로드림 = hololive Dreams 운영사).
  - A +9: Cygames, Yostar(일본·상하이), 빌리빌리, 산바오, 만쥬, 레벨 인피니트, QualiArts(학마스), Colorful Palette(프로세카), 라센글(FGO), 애니플렉스, MIXI(몬스트), Happy Elements, XD, 블루포치(리버스:1999), 슈퍼크리에이티브(에픽세븐), 반다이남코, 스퀘어 에닉스, 세가·아틀라스, 코에이테크모, 포노스(냥코), 게임프리크·포켓몬, 페이퍼게임즈 — 가챠 매출 상위권 기준(eog.gg 순위를 사람이 확인해 보완할 것).
  - B +3: 그 밖의 서브컬처 회사(SUB_CO·SUBGAME_CO).
  - C −10: 라스트 오리진·브라운더스트2·로스트 소드 관련 공고(`TIER_C_RE`), 소규모 서브컬처 회사(isMinorCo).
  - "실팰"은 데이터에서 찾지 못해 미반영(회사·게임 확인 필요).
- 경력 규칙 유지(1년 하한, 2년 −5, 3~4년 최대 70). 90점 위는 압축(90 + 초과분×0.3)해서 상위 공고끼리 순서가 보이게 함.


## 회사 등급 (사용자 지정, 2026-12-13)
- 원본: `tools/company_tiers.json` (company_id → S/A/B/C/X). `apply_ui.py`가 앱의 `COMPANY_TIERS`에 넣고, 수집기(`collect/common.py`)는 X를 `EXCL_CO`에 더함. 등급을 바꾸면 JSON만 고치고 apply_ui → build_pwa → 배포.
- 목록에 없는 회사: 서브컬처 회사는 B(+3), 소규모면 C(−10), 그 밖 0. 라스트 오리진·브라운더스트2·로스트 소드 공고는 C.
- 위 "사용자 목표"의 S/A 추정 목록은 이 표로 대체됨. 프로젝트문·엘리멘타(실버 팰리스 = 실팰, 한국 지사 엘리멘타코리아도 같은 id `elementa`)는 열린 공고가 없어도 S.
- S (+16): netease, kuro, mihoyo, hypergryph, cover, sunborn, levelinfinite, nexon, nexonjp, gamefreak, hoyoverse, qualiarts, lasengle, arcsystemworks, epid, stellive, shiftup, nexongames, projectmoon, elementa
- A (+9): brave, anycolor, bushiroad, kadokawa, cygames, smilegate, animate, goodsmile, c-93f0258b, capcom, toho, sega, yostarjp, c-a6eb0891, yostarcn, c-bluepoch, c-pwrd, happyelements, xd, c-level5, manjuu, bandainamcokr, kojimapro, c-1b9637c2, c-bnstudios, c-colorfulpalette, c-leadcareer, aniplex, c-iriam, c-colorfulpalette-encore, nimble, c-cpencore
- B (+3): tencent, c-ca-anime, krafton, com2us, bandainamcoent, exnoa, koeitecmo, klab, headhunt, ncsoft, konami, c-4ccc2254, c-f77ee44d, riotgames, c-e32a40fd, neowiz, nelke, tms, platinumgames, hallab, crunchyroll, wemadeconnect, daewonmedia, c-hike, c-417195cb, c-ac89457f, c-b02687a5, c-f5a29c45, webzen, neople, madengine, movic, c-green-3947, pokemonkr, c-4aaac943, frontierworks, kakaogames, heartbeats, marioclub, plaion, shiftjp, c-5b79088d, c-38b99374, c-27e03831, c-d479d727, c-64283776, c-derage, c-green-7461, c-nextninja, plott, sumzap, wemade, c-4b22a1d9, c-4253ace8, c-b76c0d43, c-77228e05, c-7c0b8b75, c-d1b847f7, c-84af000f, c-ed2e94a6, c-5bb43ff2, c-e8acc63b, c-c8c397ca, c-1c58f0a0, c-a066dbe6, c-b9c4c269, c-c5b4377b, c-b2cff53a, c-7dbfb6e8, c-40e2fbeb, casoa, ctw, cr, garenajp, nowpro, flamehearts, gremory, fromsoftware, thefirst, c-43790df6, c-e616b972, c-5f5df81b, c-67c0ca46, c-9f586cb1, c-dfe20d8b, c-marvelous, c-df45364f, c-65433867, c-bd8973be, c-40ee068f, boi, c-cam, c-abema, c-studiojaemi, c-hikekr, c-keywords, c-acquire, c-creatures, c-lowiro, smarprise, playlist, c-green-6486, ensapia, c-sumzap, c-gemblo, c-bankofinnovation, c-activ8, c-thirtythree, smartbig, c-mariomuseum, epicgames, c-npixel
- C (−10): coly, poletowin, drecom, c-aiming, mixi, applibot, gearsecond, c-6cc14a85, c-33868851, c-30693f9b, 111percent, colopl, kamitsubaki, c-36479d87, c-a02e9224, c-0f14b053, c-62c21f3d, c-3419d48f, c-d806e551, c-7ab5aa02, c-90f741b2, c-98f855e4, c-9580c3cb, c-a39de758, sonymusic, spikechunsoft, lilith, c-e6cb7f10, supercent, 2k, c-7d2da7d1, c-ac5e7235, c-7f0cbf85, c-7b85ac31, c-f1c59f2c, c-fd33929c, c-f3b299c4, c-f7390902, c-1df1ebba, c-658aeee2, c-ad9992b7, c-fd3f69d8, c-6448fe6b, c-40b00afb, c-6988ea50, c-85ca057b, c-a9ef82b3, c-3b5f695d, nhn, colly, c-19bae326, a2o, c-a1e50b92, c-cc53db17, c-6586522a, c-77b18e42, c-209420e0, c-409dbd17, c-9e77e678, c-280f78eb, c-c25733f6, c-cd997412, c-69686e24, c-c7e770d8, c-ae05283d, c-3aa73859, c-1606d3ff, c-a04b5c4c, c-30336c88, c-b332e5fc, c-5ab14f1d, c-617f23c1, c-6d9b4ac1, c-00fa8c0a, c-0b40fbeb, c-412e14e4, c-82221db0, c-4d854ddd, c-53bad573, c-98f59e83, c-397b8627, c-eb32a605, c-4793d028, c-cbd29fc7, c-59d5e6e4, c-e2299fa2, c-5e733298, c-18a40b21, c-0103d1f0, c-74d91c8b, c-73816cb8, c-94c065b3, c-27fd9414, c-5b2068a7, c-96b03e00, c-06d2dd08, c-c64a4635, c-cab62444, c-5ee6a25f, c-ff71a8eb, c-39ccc378, c-d3ca1bb7, c-f68dad53, c-d4e1e314, c-c173a958, c-07201851, c-2f1a8649, c-8fae2e64, c-a83d39e2, c-1173f758, c-c608510f, c-64127c0a, c-86678d2a, c-831be2b9, c-3d4d2ee0, c-d31ea92d, c-e5b8616a, c-9cafed5c, c-5b84638e, c-4e34dbc7, c-83795fc2, c-bb585bd0, c-60a63ae4, c-a4d43f6d, c-182f8e68, c-275f008f, c-657421da, bable, jyp, hello82, c-a29cda81, c-15607897, c-764d95e3, c-ed95b98a, c-dcc5fc4e, c-b3202602, youngcha
- 제외 (숨김·수집 안 함): c-735b5efc (포노스, 2026-12-22 추가), papergames, donuts, wfs, c-687ceb3e, c-38a86e87, c-3f6ec653, c-29a41ced, c-bb969c0a, gravity, c-a7ecd594, c-85ac2f22, c-d6fc8019, c-5755f857, c-48173247, pokemoncenter, aidis, c-78ce9b8e, c-561f77ee, c-f9e5c27a, c-b8885132, c-ca8bd792, c-e27aa8d4, c-f8bfa7dc, c-e40cdfaa, c-4296f712, c-154e04b1, c-73691c1a, c-e9130504, c-03cb2e0e, c-6e75e1f6, c-a6b7bb9e, c-cb704007, c-71c92004, c-2903462b, c-7e5dd5ff, c-1e90d3ed, c-24e49031, c-9686a828, c-5541fdb9, c-f0639eb8, mutan, c-35c8e8ca, c-corie, bitmango, c-9226064f
- 직무 감점 조정(2026-12-13): 운영·커뮤니티·SNS·CS·굿즈 운영 −18 (제목으로도 판단, `OPS_RE`), 마케팅 −8, 그 밖 −10. 서비스·라이브·운영 PM(`LIVEPM_RE`)과 사업PM·IP·라이선스·콜라보·퍼블리싱은 0. −10 이상 직무는 가산 절반.
- 언어 상한 강화(2026-12-22): 가산을 더한 뒤에도 다시 적용(가산으로 상한을 넘지 못함). 부족한 필수 언어 상한(최종): 중국어 비즈니스 78·일상 회화 85 / 일본어 비즈니스 82·일상 회화 89 / 한국어·영어 외 원어민 20. 한국어를 원하는 공고는 상한 +4. "영어 또는 중국어"처럼 둘 중 하나면 되는 조건은 영어(원어민)로 충족. 우대 언어는 상한 없음. (앞의 "일본어 비즈니스 80" 규칙을 대체)
- 여러 직군을 한 번에 뽑는 공고(전 분야·전 직군·부문별 채용·"기획·프로그래밍·아트" 등, `MIXED_RE`)는 핵심 직무로 보지 않음(−10, 가산 절반).

## 맞춤 탭 (2026-12-22)
- 공고 화면 "맞춤" 탭 = 지금 지원해도 가능성 있음 + 원하는 방향 (`isMatch`, gk_ui.js).
  - 경력 요구 1년 이하(신입·무관 포함).
  - 부족한 필수 언어는 일본어(원어민 요구 제외)나 중국어 기초·학습 수준까지만 허용. 중국어 비즈니스 이상·원어민 요구는 제외. 언어 외 필수 조건이 부족하면 제외.
  - 핵심 직무(사업PM·서비스/라이브/운영 PM·IP·라이선스·콜라보·퍼블리싱) + 회사 등급 S·A.
  - 미국·유럽 근무 제외. 정렬은 적합도순.

## 그림 없는 공고 보강 (2026-12-23)
- 원인: 12/12 "공식 게임·애니 아트만" 정리로 `ART_X`(회사 사이트 배너·사무실 사진)가 300여 개 → 59개로 줄어, 대표 게임이 `ART_CO`에 없는 회사는 로고 카드가 됨. 수집기·빌드 문제는 아님(그림은 앱이 company_id·게임 이름으로 고르고, build_pwa가 art/ 전체를 복사).
- 추가한 ART_CO: ANYCOLOR→니지산지, 게임프리크→포켓몬, TMS→tmslab, 반다이남코코리아→테일즈, 아크시스템웍스→`ggst`(길티기어 스트라이브, Steam library_hero), XD→`convallaria`(소드 오브 콘발라리아, Steam library_hero), coly→`mahoyaku`(마법사의 약속 공식 사이트 og:image).
- 그림 없는 화면 공고 198 → 106. 공식 게임 아트가 없는 회사(굿스마일·애니메이트·EXNOA·아프리봇·넬케·GLOE·대원미디어·스텔라이브·라프텔 등)는 로고 카드 유지(공식 사이트 og:image가 로고뿐).
- 새 회사가 생기면: 대표 게임을 `ART_CO`에 넣는다(기존 art/ 파일 → 없으면 Steam `library_hero` → 공식 사이트 og:image 순, 로고·사무실 사진은 쓰지 않음).

## 오늘 새 공고 (2026-12-23)
- 기준 날짜 = 가장 최근 수집분(공고 `added`의 최댓값, `latestDay()`). 기기 날짜가 아니라서 수집이 없는 날에도 마지막 수집분이 보임.
- 홈 맨 위 "오늘 새 공고" 섹션(적합도순 5개 + "새 공고 N건 모두 보기"), 공고 > 새 공고 탭 기본 = 최근 수집분("MM.DD 수집분"), "최근 7일" 칩으로 넓힘. NEW 표시도 최근 수집분만.
- 비어 있으면 "다음 수집: 매일 08:43·17:43" 안내(GitHub Actions 일정과 맞출 것).
- 호요버스·미호요(2026-12-23): 공고에 게임 이름이 있으면 그 게임 그림(원신·스타레일·젠레스 존 제로 `zzz`(공식 사이트 og:image, 하단 배너 잘라냄)·붕괴3rd), 없으면 원신·스타레일을 번갈아. 게임 이름은 대소문자 무시, 스타레일·젠레스를 붕괴3rd보다 먼저 확인.
