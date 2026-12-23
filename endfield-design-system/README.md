# 엔드필드 스타일 디자인시스템

내용만 적으면 엔드필드 2.0 방송 화면과 게임 UI의 그래픽 스타일로 PPT와 웹 화면이 나옵니다.

## 쓰는 법
Claude에게 이렇게 말하면 됩니다: **"엔드필드 디자인으로 ○○ 발표자료 만들어줘"**
(이 저장소를 연 세션에서 `endfield-design` 지침이 자동으로 쓰입니다.)

직접 실행: `src/build.sh examples/endfield-2-analysis.js 결과.pptx`

대표 예시는 `examples/endfield-2-analysis.pptx`입니다. 내용이 하는 일에 맞춰 화면을 고른 14장입니다.

## 먼저 할 일: 글꼴 설치
Google Fonts에서 두 글꼴을 받아 압축 파일 안 `static` 폴더의 파일을 모두 설치합니다. 안 하면 글자 모양과 줄 위치가 달라집니다.
- [Noto Sans KR](https://fonts.google.com/noto/specimen/Noto+Sans+KR)
- [Outfit](https://fonts.google.com/specimen/Outfit)

## PPT에서 고칠 수 있는 것
| 대상 | 방법 |
|---|---|
| 글자 | 바로 수정 |
| 차트 | 우클릭 → 데이터 편집. 막대 속 그림은 그대로 따라 늘어남 |
| 사진 (`PHOTO`) | 우클릭 → 그림 바꾸기. 챕터와 카드 속 사진은 배경에 합쳐지므로 JSON에서 교체 |
| 판, 선, 이름표 | 바로 수정. `compose.js`로 만든 덱은 PowerPoint 도형입니다 |
| 색 | 디자인 → 적용 → 색에서 테마 색을 바꾸면 노랑·먹색·흰색 등 기본색이 전 장에서 함께 바뀜 (그라데이션 중간색과 질감은 제외) |
| 배경 질감, 깎은 면 숫자와 카드 그림, 큰 영문 (`ART LAYER`) | 그림이라 이동·크기·삭제만 가능 |

## 파일
- `endfield-design-spec.md`: 디자인 규칙과 수치
- `kit/`: 색·판·질감·레이아웃 (웹과 PPT가 함께 씀)
- `src/`: PPT와 사이트를 만드는 도구
- `examples/`: 분석 PPT, 샘플 PPT 2개, 샘플 사이트

팬이 개인용으로 만든 스타일 연구입니다. 게임 로고, 캐릭터, 원본 그림은 들어 있지 않습니다. 아이콘은 Material Design Icons(Apache-2.0)입니다.
