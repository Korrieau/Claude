# char-popularity

서브컬처(애니+게임) 캐릭터 월별 인기도 추적 (2014-12 ~ 2026-11).
가설: "단기 인기 / 장기 안착 캐릭터 수가 해마다 거의 일정한가".

## 소스

| 소스 | 단위 | 범위 | 비고 |
|---|---|---|---|
| Danbooru | 월별 업로드 전수 집계 | 월 상위 1,000 | 메인. 전연령(g,s) / 성인(q,e) 분리 |
| Gelbooru | 캐릭터×월 검색 수 (웹페이지) | 상위 200 | API는 키 필요 → 웹페이지 사용 |
| Safebooru | 캐릭터×월 검색 수 | 상위 200 | 약 99%가 Danbooru 자동 복사본 → 독립 검증 가치 낮음 |
| Pixiv | 일본어 태그×월 검색 수 | 상위 200 | 비로그인 → 전연령만 |
| 니코니코 | 태그×월 동영상 수 | 상위 200 | 일본 영상 |
| 구글 트렌드 웹/유튜브 | 월별 관심도 | 상위 200, KR/JP/US/TW/글로벌 | 캐릭터 Topic ID 사용 |
| 위키피디아 | 월별 조회수 ko/ja/en/zh | 문서 있는 캐릭터 | 2015-07부터 |
| AniList | 즐겨찾기 현재값 | 매칭된 캐릭터 | 참고용 |

## 분류 열 (character-master.csv)

| 열 | 값 예시 | 출처 |
|---|---|---|
| char_id, danbooru_tag, name_en, name_ja | | Danbooru |
| work, franchise | Genshin Impact / HoYoverse 계열 | Danbooru copyright |
| char_type | anime_char, game_char, manga_char, novel_char, vtuber, vocaloid, corporate_mascot, original, other | 자동 + 검토 |
| work_media | anime_original, game, manga, light_novel, mixed | 자동 + 검토 |
| game_platform | mobile, pc, console, multi, - | 검토 |
| is_gacha | y/n | 검토 |
| work_country | JP, CN, KR, US, other | 검토 |
| company | 개발/퍼블리셔 | 검토 |
| work_year | 첫 공개 연도 | 검토 |
| gender | AniList gender | AniList |
| adult_share | 성인 비율 (Danbooru) | 계산 |
| wiki_ko/ja/en/zh, wikidata, anilist_id, trends_topic_id | | 매칭 |
| class_source | auto / reviewed / needs_review | |
