---
name: endfield-design
description: Build PowerPoint decks, websites or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---
# Endfield design system

Everything is in `endfield-design-system/`. Read `endfield-design-spec.md` first; section 7 lists what gets rejected.

## Decks
Read spec section 5-0 first. The original uses only two kinds of screen; never mix them and never pour copy into a finished screen.
1. Split the story into at most three chapters, one colour pair each (`red`, `blue`, `green`, `purple`; `cover` for the cover).
2. For each slide write one sentence it must prove and the job of its content. Claim with one protagonist: `k.op` (cover and first slide of each chapter). Compare, order, choose or check: `k.ui` with the in-game screen that does the same job (table in 5-0). Do not use one screen twice.
3. Write a `.js` deck like `examples/endfield-2-analysis.js` (`scene(k)` from `kit/scene.js`). The protagonist is the content itself (number, bars, ring) made with `k.hero`; everything it is compared with stays flat grey. Name the progress steps with `scene.route([...])` and mark the current one with `at`.
4. `src/build.sh deck.js out.pptx`. Fix every `CHECK` line by shortening copy or moving things, not by shrinking type.
5. `src/render.sh out.pptx dir`. Look at every slide at full size, then at all slides side by side. Redo any slide that could hold different content without changing.

Rules
- Plates, bars, lines, cards and rings use `k.rect/poly/slab/line/dot/arc/hatch/card/bars`, so they stay native PowerPoint shapes. Only textures and sliced giant words are pictures.
- Every mark means something: hatch = empty or removed, black plate = settled, yellow = look here, floor lines = amount, crossed box = missing. No fake buttons, close, help or back icons.
- Five text roles only: display, title, head, body, cap, plus Outfit numbers. Never put Hangul in an Outfit run; set the unit as separate text.
- Colour: white or grey ground, one hue pair per chapter, yellow in ui screens only for "look here", red only for what is broken.
- One dominant subject per slide. Remove anything that does not support it.
- Mark estimates and own judgement on the slide. Check every number against its source.
- Never paste game captures, logos or characters. Do not model or illustrate pictures.
- The 13 JSON layouts (`examples/coffee-deck.json`) are for quick drafts and picture-led slides only.

New screen or part: add it to `kit/scene.js`. New JSON layout: add a function to `kit/layouts.js` from the existing parts (`label`, `black`, `hword`, `tex`, `pic`, `pill`, `X`). Copy must use `X()` as a direct child of the stage so it stays live text in PowerPoint. Write `/>` with a space before it after an unquoted SVG attribute.

## Sites and apps
Start from `examples/site/index.src.html`, build with `python3 src/site.py page.src.html out.html`. `kit/ef.css` has tokens and plates, `kit/ef.js` draws textures on `<canvas class="cv" data-tex="topo|stain|moire|halo|dome|dust|riso|micro|code">`. Text must stay readable on phones; honour reduced motion.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler for previews. Static Noto Sans KR and Outfit fonts go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on (weight number + name). They come from the npm packages or Google Fonts.
