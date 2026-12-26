# 인계 메모: 서브컬처 캐릭터 인기도 월별 추적

작성: 2026-12-17 22:35 UTC / 브랜치 `claude/lucid-fermat-skiyfg` / 프로젝트 폴더 `char-popularity/`

## 0. 새 세션에서 가장 먼저 할 일 (중요)

1. **원본 데이터 복원.** `char-popularity/data/raw/`는 `.gitignore` 대상이라 저장소에 없음. 22:31 UTC 스냅샷을 압축해 커밋해 둠.
   ```
   cd char-popularity && tar -xJf data-archive/raw-snapshot.tar.xz -C data
   ```
2. **SessionStart 훅 주의.** `.claude/settings.json`의 훅이 세션 시작 때 `scripts/start_all.sh`를 실행함. 복원 전에 돌면 체크포인트가 없어서 Danbooru 등을 처음부터 다시 받기 시작함. 복원 전에 `pkill -f supervise.sh; pkill -f "python3 -u"`로 멈추고, 복원한 뒤 `./start_all.sh`로 다시 켤 것.
3. 이전 세션의 수집기는 모두 멈췄고, 20분 보고 타이머와 매시간 예약도 삭제함. 겹쳐 도는 작업은 없음.

## 1. 목표

- 2014-12 ~ 2026-11(144개월) 서브컬처(애니+게임) 캐릭터 인기도를 월별로 추적.
- 가설: "단기 인기 / 장기 안착 캐릭터 수가 해마다 거의 일정한가".
- 개인 조사. 데이터 양과 정확도가 우선.
- 단기/장기는 딱 나누지 않고 '상위권 체류 개월 수'를 연속값으로 봄. 참고선은 2개월과 12개월.
- 순위 구간은 1~50 / 51~200 / 201~1000을 따로 분석.

## 2. 정해진 기준 (사용자 결정)

- API 키가 필요한 소스 금지. 요청 제한을 지키고, 중간 저장으로 이어받기.
- 기업 캐릭터, 버튜버, 성인 포함. 성인은 on/off 지표로 봄.
- Danbooru 날짜는 업로드일 기준.
- 모바일/클라우드에서만 작업. 로그인이 필요한 곳은 쓰지 않음. 그래서 Pixiv R-18은 빠져 있음.
- 제외 소스: 위키피디아, 네이버, Gelbooru, Safebooru, yande.re("다 그게 그거"). 대신 레딧을 씀.
- 디시는 단독 캐릭터 갤러리는 무시하고 작품(IP) 갤러리만 봄.
- 수집할 때 IP 소속도 함께 정리. 대시보드에서 IP를 "기타"로 묶지 말 것.
- **"가중치 x"**: 종합 순위는 소스별 순위의 동일 비중 평균으로 바꿈(`build_outputs.py`의 `WEIGHTS`). 종합 순위 자체를 없애라는 뜻인지는 아직 답이 없음.
- **"픽시브는 단부루와 따로 볼 것"**: Danbooru가 고른 후보로 다른 소스를 잰 방식은 편향이 있다고 지적받음(아래 8번). Pixiv는 자체 순위로 독립 분석 중.
- 소통 방식:
  - 채팅으로 20분마다 짧은 진행 보고.
  - 아티팩트 중간본은 만들지 말 것. 마일스톤, 최종 때, 또는 요청받았을 때만 갱신.
  - 멈추지 말고 끝까지 알아서 진행.
- 대시보드는 PC용 인터랙티브. 모바일은 PC 버전을 그대로 반응형으로 이식. 수치만 말고 캐릭터·IP 이름을 함께 보여줄 것. 디자인은 사용자가 "레벨로그/리크루트 때 쓴 디자인"을 말했으나 저장소와 아티팩트에서 찾지 못함. 현재는 기본 팔레트를 씀.

## 3. 소스별 수집 방법과 상태 (22:31 UTC)

| 소스 | 방법 | 스크립트 | 상태 |
|---|---|---|---|
| Danbooru (메인) | 월별 전체 게시물 페이징, 캐릭터 태그 수, 등급별 집계. 의상 변형 태그는 기본 캐릭터로 합침 | `danbooru_monthly.py`, `fetch_implications.py`, `fetch_ip_tree.py` | 144/144 완료 |
| Pixiv 검색·소설, 니코니코, DLsite | Danbooru 월 상위 50명의 일본어 태그로 월별 건수(Pixiv은 AI 제외) | `crosscheck.py jp/jpb` | 144/145 사실상 완료 |
| Pixiv 한국어 태그 | 같은 방식 | `crosscheck.py kr` | 완료 |
| 빌리빌리 + Pixiv 중국어 | 중국어 이름+작품명. 빌리빌리는 월 4일 표본 | `crosscheck.py cn/cnb` | 98/145. 연결 오류가 잦음 |
| Pixiv 일간 랭킹 | 매일 상위 작품과 태그 | `pixiv_ranking.py` | 완료 |
| **Pixiv 자체 순위** | 일간 랭킹 태그를 Danbooru 캐릭터 사전(127,255명, 이름 인식용)으로 매칭해 월별 캐릭터 순위 생성 | `fetch_char_names_all.py`, `build_pixiv_native.py` | 완료 (월 약 785명) |
| Pixiv 자체 상위권 검색 수 | Pixiv 자체 순위 상위 200명의 월별 투고 수 | `pixiv_native_counts.py 200` | 159/28,800. 200명이면 50시간 이상 걸림. 100명으로 줄일지 사용자 답 대기 |
| 구글 트렌드 | KR/JP/US/TW/전 세계, 웹·유튜브. 현지어 키워드, 비슷한 인기끼리 묶어 사다리식 연결 | `trends.py`, `trends_ladder.py` | 완료 (값 있는 캐릭터는 상위권 일부뿐) |
| 디시인사이드 | 작품 갤러리의 월별 글 수(목록 페이지 표본 + 글 번호 보간) | `resolve_ip_targets.py dc`, `dc_gallery.py` | 113개 갤러리 완료 |
| 레딧 | Arctic Shift 아카이브. 서브레딧 월별 글 수 + 캐릭터 언급 수 | `resolve_ip_targets.py reddit`, `reddit.py`, `build_reddit_chars.py` | 118개 진행 중 |
| AniList | 즐겨찾기 수(현재값, 보조) | `anilist_favs.py` | 완료 |

운영 도구:
- `start_all.sh`: 모든 수집기를 중복 없이 실행.
- `supervise.sh`: 정상 종료할 때까지 재시작.
- `status.sh`: 한 줄 진행 상황.
- 로그는 `start_all.sh` 안의 `S=` 경로에 쌓임.

## 4. 파일 구조

- `char-popularity/data/raw/`: 체크포인트 JSON(저장소 제외, 0번 참고).
- `char-popularity/data/csv/`: 결과 CSV 40개. 소스별 월별 순위, 통합, 가설, 통계, 시장성, `pixiv-native-monthly-ranks.csv` 등.
- `char-popularity/scripts/build_all.sh`: 전체 재계산. 순서는 `build_master.py 50` → `extra_analysis.py` → `stats_more.py` → `ip_market.py` → `hypothesis.py` → `build_dashboard.py` → `build_mobile_report.py`.
  - `build_outputs.py`: 소스 로딩과 공통 데이터.
  - `dashboard_template.html`: 대시보드 템플릿.
- `char-popularity/dashboard/character-popularity-dashboard.html`: PC 대시보드(반응형, 약 7MB).
- `char-popularity/analysis-report.md`: 분석 보고서.
- `char-popularity/source-assessment.md`: 소스 평가.

## 5. 대시보드와 중간보고 페이지 (Claude 아티팩트)

- PC: slug `f9adfe02-2e6b-4f33-b5f9-2f55150c1546`, https://claude.ai/artifact/XqECHdnDSjE8AMrsR3xaXX
- 모바일: slug `032c5c80-891d-404e-a27b-525649be6b50`, https://claude.ai/artifact/1PjBpcfc3e4hkoybn9ko11. PC와 같은 반응형 HTML이고, CSV 다운로드 기능 선언됨.
- 갱신 방법: `publish_files`에 `character-popularity-dashboard.html`을 `index.html`로 넣음. 사용자 승인이 필요해서, 사용자가 자리에 없을 때는 실패한 적이 있음.
- 마지막 갱신: 22:10 UTC 무렵(핵심 소스 완료 시점). Pixiv 자체 순위 결과는 아직 반영 전.

## 6. 끝난 일

- 수집: 위 표의 완료 항목.
- 분석 탭:
  - 요약
  - 가설 검증: 24개월 진입 연도별 추적, 기준 29가지 민감도
  - 안착·흐름
  - 통계 분석: 로지스틱 회귀, 마르코프 전이, 지프, 변화점, 리드·래그 등
  - IP·시장성: 10가지
  - 캐릭터·IP
  - 캐릭터 탐색
  - 국가·커뮤니티
  - 데이터·방법
- 주요 결과 (Danbooru, 상위 50, 2016~2024 진입):
  - 반짝 약 60명/년, CV 13%.
  - 장기 2~15명/년, CV 57%, p=0.013.
  - 장기 예측 AUC 0.83.
  - 안착 캐릭터 30명 → 16명.
  - 투고 절반을 차지하는 IP 수 2개 → 9개.
- **Pixiv 자체 순위로 한 독립 재검증 (커밋 완료, 대시보드 미반영):**
  - 상위 50: 반짝 61~91명/년으로 비교적 일정. 장기 2~13명/년으로 크게 다름.
  - Danbooru와 같은 결론. 장기 캐릭터가 몰린 해는 다름(Danbooru 2020·2022, Pixiv 2021).
  - 결과는 `hypothesis-yearly.csv`의 basis `pixiv_daily_ranking`에 있음.

## 7. 남은 일

1. 사용자 결정 (2026-12-17 22:34 UTC):
   - (a) Pixiv 자체 상위권 검색 수는 **상위 100명**으로 줄임. `start_all.sh`를 `pixiv_native_counts.py 100`으로 바꿈.
   - (b) 합집합 재측정은 **하지 않음**. 사용자 원문: "각 조사처마다 따로 상위를 조사해야지". 소스마다 자체 상위 순위를 따로 만들어야 함. 소스별 방법은 아직 설계 전.
2. 대시보드에 "Pixiv 단독" 화면 추가. Pixiv 가설 결과를 캐릭터 이름과 함께 보여주고 Danbooru와 비교.
   - `hypothesis.py`의 `pixiv_search_own` basis는 `pixiv_native_counts` 수집이 쌓여야 계산됨.
3. 빌리빌리·레딧 수집 마무리.
4. 전부 끝나면: `build_all.sh` 실행 → `analysis-report.md` 최종화 → 두 아티팩트 갱신 → 사용자에게 최종 보고.
5. 20분 채팅 보고가 필요하면 새 세션에서 다시 설정.

## 7-1. 새 세션 환경 (2026-12-17 22:34 UTC)

- 작업 위치를 프로젝트 스레드로 옮김. 스냅샷 복원은 정상(344MB).
- 이 세션의 네트워크 설정이 www.pixiv.net, www.bilibili.com, arctic-shift.photon-reddit.com, trends.google.com을 막음. 그래서 Pixiv 상위권 검색 수, 빌리빌리, 레딧, 트렌드 수집은 멈춰 둠. 허용되면 `start_all.sh`로 체크포인트부터 이어짐.
- `status.sh`의 하드코딩 경로를 스크립트 위치 기준으로 바꿈.

## 8. 알려진 문제

- **후보 편향:**
  - Pixiv 검색·소설, 니코니코, DLsite, 빌리빌리, Pixiv 중국어·한국어, 트렌드, 레딧, 디시, AniList는 모두 Danbooru가 고른 캐릭터·IP만 잼.
  - 가설 수치는 Danbooru 순위만 써서 이 편향과 무관함.
  - 소스 간 상관과 시장성 분석은 편향되어 있음.
  - 다른 사이트는 과거 순위를 공개하지 않아서, 독립 후보를 만들 수 있는 곳은 Pixiv뿐.
- Pixiv는 로그인 없이 받아서 R-18이 빠짐.
- 니코니코는 2024-06~07에 사이버 공격으로 서비스가 중단돼 값이 비정상.
- 레딧은 2023-06 API 블랙아웃으로 일시 감소.
- 빌리빌리는 검색이 느슨해서 잡음이 많고, 프록시 연결 오류가 잦음.
- 구글 트렌드 KR/US/TW는 값이 있는 캐릭터가 적어서 참고용.
- 디시는 갤러리 개설 이후만 기록됨. 잘못 매칭된 갤러리 일부(삼성, 코코 등)는 제외함.
- `start_all.sh`의 로그 경로 `S=`가 이전 세션의 스크래치 경로로 하드코딩되어 있음. 새 컨테이너에서도 `mkdir -p`로 만들어지므로 동작은 함.
- 대시보드 HTML이 약 7MB라서 모바일에서 처음 열 때 느림.
