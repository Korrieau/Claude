# Pixiv 랭킹 보강 수집 - smoke 결과 (2026-12-20)

```
$ python3 pixiv_ranking.py 4 --smoke
2015-01 20150115 140
2015-01 20150116 140
pixiv ranking done 4 requests
```

판정: 정상. 0건 없음, 파싱 오류 없음. 두 날짜 모두 140개(순위 1~200 중 빠진 순위 존재, 2015년 당시 랭킹 특성으로 판단). 2페이지 기존 데이터에 3~4페이지 추가 확인.

전체 실행: nohup python3 pixiv_ranking.py 4 > ../data/logs/pixiv.out 2>&1 &
