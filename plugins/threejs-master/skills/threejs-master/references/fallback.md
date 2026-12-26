# For everyone: no 3D, less motion, no sight, no mouse

## The poster
```html
<div id="view"><img src="poster.webp" alt="" width="1600" height="900" fetchpriority="high"></div>
```
```css
#view { position: relative; } #view > img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
#view[data-stage="failed"] canvas, #view[data-stage="lost"] canvas { display: none; }
```
`createStage` puts the canvas over the picture and fades it in when it is truly ready; `data-stage` becomes `on`, `failed` or `lost`. If the renderer cannot start, it throws and the poster stays: catch the error, the page must go on. `node scripts/poster.mjs <address> <folder>` makes it from the scene's own first frame, once wide and once tall; put both in a `<picture>` (`media="(max-aspect-ratio: 9/10)"` for the tall one).

A scene in a box inside a page: give the poster the shape of the box (`--sizes 1600x1000,800x1000`), or the subject jumps when the scene takes over. If the box does not follow the window's shape, choose the picture with a container query instead of `media`.

## Calm
`prefers-reduced-motion` is not "off". The scene is there, still, and answers what the person does: scroll jumps to the nearest stop, a drag still turns the thing. No shake, no flash, no smear, no drifting camera, no idle life. `stage.calm` tells you, `?calm` tests it. A scene that is played (a game) sets `interactive: true`. The kit then keeps running every frame, so the scene has to calm itself: idle sway, bubbles, drifting camera and shake stop when `stage.calm`; what the person started still happens.

## Words and names
- All words that matter are HTML, never pictures in the scene.
- The canvas has `role="img"` and a sentence that says what is seen, or `aria-hidden` if the text beside it already says it.
- What can be clicked in the scene also exists as buttons or a list. Focus is visible.
- Everything works with a keyboard. Escape leaves a scene that takes the mouse.
- Text over a moving picture needs a calm ground behind it: 4.5 to 1 at its worst moment, not at its best.

## Page manners
The page scrolls over the scene. No sound by itself. Nothing steals the wheel. Data saving (`navigator.connection?.saveData`) means the poster with a button. Batteries: stop when nobody looks.

## Test all of it
`?webgl`, `?calm`, `?tier=low`, WebGL switched off in the browser, the narrowest phone, a phone on its side, keyboard only, and the way back: leave the page and return.
