# ananta-countdown

무한대(ANANTA) 글로벌 출시 카운트다운 데스크톱 위젯 (Windows x64, 개인용)

- 출시 시각: 2027-01-15 11:00 KST (기기 시간 기준으로 계산하고, 시간대는 +09:00으로 고정)
- 다운로드: [ananta-countdown-win.zip](https://media.githubusercontent.com/media/Korrieau/Claude/claude/eloquent-einstein-56jcg3/ananta-countdown/release/ananta-countdown-win.zip) → 압축을 풀고 `ananta-countdown.exe` 실행
- 제작 방식: [docs/how-it-was-made.md](docs/how-it-was-made.md)

## 사용법
- 창 아무 곳이나 끌기: 이동 / 가장자리 끌기: 크기 조절
- 마우스를 올리면 오른쪽 위에 ⚙(설정), ―(숨기기) 버튼 표시
- Ctrl+Shift+A: 보이기/숨기기
- 트레이 아이콘: 보이기/숨기기, 항상 위, 종료
- 설정은 자동 저장 (`%APPDATA%/ananta-countdown/settings.json`)

## 설정 항목
언어(한/영), 크기 S/M/L/XL, 불투명도, 배경(끔/키아트/TGS 키비주얼/출시 트레일러/하이라이트 영상),
배경 투명도(불투명/반투명+진하기/투명), 항상 위, 효과, 초 표시, 캐릭터(기본 끔: 타피/주인공/흑발 소녀/듀오) + 위치

## 에셋 출처 (모두 공식)
| 파일 | 출처 |
|---|---|
| assets/img/logo.png | PlayStation Store 공식 상품 페이지 LOGO 이미지 |
| assets/img/keyart-bg.jpg, keyart-chars.png | PlayStation Store 공식 배경/캐릭터 이미지 (공식 사이트 메인 화면과 같은 구성) |
| assets/img/taffy.png, char-lead.png, char-shiye.png, logo-outline-sprite.png, icon.ico | anantagame.com 공식 사이트 |
| assets/img/keyart-tgs.jpg | anantagame.com 일본 공식 뉴스 (TGS2025 출전 키비주얼 2560×1440, 글자 없는 부분만 잘라냄) |
| assets/video/launch-trailer.mp4 | Steam 공식 "Launch Date Trailer" (720p, 소리 제거) |
| assets/video/highlight-1~5.mp4 | Steam 공식 상점 페이지 하이라이트 영상 (각 약 11초) |
| assets/fonts | 공식 사이트에서 쓰는 Bebas Neue, MiSans, Noto Sans KR |

영상 파일은 용량 때문에 git에 넣지 않습니다. 배포 zip에는 포함됩니다.

## 빌드
```
npm install
npm run pack:win
```
