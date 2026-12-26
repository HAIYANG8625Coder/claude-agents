// node make.mjs -> <n>-xhs.png (3:4), <n>-yt.png (16:9), <n>-short-xhs.png (3:4). Style: template-tutorial/cover.
import { createRequire } from 'module'; import { dirname } from 'path'; import { fileURLToPath } from 'url'
const { chromium } = createRequire(import.meta.url)('playwright'); const D = dirname(fileURLToPath(import.meta.url))
const G = (x, y, w, h, n, c = '#8b8578') => Array.from({ length: n }, (_, i) => `<path d="M${x + 34} ${y + 80 + i * (h - 110) / n}h${(w - 68) * [1, .8, .92, .6][i % 4]}" stroke="${c}" stroke-width="10"/>`).join('')
const paper = (x, y, w, h, f = '#fffdf7') => `<path d="M${x} ${y}h${w - 50}l50 50v${h - 50}h${-w}z" fill="${f}"/><path d="M${x + w - 50} ${y}v50h50"/>`
const lens = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#e3edfb" fill-opacity=".55" stroke="#3b6fb6" stroke-width="16"/><path d="M${x + r * .75} ${y + r * .75}l84 84" stroke="#3b6fb6" stroke-width="30"/>`
const DRAW = {
  1: paper(120, 20, 400, 520) + G(120, 20, 400, 520, 7) + '<ellipse cx="300" cy="245" rx="205" ry="48" stroke="#c62f22" stroke-width="14"/>'
    + '<path d="M690 330l110-170 60 38-110 170-74 40z" fill="#ffd45c"/><path d="M560 500h270" stroke-dasharray="4 24"/><path d="M600 60l60 60M660 60l-60 60" stroke="#c62f22" stroke-width="16"/>' ,
  2: paper(40, 90, 280, 380, '#ece6d8') + G(40, 90, 280, 380, 3) + '<path d="M360 280h120" stroke="#c2571a" stroke-width="18"/><path d="M470 240l52 40-52 40" stroke="#c2571a" stroke-width="18"/>'
    + paper(560, 20, 310, 500) + G(610, 40, 260, 480, 6, '#2b2620') + [0, 1, 2].map(i => `<path d="M588 ${130 + i * 128}l16 16 30-36" stroke="#2e8b57" stroke-width="13"/>`).join(''),
  3: '<path d="M130 20h380v500l-38-28-38 28-38-28-38 28-38-28-38 28-38-28-38 28-38-28-38 28z" fill="#fffdf7"/>' + G(130, 0, 380, 500, 6)
    + [1, 3].map(i => `<ellipse cx="320" cy="${80 + i * 65}" rx="205" ry="34" stroke="#c62f22" stroke-width="13"/>`).join('') + lens(640, 190, 100)
    + '<g fill="#ffd45c"><circle cx="640" cy="450" r="52"/><circle cx="770" cy="420" r="52"/></g><path d="M640 424v52M770 394v52" stroke-width="10"/>' }
const T = [ // n, kind, small tag, line 1 (orange), line 2, yellow line
  [1, 'full', 'AI 帮你解决一件事', '签字前', '先问AI三句', '租房合同 · 三句话复制就能用'], [2, 'full', 'AI 帮你解决一件事', '没回音？', '简历这样改', '对着职位改 · 不编一个字'],
  [3, 'full', 'AI 帮你解决一件事', '钱花哪了', '让AI查账单', '找出忘掉的自动扣费'],
  [1, 'short', '租房合同', '扣多少', '房东说了算？', '签字前，先问 AI 三句'], [2, 'short', '改简历', '同一件事', '两种写法', '你会想面试哪一份？'], [3, 'short', '健身房去一次', 'S$132', '钱花哪了', '三句话查出自动扣费']]
const css = '*{margin:0;box-sizing:border-box}body{background:#f7efdf;font-family:"PingFang SC","Noto Sans CJK SC",sans-serif;font-weight:700;color:#2b2620;overflow:hidden}.t{display:inline-block;background:#c2571a;color:#fff;border-radius:20px}.y{background:#ffd45c;border:7px solid #2b2620;border-radius:24px 34px 22px 36px;display:inline-block;white-space:nowrap}.o{color:#c2571a}.a,.b{white-space:nowrap}'
const xhs = 'body{width:1080px;height:1440px;text-align:center}.t{font-size:58px;line-height:100px;padding:0 44px;margin-top:70px}.a{font-size:220px;line-height:256px;margin-top:20px}.b{font-size:156px;line-height:196px}svg{width:900px;display:block;margin:24px auto 0}.y{font-size:62px;line-height:112px;padding:0 44px;margin-top:26px}'
const yt = 'body{width:1280px;height:720px;position:relative}.l{position:absolute;left:54px;top:48px}.t{font-size:44px;line-height:76px;padding:0 32px}.a{font-size:190px;line-height:220px;margin-top:10px}.b{font-size:122px;line-height:156px}.y{font-size:46px;line-height:86px;padding:0 30px;margin-top:36px}svg{position:absolute;right:34px;top:330px;width:540px}'
const br = await chromium.launch()
await Promise.all(T.flatMap(([n, k, t, a, b, y]) => (k == 'full' ? ['xhs', 'yt'] : ['xhs']).map(async s => {
  const [w, h] = s == 'xhs' ? [1080, 1440] : [1280, 720]; const p = await br.newPage({ viewport: { width: w, height: h } })
  const svg = `<svg viewBox="0 0 900 560" fill="none" stroke="#2b2620" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">${DRAW[n]}</svg>`
  const head = `<div class="t">${t}</div><div class="a o">${a}</div><div class="b">${b}</div>`, yel = `<div class="y">${y}</div>`
  await p.setContent(`<meta charset="utf-8"><style>${css}${s == 'xhs' ? xhs : yt}</style>` + (s == 'xhs' ? head + svg + yel : `<div class="l">${head}${yel}</div>${svg}`))
  await p.screenshot({ path: `${D}/${n}${k == 'short' ? '-short' : ''}-${s}.png` }) })))
await br.close()
