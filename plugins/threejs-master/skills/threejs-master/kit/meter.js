// What a frame costs, in numbers: the time between frames, the time the card works, and what was drawn.
import * as THREE from 'three/webgpu';

export class Meter {
  constructor(renderer) {
    this.renderer = renderer;
    this.frames = []; this.gpu = []; this.cpu = [];
    this.timer = null; this.busy = false; this.on = false;
  }
  before() {
    this.t0 = performance.now();
    if (!this.on || this.busy) return;
    this.timer ??= new THREE.GPUTimer(this.renderer);
    this.busy = true; this.timing = true; this.timer.begin();
  }
  after() {
    this.cpu.push(performance.now() - this.t0); if (this.cpu.length > 240) this.cpu.shift();
    const i = this.renderer.info;
    this.drawn = { calls: i.render.drawCalls ?? i.render.calls, triangles: i.render.triangles };
    if (!this.timing) return;
    this.timing = false;
    this.timer.end().then((r) => { this.busy = false; if (r?.delta) { this.gpu.push(r.delta); if (this.gpu.length > 120) this.gpu.shift(); } }, () => { this.busy = false; });
  }
  push(ms) { this.frames.push(ms); if (this.frames.length > 600) this.frames.shift(); }
  report() {
    const q = (list, p) => { if (!list.length) return null; const s = list.slice().sort((a, b) => a - b); return +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(2); };
    const m = this.renderer.info.memory;
    return {
      frame: { median: q(this.frames, 0.5), worst5: q(this.frames, 0.95), n: this.frames.length },
      gpu: { median: q(this.gpu, 0.5), worst5: q(this.gpu, 0.95) }, // null: this browser gives no timestamps
      cpu: { median: q(this.cpu, 0.5), worst5: q(this.cpu, 0.95) },
      ...this.drawn,
      memory: { geometries: m.geometries, textures: m.textures, mb: m.total ? +(m.total / 1048576).toFixed(1) : null },
    };
  }
  show(host, extra) {
    this.on = true;
    const box = document.createElement('pre');
    box.style.cssText = 'position:absolute;left:8px;top:8px;margin:0;padding:6px 8px;background:#000a;color:#fff;font:11px/1.4 ui-monospace,monospace;pointer-events:none;z-index:9';
    host.append(box);
    setInterval(() => {
      const r = this.report();
      box.textContent = `${Object.values(extra?.() ?? {}).join('  ')}\nframe ${r.frame.median} / ${r.frame.worst5} ms   gpu ${r.gpu.median} ms   cpu ${r.cpu.median} ms\n${r.calls} calls   ${(r.triangles / 1e3).toFixed(0)}k triangles   ${r.memory.mb} MB`;
    }, 500);
  }
}
