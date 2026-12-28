// node shot.mjs <html> <out.png> [js to run first] : phone-size full-page picture
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const [f, out, js] = process.argv.slice(2), P = 9800 + process.pid % 150, tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sh-")), sl = ms => new Promise(r => setTimeout(r, ms));
const c = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", `--remote-debugging-port=${P}`, `--user-data-dir=${tmp}`, "--no-first-run", "--hide-scrollbars", "--lang=zh-CN", "about:blank"], { stdio: "ignore" });
let t; for (let i = 0; i < 60 && !t; i++) { await sl(250); try { t = (await (await fetch(`http://127.0.0.1:${P}/json`)).json()).find(x => x.type === "page"); } catch {} }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); w.get(d.id)?.(d); };
const s = (method, params = {}) => new Promise(r => { w.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
await s("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }); await s("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }] }); await s("Page.navigate", { url: "file://" + path.resolve(f) }); await sl(1200);
if (js) { const r = await s("Runtime.evaluate", { expression: js, returnByValue: true, awaitPromise: true }); console.log(JSON.stringify(r.result.result?.value ?? r.result.exceptionDetails)); await sl(500); }
const r = await s("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width: 390, height: Math.min(3000, (await s("Runtime.evaluate", { expression: "document.documentElement.scrollHeight", returnByValue: true })).result.result.value), scale: 1 } });
fs.writeFileSync(out, Buffer.from(r.result.data, "base64")); ws.close(); c.kill(); await sl(300); fs.rmSync(tmp, { recursive: true, force: true });
