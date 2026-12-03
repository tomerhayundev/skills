# Responsive

| Rule | Check |
| --- | --- |
| The meter tests 320, 375, 768, 1024 and 1440; look at 1920 too. | meter widths in `assets/rules.json` |
| No horizontal scroll at any width; nothing wider than its container. | meter rule H_OVERFLOW |
| The phone is a second composition, not a squeezed desktop: re-think the order (the primary action and proof come early), the crop of each picture and the line breaks of the headline. | the critic on the 375 screenshots |
| **One direction per section on a phone.** At 375 a section stacks down the page, or it is one sideways row of a set (dishes, products, rooms) built with the kit's `.rail`: the next item's edge shows, items snap, nothing moves by itself, it is a labelled focusable region, and from 768 it becomes a grid. Text cards never sit two or three across on a phone, and a desktop grid is never squeezed into small tiles; photo-only grids may sit two across. | the critic on the 375 pages |
| **Phone type does not shrink to fit.** A phone screen holds fewer things at the same size, never the same things smaller: pick what this screen is for and move the rest down or to its own page. | the critic's `phone-compare.png` (our first phone screen beside real sites' at the same scale) |
| Full-height sections use `min-height: 100svh` (or `dvh`), never `100vh`. | |
| Display type is fluid with `clamp()`; headings balance (`text-wrap: balance`), body text uses `pretty`. | the site kit's base.css |
| Tables become scrolling regions or cards on a phone. Images use `max-inline-size: 100%`, `srcset` and `sizes`; art-directed phone crops use `<picture>`. | |
| Controls are at least 44px tall on touch widths; never under 24px anywhere. | meter rules TARGET_TOUCH and TARGET_SIZE |
| Input changes come from `pointer` and `hover` media queries, never from width; nothing works by hover alone. | |
| Inputs use at least 16px text so phones do not zoom; zoom is never disabled. | the site kit's base.css |
| Safe areas: `env(safe-area-inset-*)` on anything fixed to an edge. | |
| Focus order matches the visual order after a layout reorders on a phone. | keyboard walk at 375 |

Breakpoints (mobile first, `min-width`): 480, 768, 1024, 1280, 1536. Prefer fluid values over extra
breakpoints; a component that lives at several widths uses container queries.
