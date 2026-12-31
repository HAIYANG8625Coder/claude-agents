// Border + water + satellite pictures for one place. Run inside the video folder:
//   node <skill>/scripts/fetch_map.mjs        reads place.json, writes data/map.json and assets/{base,detail,red}.jpg
// Only the place's name / ISO code and tile numbers are sent out.
import fs from 'fs'; import path from 'path'; import {createRequire} from 'module';
const sharp = createRequire(path.join(process.cwd(), 'x.js'))('sharp');   // from avatar-video/node_modules
const P = JSON.parse(fs.readFileSync('place.json', 'utf8')), B = P.border || {};
const UA = {'User-Agent': 'place-map-video/1.0'};
const die = m => { console.error('STOP: ' + m); process.exit(1) };
async function get(url, opt = {}, tries = 3) {
  for (let k = 0; ; k++) try {
    const r = await fetch(url, {headers: UA, signal: AbortSignal.timeout(120000), ...opt});
    if (!r.ok) throw new Error(r.status + ' ' + url); return await r.json();
  } catch (e) { if (k + 1 >= tries) throw e; await new Promise(f => setTimeout(f, 2000 * (k + 1))) }
}
const polys = g => g.type === 'MultiPolygon' ? g.coordinates : g.type === 'Polygon' ? [g.coordinates] : [];
const box = rs => { let b = [999, 99, -999, -99]; for (const r of rs) for (const [x, y] of r) { b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y) } return b };
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();

const mx = l => (l + 180) / 360, my = l => (1 - Math.asinh(Math.tan(l * Math.PI / 180)) / Math.PI) / 2;
// OpenStreetMap city borders often run through the sea. Cut them along the real coastline: draw the coast on a fine grid,
// label the areas it separates, and call an area sea when it lies on the right-hand side of the coast (OSM's rule).
// With several districts the same grid also joins them into one outline (many = true); sea = false skips the coast.
async function cutSea(rings, sea = true, many = false) {
  const bb = box(rings), a = [bb[1], bb[0], bb[3], bb[2]].map(v => v.toFixed(4)).join(',');
  const q = `[out:json][timeout:60];way["natural"="coastline"](${a});out geom;`;
  let ways = []; if (sea) try { ways = (await get('https://overpass-api.de/api/interpreter', {method: 'POST', body: new URLSearchParams({data: q})})).elements } catch (e) { die('could not load the coastline (' + e.message + '). Run again, or set "coast": false for an inland place.') }
  if (!ways.length && !many) return rings;
  const X0 = mx(bb[0]), Y0 = my(bb[3]), k = 1500 / Math.max(mx(bb[2]) - X0, my(bb[1]) - Y0), W = Math.ceil((mx(bb[2]) - X0) * k) + 4, H = Math.ceil((my(bb[1]) - Y0) * k) + 4;
  const P = ([x, y]) => [(mx(x) - X0) * k + 2, (my(y) - Y0) * k + 2], at = (x, y) => x >= 0 && y >= 0 && x < W && y < H ? y * W + x : -1;
  const lab = new Int32Array(W * H), votes = [], side = [];     // -1 = coast, 0 = not visited yet
  for (const w of ways) { const g = w.geometry.filter(Boolean).map(p => P([p.lon, p.lat]));
    for (let i = 1; i < g.length; i++) { const [x1, y1] = g[i - 1], [x2, y2] = g[i], dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy); if (!L) continue;
      for (let t = 0, m = Math.ceil(L * 3); t <= m; t++) { const c = at(Math.floor(x1 + dx * t / m), Math.floor(y1 + dy * t / m)); if (c >= 0) { lab[c] = -1; if (c % W) lab[c - 1] = -1 } }
      for (let t = 0; t <= L; t += 3) for (const s of [1, -1]) side.push([x1 + dx * t / L - dy / L * 3 * s, y1 + dy * t / L + dx / L * 3 * s, s]) } }   // s = 1: right-hand side
  let id = 0; for (let c0 = 0; c0 < W * H; c0++) { if (lab[c0]) continue; id++; const st = [c0]; lab[c0] = id;
    while (st.length) { const c = st.pop(), x = c % W; for (const n of [x ? c - 1 : -1, x < W - 1 ? c + 1 : -1, c - W, c + W]) if (n >= 0 && n < W * H && !lab[n]) { lab[n] = id; st.push(n) } } }
  for (const [x, y, s] of side) { const c = at(Math.floor(x), Math.floor(y)); if (c >= 0 && lab[c] > 0) votes[lab[c]] = (votes[lab[c]] || 0) + s }
  const R = rings.map(r => r.map(P)), on = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) { const h = []; for (const r of R) for (let i = 0; i < r.length; i++) { const u = r[i], v = r[(i + 1) % r.length], yy = y + .5; if (u[1] > yy !== v[1] > yy) h.push(u[0] + (yy - u[1]) / (v[1] - u[1]) * (v[0] - u[0])) }
    h.sort((p, q) => p - q); for (let i = 0; i + 1 < h.length; i += 2) for (let x = Math.max(0, Math.ceil(h[i] - .5)); x < Math.min(W, h[i + 1] - .5); x++) { const l = lab[y * W + x]; if (l < 0 || !((votes[l] || 0) > 0)) on[y * W + x] = 1 } }
  const next = new Map(), add = (x1, y1, x2, y2) => { const a = y1 * (W + 1) + x1; next.has(a) ? next.get(a).push(y2 * (W + 1) + x2) : next.set(a, [y2 * (W + 1) + x2]) }, O = (x, y) => { const c = at(x, y); return c >= 0 && on[c] };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (O(x, y)) { if (!O(x, y - 1)) add(x, y, x + 1, y); if (!O(x + 1, y)) add(x + 1, y, x + 1, y + 1); if (!O(x, y + 1)) add(x + 1, y + 1, x, y + 1); if (!O(x - 1, y)) add(x, y + 1, x, y) }
  const out = []; for (const a0 of [...next.keys()]) while (next.get(a0)?.length) {   // walk the edges into rings, then smooth the steps away
    let r = [], a = a0; do { r.push([a % (W + 1), Math.floor(a / (W + 1))]); a = next.get(a).pop() } while (a !== a0 && next.get(a)?.length);
    const n = r.length, ar = Math.abs(r.reduce((t, p, i) => t + p[0] * r[(i + 1) % n][1] - r[(i + 1) % n][0] * p[1], 0)) / 2; if (ar < 40) continue;
    r = r.map((_, i) => { let u = 0, v = 0; for (let j = -2; j <= 2; j++) { const p = r[(i + j + n) % n]; u += p[0] / 5; v += p[1] / 5 } return [u, v] }).filter((_, i) => i % 2 === 0);
    r = r.map(([x, y]) => [((x - 2) / k + X0) * 360 - 180, Math.atan(Math.sinh(Math.PI * (1 - 2 * ((y - 2) / k + Y0)))) * 180 / Math.PI]); r.push(r[0]); out.push(r) }
  console.log((many ? 'districts joined into one outline · ' : '') + 'coastline: cut the sea out of the border ·', ways.length, 'coast lines ·', out.length, 'pieces of land'); return out;
}

async function gb(iso, level, small) {
  const m = await get(`https://www.geoboundaries.org/api/current/gbOpen/${iso}/${level}/`);
  console.log(`border: geoBoundaries ${iso} ${level} · ${m.boundarySource} · ${m.boundaryLicense}`);
  return (await get(small ? m.simplifiedGeometryGeoJSON : m.gjDownloadURL)).features;
}
// ---- border -------------------------------------------------------------------------------------------------------
let land = [], regions = [], credit;
if (['CHN', 'TWN', 'IND', 'PAK', 'UKR', 'RUS', 'ISR', 'PSE', 'MAR'].includes(B.iso) && (B.level || 'ADM0') === 'ADM0')
  console.log('WARNING: this outline has disputed or regulated borders. Read "Borders" in references/sources.md before showing it.');
if (B.osm) {                                                 // {"osm": "Xiamen, China"}
  credit = ''; for (const q of [].concat(B.osm)) {              // a list of districts becomes one outline
    if (land.length) await new Promise(f => setTimeout(f, 1200));   // the public server allows one question a second
    const r = await get('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=5&polygon_geojson=1&q=' + encodeURIComponent(q));
    const hit = r.find(x => polys(x.geojson).length); if (!hit) die('OpenStreetMap has no area called ' + q);
    console.log('border: OpenStreetMap ·', hit.display_name); land.push(...polys(hit.geojson)) }
} else if (B.iso) {                                          // {"iso":"CHE"} or {"iso":"CHN","level":"ADM2","name":"Xiamen"}
  const level = B.level || 'ADM0'; let f = await gb(B.iso, level, true);
  if (B.name) { const all = f; let want = norm(B.name); f = f.filter(x => norm(x.properties.shapeName) === want);
    const like = all.filter(x => norm(x.properties.shapeName).startsWith(want)); if (!f.length && like.length === 1) { f = like; B.name = like[0].properties.shapeName }   // "Xiamen" finds "Xiamenshi"
    if (!f.length) die(`no "${B.name}" in ${B.iso} ${level}. Close names: ` + all.map(x => x.properties.shapeName).filter(n => norm(n).includes(norm(B.name).slice(0, 4))).slice(0, 20).join(', ')) }
  const b = box(f.flatMap(x => polys(x.geometry).flat()));
  if (b[2] - b[0] < 2) f = (await gb(B.iso, level, false)).filter(x => !B.name || norm(x.properties.shapeName) === norm(B.name));   // small place: full detail
  land = f.flatMap(x => polys(x.geometry)); credit = 'geoBoundaries';
} else die('place.json needs "border": {"iso": ...} or {"osm": ...}');
if (B.clip) { const [w, s, e, n] = B.clip; land = land.filter(p => { const b = box([p[0]]), x = (b[0] + b[2]) / 2, y = (b[1] + b[3]) / 2; return x > w && x < e && y > s && y < n }) }
land = land.flat(); if (!land.length) die('no land left: check "clip" (west, south, east, north)');
const many = Array.isArray(B.osm) && B.osm.length > 1, sea = B.osm ? B.coast !== false : !!B.coast;
if (sea || many) land = await cutSea(land, sea, many);
const most = Math.max(...land.map(r => r.length)); if (most < 250) console.log(`WARNING: the main outline has only ${most} points, so it will look crude next to the satellite picture. Try the other source ("osm" or "iso").`);
const bb = box(land); if (bb[2] - bb[0] > 90) die(`the outline is ${Math.round(bb[2] - bb[0])}° wide (far-away territories?). Add "clip": [west, south, east, north] to "border".`);
if (P.areas === 'regions') {
  const lv = P.regions_level || 'ADM1';
  regions = (await gb(B.iso, lv, bb[2] - bb[0] > 4)).map(x => ({name: x.properties.shapeName, rings: polys(x.geometry).flat()}));
}
// ---- one scale for every place: the whole outline always fills the same part of the screen ------------------------
const x0 = mx(bb[0]), x1 = mx(bb[2]), y0 = my(bb[3]), y1 = my(bb[1]);
const K = Math.min(1425 / (x1 - x0), 1260 / (y1 - y0)), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;   // world units per map width
const W = 2200, H = 3400, ox = cx * K - W / 2, oy = cy * K - H / 2;
// ---- water --------------------------------------------------------------------------------------------------------
let water = []; const kind = P.water === undefined ? (bb[2] - bb[0] > 8 ? 'lakes' : bb[2] - bb[0] > 1.5 ? false : 'osm')   // mid-size places: neither source fits well, the satellite picture still shows the lakes
  : P.water;
try {
  if (kind === 'lakes') {
    const f = (await get('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_lakes.geojson')).features;
    water = f.flatMap(x => x.geometry ? polys(x.geometry).map(p => p[0]) : []).filter(r => { const b = box([r]); return b[2] > bb[0] && b[0] < bb[2] && b[3] > bb[1] && b[1] < bb[3] });
  } else if (kind === 'osm') {
    const a = [bb[1], bb[0], bb[3], bb[2]].map(v => v.toFixed(4)).join(',');
    const q = `[out:json][timeout:90];(way["natural"="water"](if:length()>1500)(${a});relation["natural"="water"](${a}););out geom;`;
    const e = (await get('https://overpass-api.de/api/interpreter', {method: 'POST', body: new URLSearchParams({data: q})})).elements;
    for (const x of e) {
      if (/strait|sea|harbour|bay/i.test(x.tags?.name || '') || x.tags?.water === 'river') continue;
      const ways = x.type === 'way' ? [x.geometry] : x.members.filter(m => m.role === 'outer' && m.geometry).map(m => m.geometry);
      const ps = ways.map(w => w.filter(Boolean).map(p => [p.lon, p.lat])).filter(w => w.length > 1), eq = (a, b) => a[0] === b[0] && a[1] === b[1];
      while (ps.length) { let r = ps.shift(), go = true;          // join the outer pieces into closed rings
        while (go && !eq(r[0], r.at(-1))) { go = false;
          for (let i = 0; i < ps.length; i++) { const w = ps[i]; if (eq(w[0], r.at(-1))) r = r.concat(w.slice(1)); else if (eq(w.at(-1), r.at(-1))) r = r.concat([...w].reverse().slice(1)); else continue; ps.splice(i, 1); go = true; break } }
        water.push(r) }
    }
  }
} catch (e) { console.log('WARNING: no water layer (' + e.message + '). The map still works; run again later for lakes.') }
// ---- satellite pictures (Sentinel-2 cloudless 2016 by EOX, CC BY 4.0: later years do not allow commercial use) ----
async function mosaic(pxPerUnit, w, s, e, n, out) {               // corners in map fractions
  const z = Math.max(2, Math.min(14, Math.round(Math.log2(K * pxPerUnit / 256)))), N = 2 ** z, c = v => Math.max(0, Math.min(N - 1, Math.floor(v * N)));
  const a = c(w), b = c(e), t = c(n), u = c(s), jobs = [], parts = []; let bad = 0;
  for (let y = t; y <= u; y++) for (let x = a; x <= b; x++) jobs.push([x, y]);
  await Promise.all([...Array(8)].map(async () => { while (jobs.length) { const [x, y] = jobs.pop(); let ok = false;
    for (let k = 0; k < 3 && !ok; k++) try { const r = await fetch(`https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/${z}/${y}/${x}.jpg`, {headers: UA, signal: AbortSignal.timeout(15000)});
      if (r.ok) { parts.push({input: Buffer.from(await r.arrayBuffer()), left: (x - a) * 256, top: (y - t) * 256}); ok = true } } catch {}
    if (!ok) bad++ } }));
  const pw = (b - a + 1) * 256, ph = (u - t + 1) * 256;
  if (bad > 0.02 * (parts.length + bad)) die(`${bad} of ${parts.length + bad} satellite tiles failed. Run again.`);
  await sharp({create: {width: pw, height: ph, channels: 3, background: '#1d4a55'}}).composite(parts).jpeg({quality: 90}).toFile(out);
  console.log(out, pw + 'x' + ph, 'zoom', z, 'tiles', parts.length, 'failed', bad);
  return {x: a / N * K - ox, y: t / N * K - oy, w: (b - a + 1) / N * K, h: (u - t + 1) / N * K};
}
fs.mkdirSync('assets/logos', {recursive: true}); fs.mkdirSync('data', {recursive: true});
const pad = 25 / K, base = await mosaic(1.2, ox / K, (oy + H) / K, (ox + W) / K, oy / K, 'assets/base.jpg');
const detail = await mosaic(4, x0 - pad, y1 + pad, x1 + pad, y0 - pad, 'assets/detail.jpg');
const {data: g, info} = await sharp('assets/detail.jpg').greyscale().normalise().raw().toBuffer({resolveWithObject: true});
const o = Buffer.alloc(info.width * info.height * 3);             // brightness -> dark red .. bright red
for (let i = 0; i < info.width * info.height; i++) { const v = Math.min(1, g[i * info.channels] / 255 * 1.35 + .12); o[i * 3] = 70 + 150 * v; o[i * 3 + 1] = 4 + 22 * v; o[i * 3 + 2] = 8 + 20 * v }
await sharp(o, {raw: {width: info.width, height: info.height, channels: 3}}).jpeg({quality: 88}).toFile('assets/red.jpg');
fs.writeFileSync('data/map.json', JSON.stringify({K, ox, oy, W, H, base, detail, credit, osm: !!B.osm || (kind === 'osm' && water.length > 0), land, regions, water}));
console.log('data/map.json · outline pieces', land.length, '· regions', regions.length, '· water', water.length, '\nregion names:', regions.map(r => r.name).join(', ') || '-');
