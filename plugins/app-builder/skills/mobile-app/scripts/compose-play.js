// Frames raw phone screenshots as 1080x1920 Google Play screenshots with a caption,
// and draws the 1024x500 feature graphic.
//
// Usage (needs `npm i --no-save @resvg/resvg-js@2.6.2` in the folder you run it from):
//   node compose-play.js <config.json> <rawShotsDir> <outDir>
//
// config.json:
// {
//   "colors": { "bg": "#17191C", "accent": "#F08A3E", "fg": "#F4F2EE", "sub": "#9BA1A8" },
//   "icon": "/abs/path/assets/images/icon.png",
//   "feature": { "title": "狮熊账本", "subtitle": "Lion & Panda", "lines": ["SGD + CNY · voice · offline", "新币人民币记账 · 语音 · 离线"] },
//   "shots": {
//     "en": [ { "file": "en-1-home.png", "out": "1-home.png", "title": "Spend in SGD and CNY", "sub": "One ledger for Singapore and China" } ],
//     "zh": [ ... ]
//   }
// }
// Raw shots of any phone size are scaled to fit; the output is always 1080x1920.
const fs = require('fs');
const path = require('path');
// Resolve the renderer from the folder you run in, so the skill folder stays free of node_modules.
const { Resvg } = require(require.resolve('@resvg/resvg-js', { paths: [process.cwd()] }));

const [configPath, rawDir, outDir] = process.argv.slice(2);
if (!outDir) { console.error('usage: node compose-play.js <config.json> <rawShotsDir> <outDir>'); process.exit(1); }
const cfg = JSON.parse(fs.readFileSync(configPath, 'utf8'));
const C = { bg: '#17191C', accent: '#F08A3E', fg: '#F4F2EE', sub: '#9BA1A8', ...cfg.colors };
// Hiragino Sans GB covers Chinese and Latin on macOS.
const fontFiles = ['/System/Library/Fonts/Hiragino Sans GB.ttc', '/System/Library/Fonts/HelveticaNeue.ttc'].filter((f) => fs.existsSync(f));
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const b64 = (f) => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

function render(svg, file, width) {
  const png = new Resvg(svg, {
    fitTo: { mode: 'width', value: width },
    font: { fontFiles, loadSystemFonts: fontFiles.length === 0, defaultFontFamily: 'Hiragino Sans GB' },
  }).render().asPng();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, png);
}

for (const [lang, list] of Object.entries(cfg.shots || {})) {
  for (const s of list) {
    const src = path.join(rawDir, s.file);
    const { w: rw, h: rh } = pngSize(src);
    const h = 1500, w = Math.round((rw / rh) * h), x = (1080 - w) / 2, y = 380;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="1920">
  <rect width="1080" height="1920" fill="${C.bg}"/>
  <text x="540" y="200" text-anchor="middle" font-size="68" font-weight="bold" fill="${C.fg}">${esc(s.title)}</text>
  <text x="540" y="282" text-anchor="middle" font-size="40" fill="${C.sub}">${esc(s.sub || '')}</text>
  <rect x="490" y="320" width="100" height="6" rx="3" fill="${C.accent}"/>
  <rect x="${x - 10}" y="${y - 10}" width="${w + 20}" height="${h + 20}" rx="58" fill="#2A2E34"/>
  <clipPath id="c"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="48"/></clipPath>
  <image clip-path="url(#c)" x="${x}" y="${y}" width="${w}" height="${h}" xlink:href="${b64(src)}"/>
</svg>`;
    render(svg, path.join(outDir, lang, s.out), 1080);
  }
}

if (cfg.feature && cfg.icon) {
  const f = cfg.feature;
  const lines = (f.lines || []).map((t, i) => `<text x="432" y="${345 + i * 45}" font-size="28" fill="${C.sub}">${esc(t)}</text>`).join('\n  ');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="500">
  <rect width="1024" height="500" fill="${C.bg}"/>
  <clipPath id="r"><rect x="90" y="110" width="280" height="280" rx="62"/></clipPath>
  <image clip-path="url(#r)" x="90" y="110" width="280" height="280" xlink:href="${b64(cfg.icon)}"/>
  <text x="430" y="215" font-size="66" font-weight="bold" fill="${C.fg}">${esc(f.title)}</text>
  <text x="432" y="275" font-size="40" fill="${C.accent}">${esc(f.subtitle || '')}</text>
  ${lines}
</svg>`;
  render(svg, path.join(outDir, 'feature-graphic.png'), 1024);
}
console.log('done:', outDir);
