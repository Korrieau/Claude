---
name: frontier-design
description: 발표 자료, 보고서, 소식, 행사 안내를 프런티어 디자인(게임 방송과 게임 화면 스타일)으로 만듭니다. "프런티어 디자인", "엔드필드 스타일" 발표나 PPT를 부탁할 때 씁니다.
---

# 프런티어 디자인

화면 69종 가운데 할 말에 맞는 것을 고르고 글을 넣으면, 판과 무늬까지 글에 맞춰 새로 그립니다. 이 폴더(`${CLAUDE_SKILL_DIR}`) 안에 필요한 것이 모두 있습니다. 색만 베낀 네모를 직접 그리지 마세요.

## 만드는 순서
1. **`guide.md`를 읽습니다.** 화면 분류표, 바로 쓰는 한 벌, 색과 글자와 말투의 규칙이 있습니다.
2. **한 장에 한 문장**으로 줄거리를 적습니다. 숫자와 날짜는 받은 자료에서만 가져옵니다. 지어낸 예시, 의견, 추정은 화면에 그렇다고 적습니다.
3. **문장이 하는 일로 화면을 고릅니다.** 갈래는 여덟입니다: CV 표지와 장 제목, SB 인물과 물건, NW 소식과 안내, EX 설명과 구조, CM 비교와 선택, DT 숫자와 변화, FL 순서와 목록, ED 결론과 마무리. 고른 화면마다 `screens/<번호>.md`(글자 길이, 내용 예시)를 읽고 `screens/<번호>.webp`로 생김새를 봅니다. 같은 화면을 이어서 두 번 쓰지 않습니다.
4. **`deck.json`을 씁니다.** 작업 폴더에 만들고, 그림은 그 옆에 둡니다. 전체 예시는 `tools/example.json`입니다.

```json
{"title":"3분기 정리","hue":"cobalt",
 "brief":{"title":"3분기\n정리","icon":"layers","chapters":[{"t":"결론","icon":"flag-checkered"},{"t":"근거","icon":"chart-line"}]},
 "pages":[
  {"id":"cover","screen":"CV-01","notes":"발표자 메모","content":{}},
  {"id":"sales","screen":"DT-01","brief":{"ch":1,"claim":"이 장의 결론 한 줄","detail":"근거 한 줄"},"content":{}}]}
```

   - `hue`: `yellow` `amber` `cobalt` `red` `orange` `jade` 가운데 하나를 자료 전체에 씁니다.
   - `brief`: 왼쪽 목차와 아래 결론 줄입니다. 분석 자료의 본문 장에만 붙이고 표지에는 붙이지 않습니다. `ch`는 0부터 셉니다. 안 쓰면 맨 위의 `brief`도 지웁니다.
   - `icon`: `assets/icons/icons.json`에 있는 이름만 씁니다.
   - `*낱말*`은 굵은 글자, `\n`은 줄바꿈입니다.
5. **만듭니다.**

```bash
node "${CLAUDE_SKILL_DIR}/tools/make.js" deck.json deck.pptx     # 파워포인트
node "${CLAUDE_SKILL_DIR}/tools/make.js" deck.json deck.html     # 웹 파일 하나
node "${CLAUDE_SKILL_DIR}/tools/make.js" deck.json png/ --png    # 그림
```

6. **나온 말을 없앱니다.** `비어 있음`은 예시 자리를 빠뜨렸다는 뜻이고, `확인`은 글자가 넘쳤다는 뜻입니다. 글자 크기를 줄이지 말고 말을 줄이거나 다른 화면을 고릅니다.
7. **`--png`로 뽑아 모든 장을 눈으로 봅니다.** 이웃한 장이 비슷해 보이거나, 그림이 옆 문장과 상관없거나, 빈 곳이 크면 화면을 바꿉니다.

## 클로드 슬라이드로 낼 때
프런티어 디자인 시스템 아티팩트를 쓸 수 있으면 그것을 연결하고 `node tools/make.js deck.json out/`가 만든 `out/project/`를 슬라이드에 올립니다. 그 아티팩트를 쓸 수 없으면 파워포인트나 웹으로 냅니다.

## 스튜디오 파일
프런티어 스튜디오에서 저장한 프로젝트 파일도 `deck.json` 자리에 그대로 넣을 수 있습니다.

## 꼭 지킬 것
- 예시 글자와 예시 사진(`assets/photos/`)을 완성본에 남기지 않습니다.
- 그림은 옆 문장의 증거일 때만 넣습니다. 없으면 숫자나 글자가 주인공인 화면을 고릅니다.
- 공식 로고, 게임 캐릭터, 저작권 표기를 넣어 공식 자료처럼 보이게 하지 않습니다.
- 파워포인트를 받는 사람에게 알립니다: Noto Sans KR과 Outfit 글꼴을 설치해야 모양이 맞습니다.

## 필요한 것
Node 18 이상과 Playwright의 크로미움. 없으면 `npm i playwright && npx playwright install chromium`을 하고, 이미 있는 크로미움은 `CHROMIUM=/경로`로 알려 줍니다. 설치할 수 없는 곳이면 만들 수 없다고 말하고 `deck.json`을 건넵니다. 스튜디오의 "파일 열기"로 열면 그대로 이어서 만들 수 있습니다.
