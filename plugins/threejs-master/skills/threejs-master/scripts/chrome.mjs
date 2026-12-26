// A small driver for the Chrome that is already installed (DevTools protocol, no packages). Used by look.mjs and the tests.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const PLACES = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
];
export const SIZES = {
  desktop: { width: 1440, height: 810, dpr: 1 },
  wide: { width: 1920, height: 1080, dpr: 1 },
  phone: { width: 390, height: 844, dpr: 2, mobile: true },
  landscape: { width: 844, height: 390, dpr: 2, mobile: true },
  tablet: { width: 820, height: 1180, dpr: 1.5, mobile: true },
};
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function open({ flags = [] } = {}) {
  const exe = PLACES.find((p) => p && existsSync(p));
  if (!exe) throw new Error('No Chrome found. Set CHROME_PATH.');
  const dir = mkdtempSync(join(tmpdir(), 'look-'));
  const proc = spawn(exe, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check', '--enable-unsafe-webgpu', '--enable-features=WebGPU',
    '--ignore-gpu-blocklist', '--window-size=1440,900', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', ...flags, 'about:blank'], { stdio: 'ignore' });
  let port;
  for (let i = 0; i < 100 && !port; i++) { await sleep(100); try { port = readFileSync(join(dir, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch { /* not up yet */ } }
  if (!port) { proc.kill(); throw new Error('Chrome did not start'); }

  const page = async (size = 'desktop', { calm = false, slow = 0 } = {}) => {
    const s = typeof size === 'string' ? SIZES[size] : size;
    const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
    const ws = new WebSocket(t.webSocketDebuggerUrl);
    await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
    let id = 0; const wait = new Map(); const log = []; let bytes = 0, broken = 0; const files = new Map();
    ws.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (m.id) { const w = wait.get(m.id); wait.delete(m.id); if (m.error) w.no(new Error(m.error.message)); else w.ok(m.result); return; }
      if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) log.push(`${m.params.type}: ${m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 600)}`);
      if (m.method === 'Runtime.exceptionThrown') broken ||= Date.now(), log.push(`exception: ${(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).slice(0, 900)}`);
      if (m.method === 'Network.responseReceived') { files.set(m.params.requestId, m.params.response.url); if (m.params.response.status >= 400 && !m.params.response.url.endsWith('favicon.ico')) { log.push(`error: ${m.params.response.status} for ${m.params.response.url}`); if (['Script', 'Document'].includes(m.params.type)) broken ||= Date.now(); } }
      if (m.method === 'Network.loadingFinished') bytes += m.params.encodedDataLength;
    };
    const send = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, { ok, no }); ws.send(JSON.stringify({ id, method, params })); });
    await Promise.all(['Page', 'Runtime', 'Network'].map((d) => send(`${d}.enable`)));
    await send('Emulation.setDeviceMetricsOverride', { width: s.width, height: s.height, deviceScaleFactor: s.dpr, mobile: !!s.mobile });
    if (s.mobile) await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
    if (calm) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
    if (slow) await send('Emulation.setCPUThrottlingRate', { rate: slow });
    const p = {
      send, log, size: s, get bytes() { return bytes; }, files,
      async run(expression) {
        const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
        if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
        return r.result.value;
      },
      async go(url, { until = "document.querySelector('[data-stage]')", timeout = 60000 } = {}) {
        const t0 = Date.now(); broken = 0;
        await send('Page.navigate', { url });
        while (Date.now() - t0 < timeout) { await sleep(120); if (broken && Date.now() - broken > 6000) break; // a page or script that is missing or throws never gets ready: say so soon. A missing picture is only written down
          if (await p.run(`!!(${until})`).catch(() => false)) return Date.now() - t0; }
        throw new Error(`Not ready after ${Date.now() - t0} ms${broken ? ', given up early because of the error below' : ''}. Waited for: ${until}. Console:\n${log.join('\n') || '(nothing)'}`);
      },
      async shot(part) { // part: [x0, y0, x1, y1] as shares of the window, drawn three times as large
        const s = part && await p.run('[innerWidth, innerHeight, scrollX, scrollY]'), clip = part && { x: part[0] * s[0] + s[2], y: part[1] * s[1] + s[3], width: (part[2] - part[0]) * s[0], height: (part[3] - part[1]) * s[1], scale: 3 };
        return Buffer.from((await send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip } : {}) })).data, 'base64');
      },
      async key(code, ms = 80) {
        const key = code.startsWith('Key') ? code.slice(3).toLowerCase() : code === 'Space' ? ' ' : code;
        const vk = code.startsWith('Key') ? code.charCodeAt(3) : { ArrowUp: 38, ArrowDown: 40, ArrowLeft: 37, ArrowRight: 39, Space: 32, ShiftLeft: 16, Enter: 13, Escape: 27, Tab: 9 }[code] ?? 0;
        await send('Input.dispatchKeyEvent', { type: 'keyDown', code, key, windowsVirtualKeyCode: vk }); await sleep(ms);
        await send('Input.dispatchKeyEvent', { type: 'keyUp', code, key, windowsVirtualKeyCode: vk });
      },
      // x, y as shares of the page, so one script works on every size
      async tap(x, y) { return p.drag([[x, y], [x, y]], 60); },
      async drag(points, ms = 400) {
        const at = ([x, y]) => ({ x: Math.round(x * s.width), y: Math.round(y * s.height) });
        const steps = []; const n = Math.max(2, Math.round(ms / 24));
        for (let i = 0; i <= n; i++) { const f = (i / n) * (points.length - 1), k = Math.min(points.length - 2, Math.floor(f)), a = points[k], b = points[k + 1]; steps.push([a[0] + (b[0] - a[0]) * (f - k), a[1] + (b[1] - a[1]) * (f - k)]); }
        if (s.mobile) {
          await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(steps[0])] });
          for (const q of steps) { await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [at(q)] }); await sleep(16); }
          await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
        } else {
          await send('Input.dispatchMouseEvent', { type: 'mousePressed', button: 'left', clickCount: 1, ...at(steps[0]) });
          for (const q of steps) { await send('Input.dispatchMouseEvent', { type: 'mouseMoved', button: 'left', buttons: 1, ...at(q) }); await sleep(16); }
          await send('Input.dispatchMouseEvent', { type: 'mouseReleased', button: 'left', clickCount: 1, ...at(steps.at(-1)) });
        }
      },
      async close() { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`).catch(() => {}); },
    };
    return p;
  };
  return { page, async close() { proc.kill(); await sleep(400); try { rmSync(dir, { recursive: true, force: true }); } catch { /* Windows lets go of it later */ } } };
}
