# Region 1: English probe results

Test date: 2026-12-20. Access test only. No collectors run. No login or API keys. One to three requests per site, 2+ seconds apart. Normal browser User-Agent.

## Summary table

| 사이트 | 접속 | 셀 수 있는 것 | 가장 오래된 달 | 자체 순위 가능 여부 |
|---|---|---|---|---|
| desuarchive.org /a/ (FoolFuuka API) | 일부 (API 됨, 웹 페이지 차단) | 게시글 수, 글 본문, 날짜, 스레드 번호 | 2015-01 데이터 확인 | 가능성 있음 (본문 텍스트 기준, 캐릭터명 매칭 필요) |
| arch.b4k.dev /vg/ (FoolFuuka API) | 됨 (API) | 게시글 수, 글 본문, 날짜 | 미확인 (2020-01 확인) | 가능성 있음 (동일 방식) |
| warosu.org /jp/ | 차단 (Cloudflare 403) | - | - | 불가 (현재 상태) |
| DeviantArt tag 페이지 | 됨 (1회 요청 성공) | 작품 목록 (날짜 정렬 여부 미확인) | 미확인 | 미확인 (정렬·페이징 추가 시험 필요) |
| Tumblr tag 페이지 | 차단 (JS 검증 페이지) | - | - | 불가 (현재 상태) |
| rule34.xxx (Danbooru API 형식 dapi) | 차단 (CAPTCHA 페이지) | - | - | 불가 (현재 상태) |
| Reddit (about.json) | 차단 (403) | - | - | 불가 (현재 상태) |

## Site notes

### desuarchive.org
- /a/ front page: 403, Cloudflare "Just a moment..." page.
- Search API `/_/api/chan/search/?boards=a&start=...&end=...`: 200, JSON.
- Jan 2015 query: 25 posts per page. The API reports total_found 1,476,761 and max_results 5000.
  - Caution: this total looks too large for /a/ alone. The API may not filter by board the way we expect. Verify before using the count.
  - Caution: max_results 5000 means one query returns at most 5,000 posts. Full-month coverage needs many narrow date ranges.

### arch.b4k.dev
- /vg/ search API, 2020-01-01 to 2020-01-31: 200, JSON.
- total_found 2,698,111 and max_results 3000. Same caution as above. The per-query cap is lower here.

### warosu.org
- /jp/ page: 403, Cloudflare challenge. Blocked at the first request.

### DeviantArt
- /tag/vocaloid: 200, about 1.2 MB HTML. Page content was not parsed. Date sorting and paging were not tested.

### Tumblr
- /tagged/hatsune-miku: 403, "Checking your browser... Javascript required". Blocked.

### rule34.xxx
- dapi query with tags and limit=1: returned a CAPTCHA page instead of XML. Blocked.

### Reddit
- r/awwnime/about.json: 403. Blocked. Other subreddits were not tested because the block is site-wide.

## Result by request count
- Total requests: 9 (8 first-pass, 2 checks on desuarchive and arch.b4k.dev, minus one shared sample). No site was hit more than 3 times.
- Stop rule: each blocked site was left after its first block sign.

## Risks
- Cloudflare and CAPTCHA blocks on the web pages (warosu, rule34, Tumblr, Reddit). These need a different route or should be dropped.
- FoolFuuka API results are capped per query (5,000 on desuarchive, 3,000 on arch.b4k.dev). Monthly collection needs day-by-day or hourly queries.
- The total_found values look too large. Check the board filter before trusting any count.
- Oldest usable month is confirmed only for desuarchive (2015-01). Arch.b4k.dev and DeviantArt are not confirmed.
- Name matching in post text will be noisy.
