# 니코니코 보강 수집 (collect.md)

- 스크립트: scripts/nico_native.py (TOP=3000, 월별 UTC 기준)
- API: snapshot.search.nicovideo.jp (키워드 없음, startTime 월 범위, 조회수 내림차순, 100개씩 페이지)
- 출력: data/raw/nico_native_v2.json  {월: [[contentId, views, comments, mylists, likes, tags, startTime, lengthSeconds, genre, title], ...]}
- 요청 간격: 1.0초 (Guarded)

## Smoke 결과 (2026-12-20)
```
$ python3 nico_native.py 3000 --smoke
2020-01 200 ['sm36203178', 5014690]
done 2 requests
```
판정: 정상. 200건 반환, 필드 채워짐. 파싱 수정 없음.

## Full 실행
- 명령: nohup python3 nico_native.py 3000 > ../data/logs/nico.out 2>&1 &
- 차단(exit 3) 시: 1시간 대기 후 같은 명령 재실행 (이어서 진행됨)

## Full 실행 결과 (2026-12-20)
- 범위: 2014-12 ~ 2026-11 (144개월), 월별 상위 3,000건 (조회수 내림차순)
- 총 429,885행 (월별 저장 형식은 위 "출력" 참고)
- 실행 방식: 포그라운드 청크 (timeout 570초) + 공유 폴더 저장. 중간에 네트워크 오류(ProxyError)로 1회 중단 후 재개.
- 예외: 2024-07 은 3,000건이 아니라 885건만 반환됨. 여러 번 재요청해도 같은 885건이라 API 쪽 제한으로 보임 (차단 아님). 이 달은 보강 데이터가 적음.
- 전 기간 exit 3(차단) 없음.
- 아카이브: data-archive/nico-raw.tar.xz (raw/nico_native_v2.json)
- 로그: data/logs/nico.json
