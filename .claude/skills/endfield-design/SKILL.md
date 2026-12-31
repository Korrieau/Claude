---
name: endfield-design
description: Build PowerPoint decks, web and mobile pages, posters, banners or images in the Arknights Endfield 12/29 livestream and game UI style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---

# Endfield design system

Everything is in `endfield-design-system/`. Read `design-rules.md` first. `broadcast/` explains, screen by screen, what was being said and why the design answered that way; open the segment that matches the user's subject.

## Which tool
- Plain requests (a deck, report, notice, event) without game art: use the packaged skill, `endfield-design-system/plugin/skills/frontier-design/SKILL.md`. Screens are picked by code (CV SB NW EX CM DT FL ED, 69 in all; list in its `guide.md`).
- A Claude Slides deck or Design canvas: link the design system artifact "프런티어 디자인 시스템" and follow its README.
- Broadcast replicas with game art, other page sizes, or changes to the system itself: the method below.

## Method
1. Understand the content before drawing: what does each page have to do? Look it up in the table in `design-rules.md` section 1 and in `EF.purposes` (`system/guide.js`: 20 purposes with recommended scenes and a mixed set).
2. Pick the space: `wide` 1920x1080, `phone` 1080x1920, `poster` 1240x1754, `square` 1080x1080, `banner` 1920x640.
3. Per page pick a **scene** (closest to the broadcast, 44 types named after what the broadcast used them for: "파괴된 프로토콜 타입", "와파린 타입", "축제의 선물 타입"...; name, key and group are in `system/scene-names.js`; when the user names a type, use that scene) or a **look x form** (21 looks x 15 forms) for charts, tables and long lists. Never the same composition twice in a row, except chapter titles.
4. Gather real pictures that prove the sentence beside them. No picture: leave `img` out and give an `icon`. Never fill with an unrelated picture, never draw or model people or objects, no presenters' faces.
   Analysis pages: `stage versus lanes trend merge parts ledger roster gauge panes` inside a `brief` frame; read "게임 화면으로 분석을 설명할 때" in `design-rules.md` (board fixed, only state changes, light only what is discussed, yellow = chosen, red = lost).
   System analysis and competitor comparison: `thesis hud purse census relay react breaker gapline rivals position months spike causes answer verdict moves origins` (`system/scenes-i.js`), full example `system/examples/combat-analysis.json` (blue, 18 pages). One `hue` for the whole deck; label opinions and estimates on the page.
   Anything newly drawn (plate, bar, chart, link) uses `system/material.js` (`slab sheet strap gold comb bar rod joint relicCard`), never a flat rectangle.
5. Write a job file, build, look at every page at full size, fix, build again.

```json
{"title":"...","mot":"talk","pages":[
 {"scene":"edge","tone":"orange","space":"wide","content":{"title":"...","kicker":"...","date":"2027/01/28","sub":"...","img":"pic.jpg","word":"LATIN","brand":"OWN NAME"}},
 {"look":"cobalt","form":"schedule","content":{"title":"...","axis":["1/7","1/14"],"items":[{"k":"...","t":"...","from":0,"to":1,"hot":1}]}}]}
```

```bash
cd endfield-design-system/system; export NODE_PATH=$(npm root -g)
node make.js job.json out.pptx          # or out.html, or a folder name for PNG
node make.js job.json out.pptx --film   # --talk (PPT default), --film (web default), --still
./preview.sh out.pptx dir               # LibreOffice preview
```

Picture paths are relative to the job file. Field names: `sample` in `scenes*.js` for scenes, `EF.fields` in `guide.js` and `samples.js` for forms. `box:[x,y,w,h]` places the picture in wide scenes. `word` and `brand` are Latin decoration. `*word*` is bold.

Reading frame, for analysis and walkthrough decks: add `brief` to a wide page and the screen shrinks into a frame with a chapter rail on the left and one conclusion at the bottom. Shared parts go in `defaults.brief`.

```json
{"defaults":{"brief":{"title":"Deck\nname","icon":"layers","chapters":[{"t":"결론","icon":"flag-checkered"}]}},
 "pages":[{"scene":"route","content":{},"brief":{"ch":0,"claim":"one-line conclusion","detail":"evidence","fig":"+4","figk":"what the\nnumber is",
  "tips":[{"x":820,"y":520,"w":560,"to":[1010,380],"r":34,"t":"name","d":"text with *emphasis*","c":"yellow","icon":"routes"}],"zoom":[200,0,1520]}}]}
```

`tips` are game tooltips that point at the proof; keep them off the copy they explain. Tip and zoom coordinates are in the screen's own 1920x1080. Leave `brief` off the cover. `examples/protocol-analysis.json` is a full 13-page example: choose for each point the game screen that does the same job (difficulty dial for difficulty, trait book for variety, settlement for the conclusion), and put own opinion in `panes`, labelled as opinion.

Numbers over time go in `gauge` (native line or bar chart; `items` line up with the points and say why each moved). Two sides go in `panes`.

Own-content fields added after stress tests (worked examples: `system/examples/sample-*.json`): `hue` recolours any wide screen; `edge` without a picture takes `hero:{n,u,t}` (large printed number) and `dnote`; `panes` takes `on` (index of the side that carries the hue) and item `n` (big figure); `gauge` stays in the deck hue unless items have negative `n` or `bad:1`, and `chart.min` sets the axis start; `merge` `keep:1` = parts are not consumed; `voyage` items take `at:[x,y]`, `off:1` (not on the path), `icon`; `route` items take `good`/`less`, plus `clabel cicon ticon endicon`; `settle` prints signs exactly as given. Game words, skulls, stars and warnings appear only if you pass them.

To keep an abstract live ground (`settle-live`, `codex-live`, `dial-live`, `team-live`, `record-live`, `moment-live`, `relic-live`, `route-live`) under own content, pass `gimg` with `baked:1`.

Colour: one hue per subject, the same `tone` on every page of a deck; vary only the ground (`content.mood`: `paper`, `night`, `peak`) and the amount of hue. Keep hue on the one thing being said (about 8% of the page), whites truly white, blacks truly black, `peak` on one or two pages at most. Never give chapters their own colours. See design-rules.md section 2.

Sample plates: many scenes ship a live frame with the lettering lifted (`baked:1`, picture in `img` or `gimg`). It is used only for the first tone, wide space and unchanged `word`/`brand` (plus `sample.lock`); anything else switches to `other` (drawn ground + cut-out). `timg`/`tset` give the picture and its settings for the other spaces. For the user's own content set `img` and leave `baked`, `gimg` and `other` out. `edge` keeps its live side panel per tone (`plates`) with any picture. `other.tint` overrides pictures for the other tones. Scenes built from `groups` (`gearset`, `benefits`, `roadmap`) also accept a flat `items` list. Empty parts are left out, so give only the fields you have.

## Rules that get broken most
- `make.js` prints `확인` for overlaps and cut text. Shorten the copy; do not shrink the type.
- Colour has a meaning (rules section 2). Orange, yellow and lime together only for gifts; yellow in game UI only for selected or pressable.
- With a presenter, pages stay still. Alone, they build in order. Do not mix.
- Dates, amounts and names must be checked. Mark estimates and examples as such.
- No official logos or copyright marks. The user's own word goes where a logo would.
- Game captures and official art stay out of git: `system/art/`, `system/sprites/s-*.jpg`, `system/sprites/scenes.jpg` and `local/` are ignored.
- LibreOffice cannot show gradient text; PowerPoint can. Say so if it matters.

## Changing the system
`core.js` primitives, `scenes*.js` scenes, `scenes-tall.js` the other spaces, `looks-*.js`, `forms.js`, `web.js` motion and HTML, `pptx.js` PowerPoint, `catalog.js` the 69 codes, names, families and sets, `studio/` the Studio app. After a change run `node scene-shots.js out ../local/art - - phone` (and the other spaces) and `node matrix.js out wide,phone`; both print layout faults. After adding a scene, name it in `scene-names.js`, give it an entry in `scenes-tall.js`, give it a code in `catalog.js` and a neutral example in `starter.js`, and run `node studio/thumbs.js`. Then validate a PPTX with the pptx skill's `validate.py`.

Needs Node with Playwright and Chromium, Python with Pillow, LibreOffice and Poppler for previews, static Noto Sans KR and Outfit in `~/.fonts`.

## Releasing
All in `system/`, with a fresh output folder each time:
```bash
node studio/build.js out links.json     # out/site (artifact files) and out/frontier-studio.html (single file)
node claude/build.js ds && node claude/pack.js ds   # ds/project: the design system artifact; patch only changed files, design-system.json last
node claude/ship.js ds/project ../plugin && claude plugin validate ../plugin
```
Nothing released may read `system/art/`: the open engine (`open.js`, `EF_OPEN=1`) leaves it out. Raise `VERSION` in `claude/ship.js` when the plugin changes.
