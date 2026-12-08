// Record a real product page full screen as a 1080x1920 clip (real screen frames, not a mock-up), for an
// intro.json scene's "clip" (product intro, preset J). The page is shown at phone size: 390 x 693 CSS px
// (9:16) at 2.77x, so it fills the video frame and stays readable.
//
//   node record_page.mjs <video folder> <clip name>        -> <folder>/assets/<clip name>.mp4
//
// <folder>/record.json says what to show:
//   { "url": "https://example.github.io/",
//     "dark": true,                          (optional: prefers-color-scheme dark)
//     "localStorage": { "lang": "zh" },      (optional: set before the page loads)
//     "clips": {
//       "hook": [ ["wait", 3300], ["scroll", "#series", 1900, -40], ["wait", 300], ["scroll", "#projects", 1200, -40], ["wait", 3000] ],
//       "tour": [ ["wait", 2100], ["lift", "#term", 230, 1200], ["click", "#lang-en"], ["wait", 1600] ] } }
// Steps:  ["wait", ms]
//         ["scroll", selector | "top", ms, offsetPx]   one eased scroll so the element's top lands at the screen top
//         ["lift", selector, px, ms]                   scroll so the element's top sits px below the screen top
//         ["click", selector]
// Time the steps to the spoken words: after the real take, read each phrase's time from the AT table in
// index.html, subtract the scene start, and set the waits so each part of the page is on screen as it is named.
// The clip's last frame is held 4 s, so a scene that runs longer than the steps never shows a blank frame.
// Needs avatar-video/node_modules (puppeteer-core, @ffmpeg-installer) and Google Chrome.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";

const [folder, name] = process.argv.slice(2);
if (!folder || !name) { console.error("usage: node record_page.mjs <video folder> <clip name>"); process.exit(1); }
const D = path.resolve(folder);
const plan = JSON.parse(fs.readFileSync(path.join(D, "record.json"), "utf8"));
const steps = plan.clips?.[name];
if (!steps) { console.error(`record.json has no clip "${name}"`); process.exit(1); }

// find avatar-video/node_modules by walking up from the video folder
let mods = D;
while (!fs.existsSync(path.join(mods, "node_modules", "puppeteer-core"))) {
  const up = path.dirname(mods);
  if (up === mods) { console.error("no node_modules with puppeteer-core above " + D + ": run npm install in avatar-video/"); process.exit(1); }
  mods = up;
}
const req = createRequire(path.join(mods, "node_modules", "x.js"));
const puppeteer = (await import(req.resolve("puppeteer-core"))).default;
const FFMPEG = req("@ffmpeg-installer/ffmpeg").path;
const CHROME = plan.chrome || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

const dir = path.join(D, `.${name}-frames`);
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(dir);
const browser = await puppeteer.launch({ executablePath: CHROME, headless: "new", args: ["--hide-scrollbars"] });
const page = await browser.newPage();
await page.setViewport({ width: 390, height: 693, deviceScaleFactor: 1080 / 390, isMobile: true, hasTouch: true });
if (plan.localStorage) await page.evaluateOnNewDocument((kv) => { try { for (const k in kv) localStorage.setItem(k, kv[k]); } catch (e) {} }, plan.localStorage);
if (plan.dark) await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "dark" }]);

const cdp = await page.createCDPSession();
const frames = [];
cdp.on("Page.screencastFrame", async (f) => {
  fs.writeFileSync(path.join(dir, `${String(frames.length).padStart(5, "0")}.jpg`), Buffer.from(f.data, "base64"));
  frames.push(f.metadata.timestamp);
  await cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }).catch(() => {});
});

// eased scroll from the current position to y(target), over ms
const glide = (sel, ms, extra, lift) => page.evaluate((sel, T, extra, lift) => new Promise((done) => {
  const y0 = window.scrollY;
  const y1 = sel === "top" ? 0 : lift != null
    ? document.querySelector(sel).getBoundingClientRect().top + y0 - lift
    : document.querySelector(sel).getBoundingClientRect().top + y0 + extra;
  const t0 = performance.now();
  document.documentElement.style.scrollBehavior = "auto";
  (function step(t) {
    const k = Math.min((t - t0) / T, 1), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    window.scrollTo(0, y0 + (y1 - y0) * e);
    k < 1 ? requestAnimationFrame(step) : done();
  })(t0);
}), sel, ms, extra, lift);

await page.goto(plan.url, { waitUntil: "networkidle0" });
await cdp.send("Page.startScreencast", { format: "jpeg", quality: 88, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
for (const [op, a, b, c] of steps) {
  if (op === "wait") await new Promise((r) => setTimeout(r, a));
  else if (op === "scroll") await glide(a, b ?? 1500, c ?? 0, null);
  else if (op === "lift") await glide(a, c ?? 1200, 0, b ?? 200);
  else if (op === "click") await page.click(a);
  else throw new Error("unknown step " + op);
}
await cdp.send("Page.stopScreencast");
await browser.close();

// frames arrive only when the screen changes: hold each one until the next, then hold the last one 4 s
const list = frames.map((ts, i) => {
  const d = i + 1 < frames.length ? frames[i + 1] - ts : 0.5;
  return `file '${String(i).padStart(5, "0")}.jpg'\nduration ${Math.max(d, 0.001).toFixed(4)}`;
}).join("\n") + `\nfile '${String(frames.length - 1).padStart(5, "0")}.jpg'\n`;
fs.writeFileSync(path.join(dir, "list.txt"), list);
fs.mkdirSync(path.join(D, "assets"), { recursive: true });
const out = path.join(D, "assets", `${name}.mp4`);
execFileSync(FFMPEG, ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", path.join(dir, "list.txt"),
  "-vf", "fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=4,format=yuv420p",
  "-c:v", "libx264", "-crf", "19", "-an", out], { stdio: "inherit" });
fs.rmSync(dir, { recursive: true, force: true });
console.log(`${frames.length} frames, ${(frames.at(-1) - frames[0]).toFixed(1)} s (+4 s hold) -> ${path.relative(process.cwd(), out)}`);
