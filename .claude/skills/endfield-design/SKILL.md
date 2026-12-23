---
name: endfield-design
description: Build PowerPoint decks, websites or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---
# Endfield design system

Everything is in `endfield-design-system/`. Read `endfield-design-spec.md` first; section 7 lists what gets rejected.

## Decks
Decide the whole deck first, then each slide. Read spec section 5-0. Do not pour copy into a finished screen.
1. Deck: split the story into at most three chapters (`require('kit/compose.js').chapters([...])`). Order: cover, answer cards, then per chapter one dark `k.opener` and bright content slides, sources last.
2. For each content slide write one sentence it must prove, name the shape of that content, and pick the skeleton from spec section 5.
3. Write a `.js` deck like `examples/endfield-2-analysis.js`. Content slides use theme `board` and `k.frame({ch,title,no,word,seed,point,src}, stage)`; only the stage (y 260-890) is yours. Cover and openers use theme `night`. Fill the main subject with printed art (`k.art1`, `k.bars` with `fill`), and leave comparison items plain grey. Vary `seed`.
4. `src/build.sh deck.js out.pptx`. Fix every `CHECK` line by shortening copy or moving things, not by shrinking type.
5. `src/render.sh out.pptx dir`. Look at every slide at full size, then at all slides side by side. Redo any slide that could hold different content without changing.

Rules
- Plates, bars, lines, cards and rings use `k.rect/poly/slab/line/dot/arc/hatch/card/bars`, so they stay native PowerPoint shapes. Only textures and sliced giant words are pictures.
- Every mark means something: hatch = empty or removed, black plate = settled, yellow = look here, floor lines = amount, crossed box = missing. No fake buttons, close, help or back icons.
- Five text roles only: display, title, head, body, cap, plus Outfit numbers. Never put Hangul in an Outfit run; set the unit as separate text.
- Colour: bright paper, yellow only for "look here", chapter hue only in printed art and edges. Never flood a slide with a saturated hue.
- One dominant subject per slide. Remove anything that does not support it.
- Mark estimates and own judgement on the slide. Check every number against its source.
- Never paste game captures, logos or characters. Do not model or illustrate pictures.
- The 13 JSON layouts (`examples/coffee-deck.json`) are for quick drafts and picture-led slides only.

New part: add it to `kit/compose.js`. New JSON layout: add a function to `kit/layouts.js` from the existing parts (`label`, `black`, `hword`, `tex`, `pic`, `pill`, `X`). Copy must use `X()` as a direct child of the stage so it stays live text in PowerPoint. Write `/>` with a space before it after an unquoted SVG attribute.

## Sites and apps
Start from `examples/site/index.src.html`, build with `python3 src/site.py page.src.html out.html`. `kit/ef.css` has tokens and plates, `kit/ef.js` draws textures on `<canvas class="cv" data-tex="topo|stain|moire|halo|dome|dust|riso|micro|code">`. Text must stay readable on phones; honour reduced motion.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler for previews. Static Noto Sans KR and Outfit fonts go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on (weight number + name). They come from the npm packages or Google Fonts.
