---
name: endfield-design
description: Build PowerPoint decks, mobile web pages or app screens in the Arknights Endfield livestream and game UI graphic style. Use when the user asks for 엔드필드 디자인, 엔드필드 스타일, or names this design system.
---

# Endfield design system

Work in `endfield-design-system/`. Read `endfield-design-spec.md` first: section 0 is the order of work and the list of past complaints with the rule that prevents each. `endfield-anatomy.md` holds the evidence.

## Order of work
1. Collect the subject's real screens, official art and numbers into `local/shots/<deck>/` (gitignored). Look at each at full size. Unknown facts are written as unknown.
2. One sentence per slide or screen.
3. Derive the shape from the sentence (seven shots = seven points, loss = shrinking dial, three into one = converging lines). Only then pick a screen type from spec section 7, or write a new one.
4. Pick one look and keep it: table "컨셉 6종" in the spec. Main hue comes from the subject's own art.
5. Build in five depths: far, print, subject, glass, near.
6. Crop the original and your slide at 1:1, side by side, body slides included. Fix what looks empty. Repeat without asking the user.
7. Lay all slides on one sheet. Rebuild the two weakest and any pair that shares a composition.
8. `src/ship.sh deck.js name` builds, renders, audits and makes the sheet. Fix every `CHECK`. Open every rendered slide.
9. Report what was checked and what was not (real PowerPoint is not available here).

When the user names examples ("gradient, blur"), treat them as a direction, not the full list. Do not stop to collect feedback piece by piece.

## Where things are
| Need | File |
|---|---|
| Finished looks to copy the method from | `examples/version-{character,game-ui,live,myth,blueprint,trailer}.js`, slides in `examples/concepts.js` |
| Talk screens, working screens | `kit/broadcast.js`, `kit/gameui.js` |
| Type sizes, palettes (automatic) | `kit/law.js` |
| Title unit, glass, ground (automatic) | `kit/craft.js` |
| Plate and picture finish per look (automatic) | `kit/detail.js` |
| Look-specific material | `kit/hero.js` people and covers, `kit/dress.js` ui/myth/blueprint, `kit/monolith.js` trailer |
| Plate surfaces, colour partners, photo grading | `kit/surface.js`, `kit/harmony.js`, `kit/finish.js` |

Call `g.tx`, `g.rect(..., {n:'KEY'})`, `g.im` and a full `GROUND` rect so the automatic layers apply. `bare:1` on `tx` skips the title unit: use it for big numbers and when the slide draws its own title setting.

## Rules
- A picture must prove the sentence beside it, with a source line. No stock filler, no presenters' faces, no drawn or modelled people and objects. `examples/photos` only tests parts.
- At most three vivid hues per slide, about 3 to 1 in area. Yellow or the signal colour marks one thing. Light on dark plates is amber, never yellow.
- Body slides are bright unless the look or the content is a night scene.
- One composition once per deck; three equal cards at most once.
- Each look uses only its own ornament. Ornament stays at the edges, never under copy.
- Titles carry two weights with `*stars*`. Never put copy on hatching without a plate.
- Buttons only when the slide shows a real screen. Invented numbers are marked as examples.
- `k.bars` charts draw their own labels in PowerPoint. Korean unit words go in `k.head`, not `k.num`. Write `/>` with a space before it after an unquoted SVG attribute.

## Mobile web
Spec section 10. Model: `examples/site/shu-3d/` (three.js, built with its `build.sh`). 3D means the official art pushed out by a depth map (Depth Anything V2 through onnxruntime, foreground removed and filled for the back layer) plus simple ground, water, blocks and light. Every screen gets its own composition. The thing the reader touches is the explanation. Test at 320 and 390 px wide with Playwright touch, reduced motion on, and no WebGL.

## Setup
Node with Playwright and Chromium; Python with python-pptx, Pillow, lxml, fonttools, brotli; LibreOffice and Poppler. Static Noto Sans KR and Outfit go in `~/.fonts` as `NotoSansKR_700Bold.ttf`, `Outfit_900Black.ttf` and so on.
