// Screenshot real public source pages for a news-brief video (style preset L): the article, the official blog,
// the court filing, the paper, the forum comment. Each shot is a tall PNG cropped from the spot you name, with the
// key sentence painted in yellow marker, sized so the text is big enough to read inside the video's window.
//
//   node shoot.mjs <video folder> [shot name ...]       -> <folder>/assets/shots/<name>.png
//
// <folder>/shots.json:
//   { "shots": {
//       "01-news":  { "url": "https://torrentfreak.com/...", "from": "h1", "highlight": ["will likely shut down"] },
//       "03-hn":    { "url": "https://news.ycombinator.com/item?id=...", "from": "text:boxcar children",
//                     "highlight": ["Anna's Archive was the only place"], "width": 560, "height": 900 } } }
// Fields: url (required) · from: a CSS selector, or "text:<words>" for the element holding those words; the crop
// starts 40 px above it (default: top of the page) · highlight: phrases to mark (exact text on the page, any case)
// · width: CSS px of the page (default 480, a phone layout: text comes out ~30 px tall in the video; use 560-760 for
// desktop-only sites) · height: CSS px to keep (default: down to 160 px under the lowest highlight, else 1100)
// · zoom: CSS zoom for small print (e.g. 1.3) · hide: selectors to remove (cookie bars, sign-up popups)
// · dark: prefers-color-scheme dark · wait: extra ms after load (default 800).
// Fixed and sticky bars are made static so they don't cover the crop.
// Public pages only, in a clean headless browser (no logins). Look at every PNG before using it.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const [folder, ...only] = process.argv.slice(2);
if (!folder) { console.error("usage: node shoot.mjs <video folder> [shot name ...]"); process.exit(1); }
const D = path.resolve(folder);
const plan = JSON.parse(fs.readFileSync(path.join(D, "shots.json"), "utf8"));
let mods = D;
while (!fs.existsSync(path.join(mods, "node_modules", "puppeteer-core"))) {
  const up = path.dirname(mods);
  if (up === mods) { console.error("no node_modules with puppeteer-core above " + D + ": run npm install in avatar-video/"); process.exit(1); }
  mods = up;
}
const req = createRequire(path.join(mods, "node_modules", "x.js"));
const puppeteer = (await import(req.resolve("puppeteer-core"))).default;
const CHROME = plan.chrome || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = path.join(D, "assets", "shots");
fs.mkdirSync(out, { recursive: true });

const browser = await puppeteer.launch({ executablePath: CHROME, headless: "new", args: ["--hide-scrollbars", "--lang=en-US,zh-CN"] });
for (const [name, s] of Object.entries(plan.shots)) {
  if (only.length && !only.includes(name)) continue;
  const page = await browser.newPage();
  const W = s.width || 480, H = s.height || 1100;
  await page.setViewport({ width: W, height: 900, deviceScaleFactor: 2, isMobile: W < 600, hasTouch: W < 600 });
  if (W < 600) await page.setUserAgent("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1");
  if (s.dark) await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "dark" }]);
  try {
    await page.goto(s.url, { waitUntil: "networkidle2", timeout: 45000 });
  } catch (e) { console.error(`${name}: ${e.message} (continuing with what loaded)`); }
  // lazy images: make them eager and scroll the page through once so they load before the shot
  await page.evaluate(async () => {
    document.querySelectorAll("img[loading=lazy]").forEach((i) => (i.loading = "eager"));
    for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); }
    window.scrollTo(0, 0);
  });
  await new Promise((r) => setTimeout(r, s.wait ?? 800));
  const top = await page.evaluate((s) => {
    for (const sel of s.hide || []) document.querySelectorAll(sel).forEach((e) => e.remove());
    for (const e of document.querySelectorAll("body *")) {
      const p = getComputedStyle(e).position;
      if (p === "fixed" || p === "sticky") e.style.position = "static";
    }
    if (s.zoom) document.body.style.zoom = s.zoom;
    // yellow marker on each phrase (first match), even when it runs across links or bold text
    const missed = [];
    for (const ph of s.highlight || []) {
      const nodes = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let node, full = "";
      while ((node = walker.nextNode())) { nodes.push([node, full.length]); full += node.data; }
      const norm = (t) => t.toLowerCase().replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"');
      const at = norm(full).indexOf(norm(ph));
      if (at < 0) { missed.push(ph); continue; }
      const end = at + ph.length;
      for (const [nd, off] of nodes) {
        const a = Math.max(at, off), b = Math.min(end, off + nd.data.length);
        if (a >= b) continue;
        const r = document.createRange();
        r.setStart(nd, a - off); r.setEnd(nd, b - off);
        const m = document.createElement("mark");
        m.style.cssText = "background:linear-gradient(180deg,transparent 8%,#ffe45c 8%,#ffe45c 92%,transparent 92%);color:inherit;padding:0 1px";
        r.surroundContents(m);
      }
    }
    let el = null;
    if (s.from && s.from.startsWith("text:")) {
      const want = s.from.slice(5).toLowerCase();
      const all = [...document.querySelectorAll("body *")].filter((e) => e.textContent.toLowerCase().includes(want));
      el = all[all.length - 1] || null;              // the deepest element holding the words
    } else if (s.from) el = document.querySelector(s.from);
    const y = el ? Math.max(0, el.getBoundingClientRect().top + window.scrollY - 40) : 0;
    // the lowest highlight, so the crop can end just under it (the scroll then stops on the marked line)
    const marks = [...document.querySelectorAll("mark")].map((m) => m.getBoundingClientRect().bottom + window.scrollY);
    const markEnd = marks.length ? Math.max(...marks) : null;
    return { y, found: !s.from || !!el, missed, h: document.documentElement.scrollHeight, markEnd };
  }, s);
  if (!top.found) console.error(`${name}: "from" ${s.from} not found, cropping from the top`);
  if (top.missed.length) console.error(`${name}: highlight not found: ${top.missed.join(" | ")} (copy the exact words from the page)`);
  // without an explicit height, a shot with a highlight ends 160 px under it (at most 1600 px)
  // (and at least 1.1 x the width, so it fills the window: a short crop starts higher up for context)
  let y0 = top.y, want = H;
  if (!s.height && top.markEnd && top.markEnd > top.y) {
    want = Math.min(1600, Math.max(W * 1.1, top.markEnd - top.y + 160));
    y0 = Math.max(0, Math.min(top.y, top.markEnd + 160 - want));
  }
  const keep = Math.min(want, Math.max(300, top.h - y0));
  const file = path.join(out, `${name}.png`);
  await page.screenshot({ path: file, clip: { x: 0, y: y0, width: W, height: keep }, captureBeyondViewport: true });
  console.log(`${name}: ${W}x${Math.round(keep)} css px from y=${Math.round(y0)} -> ${path.relative(process.cwd(), file)}`);
  await page.close();
}
await browser.close();
