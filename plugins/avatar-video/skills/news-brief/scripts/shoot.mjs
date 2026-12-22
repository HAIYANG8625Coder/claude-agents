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
// starts 40 px above it (default: the paragraph of the first highlight, else the top of the page) · highlight: phrases to mark (exact text on the page, any case)
// · width: CSS px of the page (default 480, a phone layout: text comes out ~30 px tall in the video; use 560-760 for
// desktop-only sites) · height: CSS px to keep (default: down to 160 px under the lowest highlight, else 1100)
// · zoom: bigger text for small print (e.g. 1.3; drawn as a narrower page at a higher pixel ratio) · hide: selectors to remove (cookie bars, sign-up popups)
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
  // zoom = a narrower page drawn at a higher pixel ratio (not CSS zoom, which skews every measured position):
  // the PNG is still (width x 2) px wide and the text comes out zoom x bigger
  const Z = s.zoom || 1, W0 = s.width || 480, W = Math.round(W0 / Z), H = (s.height || 1100) / Z;
  await page.setViewport({ width: W, height: 900, deviceScaleFactor: 2 * Z, isMobile: W0 < 600, hasTouch: W0 < 600 });
  if (W0 < 600) await page.setUserAgent("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1");
  if (s.dark) await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "dark" }]);
  try {
    await page.goto(s.url, { waitUntil: "networkidle2", timeout: 45000 });
  } catch (e) { console.error(`${name}: ${e.message} (continuing with what loaded)`); }
  // a bot check (Cloudflare "Just a moment", "Verify you are human", captcha) is not the page: never screenshot it
  const check = await page.evaluate(() => ({ t: document.title, b: (document.body?.innerText || "").slice(0, 3000) }));
  if (/^(just a moment|attention required|access denied|security check|访问验证|安全验证)/i.test(check.t.trim()) ||
      (check.b.length < 1500 && /verify you are human|checking your browser|enable javascript and cookies to continue|are you a robot/i.test(check.b))) {
    console.error(`${name}: BLOCKED ${new URL(s.url).hostname} shows a bot check to the screenshot browser: use another public page`);
    await page.close();
    continue;
  }
  // lazy images: make them eager and scroll the page through once so they load before the shot
  await page.evaluate(async () => {
    document.querySelectorAll("img[loading=lazy]").forEach((i) => (i.loading = "eager"));
    for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); }
    window.scrollTo(0, 0);
  });
  await new Promise((r) => setTimeout(r, s.wait ?? 800));
  const top = await page.evaluate((s) => {
    // ads and promo boxes never belong in a news shot (a trading ad got a video blocked on 2026-12-22); add more with "hide"
    const ads = 'iframe, ins, [class*="advert" i], [id*="advert" i], [class*="sponsor" i], [class*="promo" i], [data-ad], [aria-label*="advertis" i]';
    for (const sel of [ads, ...(s.hide || [])]) document.querySelectorAll(sel).forEach((e) => e.remove());
    for (const e of document.querySelectorAll("div,aside,section")) {
      if (/^\s*(did you know\?|advertisement|sponsored|广告)/i.test(e.innerText || "") && (e.innerText || "").length < 400) e.remove();
    }
    // empty boxes left behind by ad slots (no text, no picture) would show as white gaps
    for (const e of [...document.querySelectorAll("body div, body aside, body section")].reverse()) {
      if (!(e.innerText || "").trim() && !e.querySelector("img,picture,video,svg,canvas") && e.getBoundingClientRect().height > 40) e.remove();
    }
    for (const e of document.querySelectorAll("body *")) {
      const p = getComputedStyle(e).position;
      if (p === "fixed" || p === "sticky") e.style.position = "static";
    }
    // yellow marker on each phrase (first match), even when it runs across links or bold text
    const missed = [];
    for (const ph of s.highlight || []) {
      // only text a reader can see: never script/JSON data, styles or hidden elements (a Next.js page repeats the article in a <script>)
      const visible = { acceptNode: (t) => {
        const p = t.parentElement;
        if (!p || p.closest("script,style,noscript,template,head")) return NodeFilter.FILTER_REJECT;
        return p.getClientRects().length ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      } };
      const nodes = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, visible);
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
    else el = document.querySelector("mark")?.closest("p,li,blockquote,h1,h2,h3,figcaption,div") || null;   // default: the paragraph of the first highlight
    const y = el ? Math.max(0, el.getBoundingClientRect().top + window.scrollY - 40) : 0;
    // the lowest highlight, so the crop can end just under it (the scroll then stops on the marked line)
    const marks = [...document.querySelectorAll("mark")].map((m) => m.getBoundingClientRect().bottom + window.scrollY);
    const markEnd = marks.length ? Math.max(...marks) : null;
    const boxes = [...document.querySelectorAll("mark")].map((m) => { const r = m.getBoundingClientRect(); return [r.top + window.scrollY, r.bottom + window.scrollY]; });
    return { y, found: !s.from || !!el, missed, h: document.documentElement.scrollHeight, markEnd, boxes };
  }, s);
  if (!top.found) console.error(`${name}: "from" ${s.from} not found, cropping from the top`);
  if (top.missed.length) console.error(`${name}: highlight not found: ${top.missed.join(" | ")} (copy the exact words from the page)`);
  // without an explicit height, a shot with a highlight ends 160 px under it (at most 1600 px)
  // (and at least 1.1 x the width, so it fills the window: a short crop starts higher up for context)
  let y0 = top.y, want = H;
  if (!s.height && top.markEnd && top.markEnd > top.y) {
    want = Math.min(1600 / Z, Math.max(W * 1.1, top.markEnd - top.y + 160 / Z));
    y0 = s.from ? Math.max(0, Math.min(top.y, top.markEnd + 160 / Z - want)) : top.y;   // default crop: from the paragraph down
  }
  const keep = Math.min(want, Math.max(300, top.h - y0));
  const file = path.join(out, `${name}.png`);
  await page.screenshot({ path: file, clip: { x: 0, y: y0, width: W, height: keep }, captureBeyondViewport: true });
  // where the highlights sit in the PNG (pixels), so news_brief.py can stop the scroll on them
  const px = 2 * Z;
  const marksIn = top.boxes.filter(([t, b]) => b > y0 && t < y0 + keep).map(([t, b]) => [Math.round((t - y0) * px), Math.round((b - y0) * px)]);
  fs.writeFileSync(path.join(out, `${name}.json`), JSON.stringify({ width: Math.round(W * px), height: Math.round(keep * px), marks: marksIn }));
  if (s.highlight?.length && !marksIn.length) console.error(`${name}: highlight not found inside the crop`);
  console.log(`${name}: ${W}x${Math.round(keep)} css px from y=${Math.round(y0)} -> ${path.relative(process.cwd(), file)}`);
  await page.close();
}
await browser.close();
