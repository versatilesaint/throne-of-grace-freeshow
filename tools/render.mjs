// Renders a scene (src/scenes/<name>.html) frame-by-frame with headless Chromium,
// then encodes with ffmpeg.
//
//   node tools/render.mjs <scene> [--fps 30] [--alpha] [--out dist/overlays/x.webm]
//                                 [--frames 0,1.5,3] (preview stills only) [--scale 1]
//                                 [--query "v=lyrics"] [--still out.png] [--jpg]
import { createRequire } from "node:module";
import { execSync } from "node:child_process";
const { chromium } = createRequire(execSync("npm root -g").toString().trim() + "/")("playwright");
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const args = process.argv.slice(2);
const scene = args[0];
const opt = (k, d) => { const i = args.indexOf("--" + k); return i < 0 ? d : args[i + 1]; };
const flag = (k) => args.includes("--" + k);
const fps = +opt("fps", 30);
const scale = +opt("scale", 1);
const alpha = flag("alpha");
const query = opt("query", "");

const types = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml" };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, "src", decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(path.join(ROOT, "src")) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const port = server.address().port;

const browsers = [];
async function openPage() {
  const browser = await chromium.launch({ args: ["--disable-gpu-vsync", "--force-color-profile=srgb"] });
  browsers.push(browser);
  const page = await browser.newPage({ deviceScaleFactor: scale });
  page.on("pageerror", (e) => console.error("PAGE ERROR:", e.message));
  page.on("console", (m) => { if (m.type() === "error") console.error("console:", m.text()); });
  await page.goto(`http://127.0.0.1:${port}/scenes/${scene}.html${query ? "?" + query : ""}`);
  await page.waitForFunction(() => window.sceneReady === true, null, { timeout: 30000 });
  const size = await page.evaluate(() => ({ w: document.body.offsetWidth, h: document.body.offsetHeight }));
  await page.setViewportSize({ width: size.w, height: size.h });
  return page;
}
const page = await openPage();

const shotOn = async (pg, file, t, jpg = false) => {
  await pg.evaluate((tt) => window.renderAt(tt), t);
  await pg.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await pg.screenshot({ path: file, omitBackground: !jpg, type: jpg ? "jpeg" : "png", quality: jpg ? 92 : undefined });
};
const shot = (file, t, jpg) => shotOn(page, file, t, jpg);

const still = opt("still", null);
const framesArg = opt("frames", null);
if (still) {
  fs.mkdirSync(path.dirname(still), { recursive: true });
  await shot(still, +opt("t", 0), flag("jpg"));
  console.log("wrote", still);
} else if (framesArg) {
  const dir = path.join(ROOT, ".preview");
  fs.mkdirSync(dir, { recursive: true });
  for (const t of framesArg.split(",").map(Number)) {
    const f = path.join(dir, `${scene}${query ? "-" + query.replace(/\W/g, "") : ""}-${t.toFixed(2)}.png`);
    await shot(f, t);
    console.log("preview", f);
  }
} else {
  const dur = await page.evaluate(() => window.DURATION);
  const n = Math.round(dur * fps);
  const tmp = path.join(ROOT, ".frames", scene);
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.mkdirSync(tmp, { recursive: true });
  const t0 = Date.now();
  const W = +opt("workers", 4);
  const pages = [page, ...(await Promise.all(Array.from({ length: W - 1 }, openPage)))];
  let next = 0, done = 0;
  await Promise.all(pages.map(async (pg) => {
    while (next < n) {
      const i = next++;
      await shotOn(pg, path.join(tmp, `f${String(i).padStart(5, "0")}.png`), i / fps);
      if (++done % 30 === 0) process.stdout.write(`\r${scene}: frame ${done}/${n}`);
    }
  }));
  console.log(`\r${scene}: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  const out = path.resolve(ROOT, opt("out", `dist/${scene}.webm`));
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const input = ["-y", "-loglevel", "error", "-framerate", String(fps), "-i", path.join(tmp, "f%05d.png")];
  if (out.endsWith(".webm")) {
    execFileSync("ffmpeg", [...input, "-c:v", "libvpx-vp9", "-pix_fmt", alpha ? "yuva420p" : "yuv420p",
      "-b:v", "0", "-crf", opt("crf", "28"), "-row-mt", "1", "-deadline", "good", "-cpu-used", "2",
      ...(alpha ? ["-auto-alt-ref", "0", "-metadata:s:v:0", "alpha_mode=1"] : []), out], { stdio: "inherit" });
  } else {
    execFileSync("ffmpeg", [...input, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", out], { stdio: "inherit" });
  }
  console.log("wrote", out, (fs.statSync(out).size / 1e6).toFixed(1) + "MB");
  fs.rmSync(tmp, { recursive: true, force: true });
}
await Promise.all(browsers.map((b) => b.close()));
server.close();
