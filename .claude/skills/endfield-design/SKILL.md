---
name: endfield-design
description: Build PowerPoint decks, websites or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---
# Endfield design system

Everything is in `endfield-design-system/`. Read `endfield-design-spec.md` first; section 7 lists what gets rejected.

## Decks
1. Write a deck JSON. Copy field names from `examples/coffee-deck.json` (all 13 layouts) and `examples/travel-deck.json` (no pictures).
2. `src/build.sh deck.json out.pptx`. Fix every `CHECK` line by shortening copy, not by shrinking type.
3. `src/render.sh out.pptx dir` and look at every slide at full size.

Rules
- Choose the layout from the content. Never repeat one back to back. Never draw a slide from loose rectangles with python-pptx or pptxgenjs.
- `*word*` is bold. `\n` breaks lines. Body copy holds two or three short lines.
- `brand` is a Latin word of about 8 letters. `word` is one Latin word of 4 to 6 letters.
- Pictures are the user's own or empty slots. Never paste game captures, logos or characters. Do not model or illustrate pictures.
- Recolour with `tint`, `accent`, `acc` or `colors`; keep one accent per slide.
- Icons are file names in `icons/`. Add any missing Material Design icon as SVG.
- Mark invented numbers as examples.

New layout: add a function to `kit/layouts.js` from the existing parts (`label`, `black`, `hword`, `tex`, `pic`, `pill`, `X`). Copy must use `X()` as a direct child of the stage so it stays live text in PowerPoint. Write `/>` with a space before it after an unquoted SVG attribute.

## Sites and apps
Start from `examples/site/index.src.html`, build with `python3 src/site.py page.src.html out.html`. `kit/ef.css` has tokens and plates, `kit/ef.js` draws textures on `<canvas class="cv" data-tex="topo|stain|moire|halo|dome|dust|riso|micro|code">`. Text must stay readable on phones; honour reduced motion.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler for previews. Static Noto Sans KR and Outfit fonts go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on (weight number + name). They come from the npm packages or Google Fonts.
