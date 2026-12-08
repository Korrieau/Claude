# ananta-countdown

무한대(ANANTA) 글로벌 출시 카운트다운 데스크톱 위젯 (Windows x64, 개인용)

- 출시 시각: 2027-01-15 11:00 KST (기기 시계로 계산, 시간대는 +09:00 고정)
- 다운로드: [ananta-countdown-win.zip](https://media.githubusercontent.com/media/Korrieau/Claude/claude/eloquent-einstein-56jcg3/ananta-countdown/release/ananta-countdown-win.zip) → 압축 해제 후 `ananta-countdown.exe` 실행
- 제작 방식: [docs/how-it-was-made.md](docs/how-it-was-made.md)

![디자인 시안](docs/screenshots/design-themes.png)

## 형태
사각형 창이 없습니다. 바탕화면 위에 **공식 캐릭터(또는 로고) + 남은 시간**만 떠 있습니다.
빈 곳(투명 부분)은 클릭이 뒤 창으로 그대로 통과합니다.

## 디자인 시안 6종 (옵션 창에서 선택)
| 시안 | 구성 |
|---|---|
| 사전예약 씬 | 공식 사이트 사전예약 화면의 시예·주인공·타피 + 큰 숫자 (일:시 / 분:초) |
| 메인 듀오 | 공식 홈 첫 화면 두 캐릭터 + D-day, 시:분:초 |
| 타피 / 주인공 / 시예 | 캐릭터 1명 + D-day, 시:분:초 |
| 로고 | 공식 로고 그리기 연출 + D-day, 시:분:초 |

## 사용법
- 캐릭터나 글자를 끌기: 이동
- Ctrl + 마우스 휠: 크기 조절
- 더블클릭 또는 ⚙ 버튼: 옵션 창 (마우스를 올리면 버튼 표시)
- Ctrl+Shift+A: 보이기/숨기기
- 트레이 아이콘: 보이기/숨기기, 옵션, 항상 위, 종료
- 옵션: 디자인 시안, 언어(한/영), 크기 S/M/L/XL, 불투명도, 항상 위, 효과
- 설정 자동 저장 (`%APPDATA%/ananta-countdown/settings.json`)

## 에셋 출처 (모두 공식)
| 파일 | 출처 |
|---|---|
| assets/img/char-taffy.png, char-lead.png, char-shiye.png, scene-leaves.png | anantagame.com 사전예약 화면 |
| assets/img/hero-chars.png | PlayStation Store 공식 HERO_CHARACTER 이미지 |
| assets/img/logo.png | PlayStation Store 공식 LOGO 이미지 |
| assets/img/logo-outline-sprite.png, icon.ico | anantagame.com 로딩 화면 sprite, favicon |
| assets/fonts | 공식 사이트가 쓰는 ANANTA 전용 숫자 폰트, Bebas Neue, MiSans, Noto Sans KR |

## 빌드
```
npm install
npm run pack:win
```
