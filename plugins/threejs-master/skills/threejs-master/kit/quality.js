// Which tier a device starts on, and a governor that keeps the frame rate by giving up the right things in the right order.

export const TIERS = {
  // pixelRatio: ceiling. floor: the governor may go down to it. samples: MSAA of the scene pass.
  low: { name: 'low', pixelRatio: 1.25, floor: 0.7, shadow: 1024, ao: false, traa: false, bloom: false, post: false, samples: 4, density: 0.35, far: 0.6 },
  mid: { name: 'mid', pixelRatio: 1.5, floor: 0.75, shadow: 1536, ao: false, traa: false, bloom: true, post: true, samples: 4, density: 0.65, far: 0.8 },
  high: { name: 'high', pixelRatio: 1.75, floor: 0.8, shadow: 2048, ao: true, traa: true, bloom: true, post: true, samples: 0, density: 1, far: 1 },
};

// A guess before the first frame, from what the browser is willing to tell. The governor corrects it.
export function guessTier({ webgpu, touch, memory = 8, cores = 8, pixels = 2e6, software = false }) {
  if (software) return 'low';
  if (touch) return webgpu && memory >= 6 && cores >= 8 ? 'mid' : 'low';
  if (!webgpu || memory < 8 || cores < 6) return 'mid';
  return pixels > 5.5e6 ? 'mid' : 'high';
}

// Pure logic, so it can be tested without a browser: feed it frame times, it answers with a pixel ratio.
export class Governor {
  constructor({ ceiling, floor, target = 1000 / 60, window = 45 }) {
    Object.assign(this, { ceiling, floor, target, window });
    this.ratio = ceiling;
    this.times = [];
    this.settling = true;   // the first window is the page finding its feet; it proves nothing
    this.calm = 0;          // windows in a row that were fine
    this.failedAt = Infinity; // a ratio that was already too much is not tried again
    this.starved = 0;       // windows in a row that are bad although we stand on the floor
  }
  // returns null, or { ratio } when it should change, or { starved: true } when pixels are no longer the answer
  push(ms) {
    if (ms > 250) return null; // a tab switch or a load, not a slow frame
    this.times.push(ms);
    if (this.times.length < this.window) return null;
    const sorted = this.times.slice().sort((a, b) => a - b);
    this.times.length = 0;
    if (this.settling) { this.settling = false; return null; }
    const mid = sorted[sorted.length >> 1];
    if (mid > this.target * 1.22) {
      this.calm = 0;
      if (this.ratio <= this.floor + 1e-3) { this.starved++; return this.starved === 3 ? { starved: true } : null; }
      this.failedAt = Math.min(this.failedAt, this.ratio);
      // time follows the number of pixels, so the step follows the square root
      const step = Math.min(0.9, Math.max(0.7, Math.sqrt((this.target * 1.05) / mid)));
      this.ratio = Math.max(this.floor, this.ratio * step);
      return { ratio: this.ratio };
    }
    this.starved = 0;
    if (mid < this.target * 1.08 && this.ratio < this.ceiling) {
      const next = Math.min(this.ceiling, this.ratio * 1.12);
      if (++this.calm >= 8 && next < this.failedAt * 0.97) { this.calm = 0; this.ratio = next; return { ratio: next }; }
    }
    return null;
  }
}
