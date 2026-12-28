// Record a web page frame by frame (smooth at any speed): the page's clock only moves when we take a frame.
//   node record_page.mjs <url> <out.mp4> <css width> <css height> <seconds> [steps.json]
// steps.json: [{"at": seconds, "js": "code to run in the page"}]
import { spawn, spawnSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const [url, out, w, h, secs, stepsFile] = process.argv.slice(2), FPS = 30, PORT = 9300 + process.pid % 500;
const steps = stepsFile ? JSON.parse(fs.readFileSync(stepsFile)) : [], tmp = fs.mkdtempSync(path.join(os.tmpdir(), "rec-"));
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${tmp}/p`, "--no-first-run", "--hide-scrollbars", "--lang=zh-CN", "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms)); let t;
for (let i = 0; i < 60 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(x => x.type === "page"); } catch {} }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (wait.has(d.id)) { wait.get(d.id)(d); wait.delete(d.id); } };
const send = (method, params = {}) => new Promise(r => { wait.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const run = async js => { const r = await send("Runtime.evaluate", { expression: js, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) console.error("page error:", js.slice(0, 80), r.result.exceptionDetails.exception?.description); return r.result?.result?.value; };
await send("Page.enable"); await send("Emulation.setLocaleOverride", { locale: "zh-CN" });
await send("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: 2, mobile: +w < 700 });
await send("Page.addScriptToEvaluateOnNewDocument", { source: `(()=>{let now=0,q=[],n=0;performance.now=()=>now;const d0=Date.now();Date.now=()=>d0+now;window.requestAnimationFrame=f=>(q.push([++n,f]),n);window.cancelAnimationFrame=i=>{q=q.filter(x=>x[0]!==i)};let T=[],m=0;window.setTimeout=(f,d=0,...a)=>(T.push({i:++m,at:now+d,f,a}),m);window.setInterval=(f,d=0,...a)=>(T.push({i:++m,at:now+d,f,a,e:Math.max(d,1)}),m);window.clearTimeout=window.clearInterval=i=>{T=T.filter(x=>x.i!==i)};window.__tick=ms=>{now+=ms;for(const x of T.filter(x=>x.at<=now)){if(x.e)x.at+=x.e;else T=T.filter(y=>y!==x);x.f(...x.a)}for(const an of document.getAnimations()){if(an.__s===undefined){an.__s=now-ms;an.pause()}an.currentTime=now-an.__s}const a=q;q=[];for(const[,f]of a)f(now)}})()` });
await send("Page.navigate", { url }); await sleep(2500);

const N = Math.round(secs * FPS); let k = 0;
for (let i = 0; i < N; i++) {
  while (k < steps.length && steps[k].at <= i / FPS) await run(steps[k++].js);
  await run(`__tick(${1000 / FPS})`);
  const r = await send("Page.captureScreenshot", { format: "jpeg", quality: 94 });
  fs.writeFileSync(`${tmp}/${String(i).padStart(5, "0")}.jpg`, Buffer.from(r.result.data, "base64"));
}
ws.close(); chrome.kill();
const ff = spawnSync(process.env.FFMPEG || "ffmpeg", ["-y", "-loglevel", "error", "-framerate", FPS, "-i", `${tmp}/%05d.jpg`, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "15", "-an", out], { stdio: "inherit" });
await sleep(500); fs.rmSync(tmp, { recursive: true, force: true }); process.exit(ff.status);
