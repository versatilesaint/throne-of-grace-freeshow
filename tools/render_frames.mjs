// Renders the 17 camera frames (Bold 3D and Flat) from the live broadcast studio's own overlay renderer, so the kit
// matches the control page exactly. Needs the studio running locally with dev sign-in:
//   (in tog-broadcast)  echo DEV_AUTH=local > .dev.vars && npm run build && npx wrangler dev --port 8787
//   (here)              node tools/render_frames.mjs http://127.0.0.1:8787
// Writes dist/frames/{bold,flat}/*.png and the animated Live Camera Border as transparent WebM.
// Window labels and panel text are hidden: in OBS / FreeShow they are separate, editable text.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const require = createRequire(execSync('npm root -g').toString().trim() + '/');
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const BASE = process.argv[2] || 'http://127.0.0.1:8787';
const FRAMES = JSON.parse(fs.readFileSync(path.join(ROOT, 'frames/frames.json'), 'utf8'));
export const fileBase = (f) => `TOG-Frame-${String(f.nums[0]).padStart(3, '0')}-${f.name.replace(/\(.*?\)/g, '').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '')}`;

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1600, height: 1000 } });
const K = (await (await ctx.request.get(BASE + '/api/admin/links')).json()).links;
const c = await ctx.newPage();
await c.goto(BASE + '/control');
await c.waitForSelector('.conn.online');
await c.click('button.dk.danger'); // clear every screen first
const o = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await o.goto(`${BASE}/o/obs?k=${K.obs}`);
await o.waitForTimeout(800);

const save = async () => {
  const sv = c.locator('.editor .actions button').filter({ hasText: /^Save/ });
  if (await sv.isEnabled()) await sv.click();
};
for (const f of FRAMES) {
  await c.fill('.search', f.name);
  await c.locator('button.tpl', { hasText: f.name }).first().click();
  await c.waitForTimeout(250);
  for (const style of ['bold', 'flat']) {
    await c.selectOption('#f-style', style);
    await save();
    await c.click('.editor button.btn.show');
    await o.waitForSelector(`.frame.fp-${f.preset}.${style}`, { timeout: 4000 });
    await o.waitForTimeout(1000); // entrance animation done
    // labels and text become OBS / FreeShow text; Multi-Camera ID keeps its labels (that is the frame)
    await o.addStyleTag({ content: `.fpanel>*{visibility:hidden!important}${f.preset === 'camLabels' ? '' : '.flabel{display:none!important}'}` });
    const dir = path.join(ROOT, 'dist/frames', style);
    fs.mkdirSync(dir, { recursive: true });
    if (f.preset === 'border') {
      // 6 s seamless loop: step the ring's rotation by hand, one frame at a time
      const tmp = path.join(ROOT, '.frames', 'border-' + style);
      fs.rmSync(tmp, { recursive: true, force: true });
      fs.mkdirSync(tmp, { recursive: true });
      for (let i = 0; i < 180; i++) {
        await o.evaluate((ms) => document.getAnimations().forEach((a) => { if (a.animationName === 'fring') { a.pause(); a.currentTime = ms; } }), (i / 30) * 1000);
        await o.screenshot({ path: path.join(tmp, `f${String(i).padStart(4, '0')}.png`), omitBackground: true });
      }
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', path.join(tmp, 'f%04d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p',
        '-b:v', '0', '-crf', '30', '-row-mt', '1', '-auto-alt-ref', '0', '-metadata:s:v:0', 'alpha_mode=1', path.join(dir, fileBase(f) + '.webm')]);
      fs.rmSync(tmp, { recursive: true, force: true });
      await o.evaluate(() => document.getAnimations().forEach((a) => a.play()));
    }
    await o.screenshot({ path: path.join(dir, fileBase(f) + '.png'), omitBackground: true });
    console.log(style, fileBase(f));
    await o.evaluate(() => document.querySelectorAll('style').forEach((s) => { if (s.textContent.includes('.fpanel>*')) s.remove(); }));
  }
  await c.click('.editor button.btn.hide');
  await c.locator('.editor .actions button').first().waitFor();
}
// leave the local room tidy
for (;;) {
  const del = c.locator('.items button[aria-label^="Delete"]');
  if (!(await del.count())) break;
  c.once('dialog', (d) => d.accept());
  await del.first().click();
  await c.waitForTimeout(120);
}
await b.close();
