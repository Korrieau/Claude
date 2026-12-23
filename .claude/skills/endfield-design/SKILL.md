---
name: endfield-design
description: Build PowerPoint decks, websites or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---

# Endfield design system

Work in `endfield-design-system/`. Read `endfield-design-spec.md` first; it picks the dialect. `endfield-anatomy.md` holds the evidence behind each rule.

## Pick the dialect before drawing
- One subject from start to end (report, analysis, product talk): `kit/program.js`, one coat for the whole deck. The page's job picks the ground. Model: `examples/endfield-2-analysis.js`.
- A round-up of unlike news: `kit/skin.js`, one skin per item by its nature. Model: `examples/dialects.js`.
- A working screen or app: `k.app` with `base`, `domain` or `event`, plus parts in `kit/core.js`. Exit, main button and selection never move.
- New subject with its own season or brand: add a skin to `K` and one motif drawn from the subject. Set ground, hues, title frame, edge and motif together.

## Make a deck
1. Write one sentence per slide, then what that slide does (open, explain, rule, compare, system, table, goals).
2. Write a deck `.js`. Copy is `k.head/body/cap/num/title`; plates are `k.rect/poly`; pictures and patterns are `k.S/tex/art`.
3. `src/build.sh deck.js out.pptx`, then `src/render.sh out.pptx dir`. Look at every rendered slide.
4. `python3 src/measure.py dir program|ui|skin`. Fix every `CHECK` line and every flag by cutting parts or copy, not by shrinking type.

## Rules
- Yellow is a field in talks and a mark in UI. One yellow value tile per slide. Red only for lack or decline.
- Never put copy on hatching. Put a white plate under it.
- Line drawings only when they stand for a quantity or a gap. No invented 3D renders or character art.
- No buttons in decks unless the slide shows a screen.
- Never paste game captures, logos or characters. Mark invented numbers as examples and state sources.
- Korean unit words such as 만 go in `k.head` or `k.display`, not inside `k.num` spans, or they lose weight in PowerPoint.
- Charts from `k.bars` draw their own labels in PowerPoint; do not add a second set.
- Write `/>` with a space before it after an unquoted SVG attribute.

## Web
`kit/ef.js` draws the textures on canvas, `kit/ef.css` holds tokens. Follow the same dialect choice. Text must stay readable on phones; honour reduced motion.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler for previews. Static Noto Sans KR and Outfit go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on.
