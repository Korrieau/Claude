---
name: endfield-design
description: Build PowerPoint decks, web and mobile pages, posters, banners or images in the Arknights Endfield 12/29 livestream and game UI style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---

# Endfield design system

Everything is in `endfield-design-system/`. Read `design-rules.md` first. `broadcast/` explains, screen by screen, what was being said and why the design answered that way; open the segment that matches the user's subject.

## Method
1. Understand the content before drawing: what does each page have to do? Look it up in the table in `design-rules.md` section 1 and in `EF.purposes` (`system/guide.js`: 19 purposes with recommended scenes and a mixed set).
2. Pick the space: `wide` 1920x1080, `phone` 1080x1920, `poster` 1240x1754, `square` 1080x1080, `banner` 1920x640.
3. Per page pick a **scene** (closest to the broadcast, 31 types named after what the broadcast used them for: "파괴된 프로토콜 타입", "와파린 타입", "축제의 선물 타입"...; name, key and group are in `system/scene-names.js`; when the user names a type, use that scene) or a **look x form** (21 looks x 15 forms) for charts, tables and long lists. Never the same composition twice in a row, except chapter titles.
4. Gather real pictures that prove the sentence beside them. No picture: leave `img` out and give an `icon`. Never fill with an unrelated picture, never draw or model people or objects, no presenters' faces.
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

Sample plates: many scenes ship a live frame with the lettering lifted (`baked:1`, picture in `img` or `gimg`). It is used only for the first tone, wide space and unchanged `word`/`brand` (plus `sample.lock`); anything else switches to `other` (drawn ground + cut-out). `timg`/`tset` give the picture and its settings for the other spaces. For the user's own content set `img` and leave `baked`, `gimg` and `other` out. `edge` keeps its live side panel per tone (`plates`) with any picture. `other.tint` overrides pictures for the other tones. Scenes built from `groups` (`gearset`, `benefits`, `roadmap`) also accept a flat `items` list. Empty parts are left out, so give only the fields you have.

## Rules that get broken most
- `make.js` prints `확인` for overlaps and cut text. Shorten the copy; do not shrink the type.
- Colour has a meaning (rules section 2). Orange, yellow and lime together only for gifts; yellow in game UI only for selected or pressable.
- With a presenter, pages stay still. Alone, they build in order. Do not mix.
- Dates, amounts and names must be checked. Mark estimates and examples as such.
- No official logos or copyright marks. The user's own word goes where a logo would.
- Game captures and official art stay out of git: `system/art/`, `system/sprites/s-*.jpg` and `local/` are ignored.
- LibreOffice cannot show gradient text; PowerPoint can. Say so if it matters.

## Changing the system
`core.js` primitives, `scenes*.js` scenes, `scenes-tall.js` the other spaces, `looks-*.js`, `forms.js`, `web.js` motion and HTML, `pptx.js` PowerPoint, `studio.js` the chooser. After a change run `node scene-shots.js out ../local/art - - phone` (and the other spaces) and `node matrix.js out wide,phone`; both print layout faults. Then validate a PPTX with the pptx skill's `validate.py`.

Needs Node with Playwright and Chromium, Python with Pillow, LibreOffice and Poppler for previews, static Noto Sans KR and Outfit in `~/.fonts`.
