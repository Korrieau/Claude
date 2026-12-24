---
name: endfield-design
description: Build PowerPoint decks, websites or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---

# Endfield design system

Work in `endfield-design-system/`. Read `endfield-design-spec.md` first; it picks the dialect. `endfield-anatomy.md` holds the evidence behind each rule.

## Pick the screen by what the content does
Table in spec section 7. Talks: `kit/broadcast.js` (18 types). Working screens and apps: `kit/gameui.js` (13 types). Models: `examples/endfield-2-analysis.js`, `examples/screens-broadcast.js`, `examples/screens-ui.js`. If nothing fits, write a new type from the same parts; do not squeeze content into a near miss.
- One subject: one or two hues for the whole deck. A round-up of unlike news: a hue per item. `kit/harmony.js` derives partner, shade and light from one hue name.
- Standing content stays about 80 percent neutral. Limited or for-sale content lets the hue take the ground.

## What makes it look finished
- Five depths, always in order: far (graded, blurred photo), print (giant word, multiplied colour, halftone ghost), subject (sharp cut-out), glass (type), near (smeared). `F.img` ops: grade, ghost, subject, mirror, near, plane, bite.
- No flat plate, ever. `F.glass` skins itself. For any other rect add `sf.dark`, `sf.light` or `sf.folder` from `kit/surface.js`; chart columns use `sf.bar`. One inner pattern per plate.
- Titles carry two weights with `*stars*` on the part to remember. UI type is thin.
- Pictures are evidence. Before writing a deck about a real product, collect its real screens and official banners into `local/shots/<deck>/` (gitignored) and look at each at full size. Use `b.evidence` to bracket and number the parts being argued. Take the main hue from the subject's own interface. A picture that does not support the sentence beside it is removed. `examples/photos` (NASA) only tests parts; never use it in a real deck. Do not draw or model subjects.

## Make a deck
1. Write one sentence per slide, then what that slide does (open, explain, rule, compare, system, table, goals).
2. Write a deck `.js`. Prefer the kit's screen types; inside a new one copy is `F.type/line` or `k.head/body/cap/num/title`; plates are `k.rect/poly`; pictures and patterns are `k.S/tex/art`.
3. `src/build.sh deck.js out.pptx`, then `src/render.sh out.pptx dir`. Look at every rendered slide.
4. `python3 src/measure.py dir program|ui|skin`. Fix every `CHECK` line and every flag by cutting parts or copy, not by shrinking type.

## Rules
- Yellow is a field in talks and a mark in UI. One yellow value tile per slide. Red only for lack or decline.
- Never put copy on hatching. Put a white plate under it.
- Line drawings only when they stand for a quantity or a gap. No invented 3D renders or character art.
- No buttons in decks unless the slide shows a screen.
- The kit itself holds no game captures, logos or characters; an analysis deck may show them with a source line, kept out of git. Set `brand` to the subject. Mark invented numbers as examples and state sources.
- Korean unit words such as 만 go in `k.head` or `k.display`, not inside `k.num` spans, or they lose weight in PowerPoint.
- Charts from `k.bars` draw their own labels in PowerPoint; do not add a second set.
- Write `/>` with a space before it after an unquoted SVG attribute.

## Web
`kit/ef.js` draws the textures on canvas, `kit/ef.css` holds tokens. Follow the same dialect choice. Text must stay readable on phones; honour reduced motion.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler for previews. Static Noto Sans KR and Outfit go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on.

Version decks: `examples/version-*.js` are six complete looks (character, game-ui, live, myth, blueprint, trailer). Pick one, write slides with `slide()` from `examples/concepts.js`; `kit/detail.js` finishes every plate, picture and ground in that look. A bare flat rectangle on a content slide is a defect.

Deck laws: `kit/law.js` snaps type sizes and colours on every draw call; do not bypass it. Never use one composition twice in a deck, and use three equal cards at most once: derive the shape from the sentence (seven shots = seven points on a dial, degree of control = slider, growing choice = stairs). Run `python3 src/audit.py deck.pptx` before delivery and compare every `twins` pair by eye.

Craft: `kit/craft.js` adds the title unit, segmented rule, translucent gradient plates, mixed ground sheets and foreground scraps on its own. Call `g.tx`, `g.rect(..., {n:'KEY'})`, `g.im` and a full `GROUND` rect, never raw SVG replacements, or the slide loses its depth. Light on dark plates is amber, never yellow.

Covers and people: use `kit/hero.js` (archive, plates, sheets, burst, arcs, spectrum, petals) as in `examples/version-live.js` slides 1, 3, 4, 5, 8, 9. Subject stays sharp, small print sits in the corners, the space beside a person shows what that person does.
