# 엔드필드 스타일 디자인시스템

엔드필드 방송 슬라이드와 게임 UI를 분석해, 내용의 성격에 맞는 옷을 골라 PPT와 화면을 만드는 시스템입니다.

## 쓰는 법
Claude에게 이렇게 말하면 됩니다: **"엔드필드 디자인으로 ○○ 발표자료 만들어줘"**
(이 저장소를 연 세션에서 `endfield-design` 지침이 자동으로 쓰입니다.)

직접 실행: `src/build.sh examples/endfield-2-analysis.js 결과.pptx`

예시 두 개로 차이를 볼 수 있습니다.
- `examples/endfield-2-analysis.pptx`: 한 주제 발표. 옷 하나로 13장
- `examples/dialects.pptx`: 소식 모음. 같은 카페 소식이 성격에 따라 다른 옷을 입는 15장

## 먼저 할 일: 글꼴 설치
Google Fonts에서 두 글꼴을 받아 압축 파일 안 `static` 폴더의 파일을 모두 설치합니다. 안 하면 글자 모양과 줄 위치가 달라집니다.
- [Noto Sans KR](https://fonts.google.com/noto/specimen/Noto+Sans+KR)
- [Outfit](https://fonts.google.com/specimen/Outfit)

## PPT에서 고칠 수 있는 것
| 대상 | 방법 |
|---|---|
| 글자 | 바로 수정 |
| 차트 | 우클릭 → 데이터 편집. 막대가 따라 바뀜 |
| 사진 (`PHOTO`) | 우클릭 → 그림 바꾸기. 챕터와 카드 속 사진은 배경에 합쳐지므로 JSON에서 교체 |
| 판, 선, 이름표 | 바로 수정 |
| 색 | 디자인 → 적용 → 색에서 테마 색을 바꾸면 노랑·먹색·흰색 등 기본색이 전 장에서 함께 바뀜 (그라데이션 중간색과 질감은 제외) |
| 배경 무늬, 선 그림, 아이콘, 큰 영문 (`ART LAYER`) | 그림이라 이동·크기·삭제만 가능 |

## 파일
- `endfield-anatomy.md`: 해부. 무엇이 고정이고 무엇이 언제 바뀌는지
- `endfield-design-spec.md`: 만드는 규칙. 옷 고르는 순서
- `kit/program.js`: 발표용 옷. `kit/skin.js`: 소식별 옷과 UI 세 단계. `kit/core.js`: UI 부품
- `src/`: PPT와 사이트를 만드는 도구
- `examples/`: 분석 PPT, 샘플 PPT 2개, 샘플 사이트

팬이 개인용으로 만든 스타일 연구입니다. 게임 로고, 캐릭터, 원본 그림은 들어 있지 않습니다. 아이콘은 Material Design Icons(Apache-2.0)입니다.
