// One set of wishes from keys, mouse, fingers and game pads. The scene reads x, y, act; it never asks which device it was.
export class Input {
  constructor(stage, { keys = {}, look = 1, stick = true, target = stage.canvas } = {}) {
    this.down = new Set(); this.x = 0; this.y = 0; this.dx = 0; this.dy = 0; this.dragging = false; this.pinch = 0; this.taps = [];
    this.map = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'act', ShiftLeft: 'fast', ...keys };
    this.held = {}; this.on = {}; this.fingers = new Map(); this.push = { x: 0, y: 0 }; this.stick = stick;
    const typing = (e) => e.target.closest?.('input,textarea,select,[contenteditable]') || ((e.code === 'Space' || e.code === 'Enter') && e.target.closest?.('button,a'));
    stage.listen(window, 'keydown', (e) => { const n = this.map[e.code]; if (!n || typing(e) || e.metaKey || e.ctrlKey) return; if (!e.repeat) this.on[n]?.(); this.held[n] = 1; e.preventDefault(); });
    stage.listen(window, 'keyup', (e) => { const n = this.map[e.code]; if (n) this.held[n] = 0; });
    stage.listen(window, 'blur', () => { this.held = {}; }); // a key let go in another window never reports back
    stage.listen(target, 'pointerdown', (e) => { target.setPointerCapture(e.pointerId); this.fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), touch: e.pointerType === 'touch' }); this.dragging = true; });
    stage.listen(target, 'pointermove', (e) => {
      const f = this.fingers.get(e.pointerId); this.pointer = { x: (e.offsetX / stage.size.width) * 2 - 1, y: 1 - (e.offsetY / stage.size.height) * 2 }; if (!f) return;
      if (this.fingers.size === 2) { const [a, b] = [...this.fingers.values()], before = Math.hypot(a.x - b.x, a.y - b.y); f.x = e.clientX; f.y = e.clientY; this.pinch += Math.hypot(a.x - b.x, a.y - b.y) - before; return; }
      if (!(f.touch && this.stick)) { this.dx += (e.clientX - f.x) * look; this.dy += (e.clientY - f.y) * look; } // one finger does one thing: where it steers, it does not also turn the head
      f.x = e.clientX; f.y = e.clientY;
      if (f.touch && this.stick) { this.push.x = Math.max(-1, Math.min(1, (f.x - f.x0) / 70)); this.push.y = Math.max(-1, Math.min(1, (f.y0 - f.y) / 90)); }
    });
    const up = (e) => { const f = this.fingers.get(e.pointerId); if (!f) return; this.fingers.delete(e.pointerId); this.dragging = this.fingers.size > 0; this.push.x = this.push.y = 0;
      if (performance.now() - f.t < 350 && Math.hypot(f.x - f.x0, f.y - f.y0) < 12) { const p = { x: (e.offsetX / stage.size.width) * 2 - 1, y: 1 - (e.offsetY / stage.size.height) * 2 }; this.on.tap?.(p); } };
    stage.listen(target, 'pointerup', up); stage.listen(target, 'pointercancel', up);
    stage.listen(target, 'wheel', (e) => { this.pinch -= e.deltaY * 0.4; }, { passive: true });
  }
  // call once a frame; drag and pinch are handed out once
  read() {
    const h = this.held, pad = navigator.getGamepads?.()[0], dead = (n) => (Math.abs(n ?? 0) > 0.14 ? n : 0);
    const out = { x: (h.right ? 1 : 0) - (h.left ? 1 : 0) + this.push.x + dead(pad?.axes[0]), y: (h.up ? 1 : 0) - (h.down ? 1 : 0) + this.push.y - dead(pad?.axes[1]), fast: !!h.fast, act: !!h.act || !!pad?.buttons[0]?.pressed, dx: this.dx, dy: this.dy, pinch: this.pinch };
    out.x = Math.max(-1, Math.min(1, out.x)); out.y = Math.max(-1, Math.min(1, out.y));
    this.dx = this.dy = this.pinch = 0; return out;
  }
}
