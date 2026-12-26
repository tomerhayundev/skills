import { defineConfig } from 'vite';
import { resolve } from 'node:path';
const here = import.meta.dirname, scenes = ['town', 'fighter', 'grinder', 'bottle', 'tea'];
export default defineConfig({
  root: here, base: './',
  resolve: { alias: { '@kit': resolve(here, '../kit'), '@tests': resolve(here, '../tests') }, dedupe: ['three', '@dimforge/rapier3d-compat'] },
  server: { port: 5199, strictPort: true, fs: { allow: [resolve(here, '..')] } }, preview: { port: 5198, strictPort: true },
  build: { target: 'esnext', outDir: 'dist', chunkSizeWarningLimit: 2000, rollupOptions: { input: Object.fromEntries(scenes.map((s) => [s, resolve(here, s, 'index.html')])) } },
});
