#!/usr/bin/env python3
"""Build the map video from place.json + data/map.json. Run inside the video folder:
     python3 -I <skill>/scripts/build.py            real voice if timing.json exists, else an estimated silent timing
     python3 -I <skill>/scripts/build.py --draft    ignore the voice, silent timing
   Writes index.html, script.json (what the voice reads) and data/lit.json. place.json is described in references/place-json.md."""
import json, math, os, re, sys, html

def stop(m): sys.exit('STOP: ' + m)
P = json.load(open('place.json', encoding='utf-8')); M = json.load(open('data/map.json', encoding='utf-8'))
ITEMS, LINES = P['items'], P['lines']; IDX = {c['id']: i for i, c in enumerate(ITEMS)}; n = len(ITEMS)
if len(IDX) != n: stop('two items share an id')
if n < 2: stop('at least 2 items are needed')
REGIONS = P.get('areas') == 'regions'; EN = P.get('lang') == 'en'; UNIT = P.get('unit', 'companies' if EN else '家'); FINALE = P.get('finale', True)
esc = lambda s: html.escape(str(s), quote=False)
def rich(s): return re.sub(r'\*(.+?)\*', r'<b>\1</b>', esc(s)).replace('|', '<br>')      # *yellow*  | new line

# ---------- words and their times ----------------------------------------------------------------------------------
script = [{'say': l['say']} for l in LINES]
if not os.path.exists('script.json') or json.load(open('script.json', encoding='utf-8')) != script:
    json.dump(script, open('script.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
VOICE = os.path.exists('timing.json') and '--draft' not in sys.argv
if VOICE:
    TM = json.load(open('timing.json', encoding='utf-8')); TOTAL = TM['total']; W0 = json.load(open(TM['take_dir'] + '/words.aligned.json', encoding='utf-8'))
    W0 = W0['words'] if isinstance(W0, dict) else W0
    CH = [(ch, w['start_time']) for w in W0 for ch in w['text'].replace(' ', '')]; START = [l['start'] for l in TM['lines']]
    if len(START) != len(LINES): stop('the voice has %d lines, place.json has %d: record a new take, or use --draft' % (len(START), len(LINES)))
else:                                                       # about the speed of the approved Singapore episode
    t, CH, START = .3, [], []
    for l in LINES:
        START.append(t)
        for w in re.findall(r"[A-Za-z0-9.'&+-]+|\s+|.", l['say']):
            if w.isspace(): continue
            d = .5 if w in '。？！?!' else .3 if w in '，、,：；' else .22 if len(w) == 1 else min(.8, .18 + .06 * len(w))
            if EN: d = .42 if w in '.?!' else .2 if w in ',:;' else .1 + .042 * len(w)      # English words run faster
            for ch in w: CH.append((ch, round(t, 3)))
            t += d
    TOTAL = round(t + 1.2, 2)
if EN: CH = [c for c in CH if c[0].isalnum()]                # English words come back without punctuation or hyphens
TEXT = ''.join(c for c, _ in CH).lower(); squash = lambda s: re.sub(r'[\W_]' if EN else r'\s', '', s).lower()
if VOICE and re.sub(r'\W', '', TEXT) != re.sub(r'\W', '', squash(''.join(l['say'] for l in LINES))): stop('the voice does not say what place.json says: record a new take, or use --draft')
pos = [0]
for l in LINES: pos.append(TEXT.find(squash(l['say'])[:14 if EN else 4], pos[-1] + (len(pos) > 1)))
def said(phrase, i, frm=0):                                 # time of a phrase inside line i
    a = max(pos[i + 1], frm); k = TEXT.find(squash(phrase), a); end = pos[i + 2] if i + 2 < len(pos) else len(TEXT)
    if pos[i + 1] < 0 or k < 0 or k >= end: stop('line %d does not say "%s": set "at" to the words the voice really says' % (i + 1, phrase))
    return CH[k][1], k
LS = [max(0, s - .06) for s in START]; LEND = LS[1:] + [TOTAL]

# ---------- captions, and the moment every item lights up -----------------------------------------------------------
caps, lit, line_of = [], {}, {}
for i, l in enumerate(LINES):
    show = l.get('show', l['say']); parts = show if isinstance(show, list) else [{'text': show}]
    ps = [LS[i] if k == 0 and 'at' not in p else said(p['at'], i)[0] for k, p in enumerate(parts)] + [LEND[i]]
    frm = 0
    for k, p in enumerate(parts):
        ids = re.findall(r'\{(\w+):', p['text']); ts = []
        for q in ids:
            if q not in IDX: stop('line %d lights "%s", which is not in items' % (i + 1, q))
            if q in lit: stop('"%s" lights up twice' % q)
            c = ITEMS[IDX[q]]; name = c.get('at') or re.search(r'\{%s:([^}]*)\}' % q, p['text'])[1]
            lit[q], frm = said(name, i, frm); frm += 1; line_of[q] = i; ts.append(lit[q])
        def mark(on):                                       # past white, now yellow, later grey
            def f(m): j = ids.index(m[1]); return '<b>%s</b>' % m[2] if j == on else m[2] if j < on else '<u>%s</u>' % m[2]
            return re.sub(r'\{(\w+):([^}]*)\}', f, rich(p['text']))
        cuts = [ps[k]] + ts[1:] + [ps[k + 1]]
        for j in range(max(1, len(ids))): caps.append((cuts[j], cuts[j + 1], mark(j)))
for _, _, t in caps:
    for part in re.sub(r'</?[bu]>', '', t).split('<br>'):
        if EN and len(html.unescape(part)) > 34: print('WARNING: caption line too wide, split it with |: ' + part)
miss = [c['id'] for c in ITEMS if c['id'] not in lit]
if miss: stop('never lit by any line: ' + ', '.join(miss))
ITEMS.sort(key=lambda c: lit[c['id']]); LT = [round(lit[c['id']], 3) for c in ITEMS]
gaps = [(b - a, ITEMS[i + 1]['id']) for i, (a, b) in enumerate(zip(LT, LT[1:]))]
for g, q in gaps:
    if g < .55: print('WARNING: "%s" lights only %.2f s after the one before: add a word or two to the line' % (q, g))

# ---------- geometry (world units; the outline is always about 1425 wide or 1260 high) -------------------------------
def pt(lon, lat): return (lon + 180) / 360 * M['K'] - M['ox'], (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * M['K'] - M['oy']
def thin(r):
    o = [r[0]]
    for p in r[1:]:
        if math.dist(p, o[-1]) > .6: o.append(p)
    return o
def area(r): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2
def world(rings, least=0): return [q for q in (thin([pt(*p[:2]) for p in r]) for r in rings if r) if len(q) > 3 and area(q) > least]
def d_of(rings): return ''.join('M' + 'L'.join('%.1f %.1f' % p for p in r) + 'Z' for r in rings)
land = world(M['land']); LAND = d_of(land); WATER = d_of(world(M['water'], 12))
xs = [p[0] for r in land for p in r]; ys = [p[1] for r in land for p in r]; BB = (min(xs), min(ys), max(xs), max(ys))
G = 4
def fill(rings):                                            # grid squares whose middle is inside
    out = set(); yy = [p[1] for r in rings for p in r]
    for gy in range(int(min(yy) // G), int(max(yy) // G) + 1):
        y = gy * G + G / 2; hit = sorted(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for r in rings for a, b in zip(r, r[1:] + r[:1]) if (a[1] > y) != (b[1] > y))
        for a, b in zip(hit[::2], hit[1::2]): out.update((gx, gy) for gx in range(math.ceil((a - G / 2) / G), int((b - G / 2) // G) + 1))
    return out
mid = lambda k: (k[0] * G + G / 2, k[1] * G + G / 2)
HOME = [pt(c['lon'], c['lat']) for c in ITEMS]
for c, h in zip(ITEMS, HOME):
    if not (BB[0] - 30 < h[0] < BB[2] + 30 and BB[1] - 30 < h[1] < BB[3] + 30): stop('"%s" is outside the map: check lat/lon (or "clip")' % c['id'])
if REGIONS:                                                 # real provinces / states / cantons
    R = {r['name']: world(r['rings']) for r in M['regions']}
    if not R: stop('"areas": "regions" needs the region borders: run fetch_map.mjs again')
    F = {k: fill(v) for k, v in R.items() if v}; own, used = [], {}
    for c, h in zip(ITEMS, HOME):
        nm = c.get('region') or min(F, key=lambda k: min((math.dist(mid(q), h) for q in F[k]), default=9e9))
        if nm not in F: stop('no region called "%s". Names: %s' % (nm, ', '.join(R)))
        if nm in used: stop('"%s" and "%s" are both in %s. One item per region: drop one, or use "areas": "spread"' % (used[nm], c['id'], nm))
        used[nm] = c['id']; own.append(nm); print('%-14s region %s' % (c['id'], nm))
    CELLS = [R[k] for k in own]; grid = {q: i for i, k in enumerate(own) for q in F[k]}
else:                                                       # areas start at the real address, then spread until about the same size
    big = max(area(r) for r in land); LANDPTS = sorted(fill([r for r in land if area(r) > .08 * big])); P2 = [mid(k) for k in LANDPTS]
    GR = [c.get('grow', 0) ** 2 for c in ITEMS]              # "grow": push the borders of a squeezed area outwards
    S = list(HOME); near = lambda p: min(range(n), key=lambda i: (p[0] - S[i][0]) ** 2 + (p[1] - S[i][1]) ** 2 - GR[i])
    for a in range(n):                                      # neighbours in one building would give an empty area
        for b in range(a):
            if math.dist(S[a], S[b]) < 1: S[a] = (S[a][0] + 1.5 * math.cos(a), S[a][1] + 1.5 * math.sin(a))
    for _ in range(P.get('spread', 3)):
        o = [[] for _ in S]
        for p in P2[::5]: o[near(p)].append(p)
        S = [(s[0] + .7 * (sum(p[0] for p in q) / len(q) - s[0]), s[1] + .7 * (sum(p[1] for p in q) / len(q) - s[1])) if q else s for s, q in zip(S, o)]
    out = [c['id'] for i, c in enumerate(ITEMS) if near(HOME[i]) != i]
    if out: print('NOTE: real address lies outside its own coloured area: %s. Lower "spread" (now %d) keeps areas true to place; higher makes them more even.' % (', '.join(out), P.get('spread', 3)))
    def cell(i):                                            # Voronoi: cut a big box by the line halfway to every other item
        Q = [(BB[0] - 60, BB[1] - 60), (BB[2] + 60, BB[1] - 60), (BB[2] + 60, BB[3] + 60), (BB[0] - 60, BB[3] + 60)]; a = S[i]
        for j, b in enumerate(S):
            if j == i: continue
            nx, ny = b[0] - a[0], b[1] - a[1]; k = (b[0] ** 2 + b[1] ** 2 - a[0] ** 2 - a[1] ** 2 + GR[i] - GR[j]) / 2; f = lambda p: p[0] * nx + p[1] * ny - k; O = []
            for p, q in zip(Q, Q[1:] + Q[:1]):
                u, v = f(p), f(q)
                if u <= 0: O.append(p)
                if u * v < 0: t = u / (u - v); O.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            Q = O
        return Q
    CELLS = [[cell(i)] for i in range(n)]; grid = {k: near(p) for k, p in zip(LANDPTS, P2)}
MINE = [[k for k, v in grid.items() if v == i] for i in range(n)]
for c, m in zip(ITEMS, MINE):
    if not m: stop('"%s" got no area on the map: check its lat/lon' % c['id'])

# ---------- labels: logo (optional), name, tag ----------------------------------------------------------------------
def size(path):                                             # width / height of an svg, png or jpg
    b = open(path, 'rb').read()
    if b[:4] == b'\x89PNG': return int.from_bytes(b[16:20], 'big') / int.from_bytes(b[20:24], 'big')
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b):
            if b[i + 1] in (0xC0, 0xC1, 0xC2): return int.from_bytes(b[i + 7:i + 9], 'big') / int.from_bytes(b[i + 5:i + 7], 'big')
            i += 2 + int.from_bytes(b[i + 2:i + 4], 'big')
    s = re.search(r'<svg[^>]*>', b.decode('utf-8', 'ignore'), re.S)
    if s:
        v = re.search(r'viewBox\s*=\s*["\']([^"\']+)', s[0]); w, h = (re.search(r'\b%s\s*=\s*["\']([\d.]+)(?:px)?["\']' % a, s[0]) for a in ('width', 'height'))
        if v: a = [float(x) for x in re.split(r'[\s,]+', v[1].strip())]; return a[2] / a[3]
        if w and h: return float(w[1]) / float(h[1])
    stop('cannot read the size of ' + path)
ems = lambda s: sum(1 if ord(ch) > 0x2e7f else .58 for ch in s)
TS = .115
for c in ITEMS:
    c['r'] = c.get('ratio') or (size('assets/logos/' + c['logo']) if c.get('logo') else 0)
    if not c['r'] and not c.get('name'): stop('"%s" needs a logo or a name' % c['id'])
    c['fs'] = min(.2, 1 / ems(c['name'])) if c.get('name') and c['r'] else min(.34, .98 / ems(c['name'])) if c.get('name') else 0
    c['ts'] = min(TS, .92 / (ems(c['tag']) + .9)) if c.get('tag') else 0
def parts(c):                                               # heights as a share of the block width
    lh = min(1 / c['r'], .46) if c['r'] else 0; nh = c['fs'] * 1.22; return lh, nh, lh + (.05 if lh else 0) + nh + c['ts'] * 1.6
def biggest(i, ratio):
    best = (0, 0, 0)
    for gx, gy in MINE[i]:
        w = best[0] + G
        while True:
            hw, hh = int(w / 2 * 1.04 // G), int(w / ratio / 2 * 1.15 // G)
            if not all(grid.get((x, y)) == i for x in range(gx - hw, gx + hw + 1) for y in range(gy - hh, gy + hh + 1)): break
            best = (w, gx * G + G / 2, gy * G + G / 2); w += G
    return best
def fit(i, ratio):                                          # 84% of the biggest box, as close to the middle of the area as possible
    w = biggest(i, ratio)[0] * .84; m = MINE[i]; ax, ay = sum(k[0] for k in m) / len(m), sum(k[1] for k in m) / len(m)
    if ITEMS[i].get('pin'): ax, ay = (v / G - .5 for v in HOME[i])   # "pin": as close to the real address as possible
    for gx, gy in sorted(m, key=lambda k: (k[0] - ax) ** 2 + (k[1] - ay) ** 2):
        hw, hh = int(w / 2 * 1.1 // G), int(w / ratio / 2 * 1.25 // G)
        if all(grid.get((x, y)) == i for x in range(gx - hw, gx + hw + 1) for y in range(gy - hh, gy + hh + 1)): return w, gx * G + G / 2, gy * G + G / 2
    return biggest(i, ratio)
cx, cy = (BB[0] + BB[2]) / 2, (BB[1] + BB[3]) / 2; full = min(1040 / (BB[2] - BB[0]), 920 / (BB[3] - BB[1]))
L = [fit(i, 1 / parts(c)[2]) for i, c in enumerate(ITEMS)]; wide = []; small = []
for i, (c, (w, x, y)) in enumerate(zip(ITEMS, L)):          # last shot: no tag, logo + name as big as the area allows
    W2, X2, Y2 = biggest(i, 1 / (parts(c)[2] - c['ts'] * 1.6)); q = max(1, .95 * W2 / w); cy2 = y - w * c['ts'] * .8
    if c.get('pin'): q, X2, Y2 = 1, x, cy2                  # a pinned label stays put in the last shot
    wide.append([c['id'], round(q, 3), round(X2 - x, 1), round(Y2 - cy2, 1), round(x, 1), round(cy2, 1)]); px = w * q * full
    print('%-14s lights %6.2f s · label %3d px wide on the full map%s' % (c['id'], LT[i], px, '   <-- TOO SMALL' if px < 60 else ''))
    if px < 60: small.append(c['id'])
if small: print('WARNING: unreadable on a phone in the last shot: %s. Take items out%s.' % (', '.join(small), ' or use "areas": "spread"' if REGIONS else ' or raise "spread"'))

KIND = {'company': '#f4f2ee', 'product': '#ffe9bd', 'food': '#ffdccb', 'place': '#d9edcf', 'school': '#dbe4fb'}
svg, clips = [], []
for i, (c, P0, (w, x, y)) in enumerate(zip(ITEMS, CELLS, L)):
    d = d_of(P0); lh, nh, bh = parts(c); top = y - w * bh / 2; lw = w * lh * c['r']; t0 = top + w * (lh + (.05 if lh else 0)); ts = w * c['ts']; tw = ts * (ems(c.get('tag', '')) + .9)
    clips.append(f'<clipPath id="k{i}"><path d="{d}" clip-rule="evenodd"/></clipPath>')
    svg.append(f'<g id="c-{c["id"]}" class="cell" clip-path="url(#land)"><g clip-path="url(#k{i})"><path d="{d}" fill="{c.get("color") or KIND[c.get("kind", "company")]}"/><path class="warm" d="{d}" fill="#ffe9b0"/><path d="{WATER}" fill="#a9d3ea"/></g>'
               f'<path d="{d}" fill="none" stroke="#55504a" stroke-width=".7"/><path class="gold" d="{d}" fill="none" stroke="#f2b632" stroke-width="3"/></g><g id="l-{c["id"]}" class="logo"><g id="h-{c["id"]}">'
               + (f'<image href="assets/logos/{esc(c["logo"])}" x="{x - lw / 2:.1f}" y="{top:.1f}" width="{lw:.1f}" height="{w * lh:.1f}"/>' if lh else '')
               + (f'<text x="{x:.1f}" y="{t0 + w * c["fs"] * .92:.1f}" font-size="{w * c["fs"]:.1f}" class="nm">{esc(c["name"])}</text>' if nh else '')
               + (f'<g class="tg"><rect x="{x - tw / 2:.1f}" y="{t0 + w * nh + ts * .17:.1f}" width="{tw:.1f}" height="{ts * 1.4:.1f}" rx="{ts * .3:.1f}"/><text x="{x:.1f}" y="{t0 + w * nh + ts * 1.23:.1f}" font-size="{ts:.1f}">{esc(c["tag"])}</text></g>' if ts else '') + '</g></g>')

# ---------- camera, cards, counter ----------------------------------------------------------------------------------
last = LT[-1]; visit = n - 1 if FINALE else n; top_zoom = 7 if REGIONS else 4.3
end_line = line_of[ITEMS[-1]['id']]
back = max(LS[end_line] - .15, LT[-2] + .75) if FINALE else max((LS[end_line + 1] if end_line + 1 < len(LS) else last + 1.2) - .15, last + .8)
s0 = full * .97; stops = [[0, 0, cx, BB[1] + 215 / s0, s0]]              # opening: outline starts just under the title
for i in range(visit): w, x, y = L[i]; stops.append([max(stops[-1][1], LT[i] - (.95 if i == 0 else .62)), LT[i] + .1, x, y, min(600 / w, ITEMS[i].get('zoom', top_zoom))])
cards = []
for i, l in enumerate(LINES):
    if not l.get('card'): continue
    cards.append((LS[i], LEND[i], l['card']))
    if LT[0] < LS[i] < back: stops.append([LS[i] - .1, LS[i] + .6, cx, cy, full])       # look at the whole map while a fact is read
stops.append([back, max(back + .5, last - .05) if FINALE else back + .9, cx, cy, full]); stops.sort(key=lambda s: s[0])
for a, b in zip(stops, stops[1:]):
    if a[1] > b[0]: a[1] = max(a[0], b[0])
CAP = ''.join(f'<div class="cap" id="cap{i}"><span>{t}</span></div>' for i, (a, b, t) in enumerate(caps))
CNT = ''.join(f'<div class="cnt" id="n{i + 1}"><span>{esc(P.get("counter", "" if EN else "已点亮"))} <b>{i + 1}</b> / {n} {esc(UNIT)}</span></div>' for i in range(n))
CARD = ''.join(f'<div class="card" id="card{i}"><b>{esc(c["big"])}</b><p>{rich(c["small"])}</p></div>' for i, (_, _, c) in enumerate(cards))
credit = ' · '.join(x for x in ['Sentinel-2 cloudless 2016 by EOX', M.get('credit'), '© OpenStreetMap' if M.get('osm') else ''] if x)
note = ' · '.join(x for x in ['' if REGIONS else 'Areas are illustrative' if EN else '分区仅为示意', P.get('note', ''), ('As of ' if EN else '资料截至') + P['asof'] if P.get('asof') else ''] if x)
data = dict(wide=wide, back=round(back, 3), stops=[[round(v, 3) for v in s] for s in stops], caps=[[round(a, 3), round(b, 3)] for a, b, _ in caps], lit=[[c['id'], t] for c, t in zip(ITEMS, LT)],
            cards=[[round(a, 3), round(b, 3)] for a, b, _ in cards], box=[[c['id'], round(x, 1), round(y, 1), round(w / 2, 1), round(w * parts(c)[2] / 2, 1)] for c, (w, x, y) in zip(ITEMS, L)], finale=FINALE, total=TOTAL)
b, dt = M['base'], M['detail']; img = lambda f, r: f'<image href="assets/{f}.jpg" x="{r["x"]:.2f}" y="{r["y"]:.2f}" width="{r["w"]:.2f}" height="{r["h"]:.2f}" preserveAspectRatio="none"/>'
CT = 1290 if EN else 1390                                    # English goes to TikTok, whose own text covers more of the bottom
title_px = min(210, int(1000 / max(1, ems(P['place'])))); AUDIO = f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-volume="1"></audio>' if VOICE else ''
open('index.html', 'w', encoding='utf-8').write(f'''<!doctype html><html lang="{'en' if EN else 'zh'}"><head><meta charset="utf-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
@font-face{{font-family:"PingFang SC";src:local("PingFang SC"),local("PingFangSC-Semibold")}}
*{{margin:0;box-sizing:border-box}}body{{background:#12323b}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#12323b;font-family:"PingFang SC";font-weight:600;color:#fff}}
#world{{position:absolute;left:0;top:0;width:{M['W']}px;height:{M['H']}px;transform-origin:0 0}}#world svg{{position:absolute;left:0;top:0;overflow:visible}}
.cell,.logo,.cap,.cnt,.card{{opacity:0}}
.shade{{position:absolute;left:0;right:0;top:0;height:760px;background:linear-gradient(rgba(6,18,22,.72),rgba(6,18,22,0))}}
#title{{position:absolute;left:0;right:0;top:250px;text-align:center}}#title i{{display:inline-block;font-style:normal;font-size:40px;line-height:68px;padding:0 32px;border-radius:34px;background:#17130c;color:#ffd84a}}
#title h1{{font-size:{title_px}px;line-height:1.19;font-weight:800;letter-spacing:6px;-webkit-text-stroke:18px #111;paint-order:stroke fill;margin-top:14px}}#title p{{font-size:58px;line-height:70px;letter-spacing:4px;-webkit-text-stroke:10px #111;paint-order:stroke fill}}
.card{{position:absolute;left:0;right:0;top:205px;text-align:center}}.card b{{display:block;font-size:170px;line-height:200px;font-weight:800;-webkit-text-stroke:16px #111;paint-order:stroke fill}}.card p{{font-size:52px;line-height:64px;-webkit-text-stroke:10px #111;paint-order:stroke fill}}
.cnt{{position:absolute;left:0;right:0;top:300px;text-align:center}}.cnt span,.cap span{{display:inline-block;background:rgba(20,18,16,.92);border-radius:20px;white-space:nowrap}}.cnt span{{font-size:50px;line-height:88px;padding:0 34px}}
.cap{{position:absolute;left:0;right:0;top:{CT}px;text-align:center}}.cap span{{font-size:{54 if EN else 62}px;line-height:{76 if EN else 88}px;padding:16px 42px}}.cap u{{text-decoration:none;color:#a39d94}}.logo text{{text-anchor:middle;fill:#1c1a17;font-weight:700}}.logo .tg rect{{fill:#1c1a17}}.logo .tg text{{fill:#ffd84a;font-weight:600}}b{{color:#ffd84a;font-weight:600}}
#src{{position:absolute;left:0;right:0;bottom:46px;text-align:center;font-size:23px;line-height:36px;white-space:nowrap;color:#fff}}#src span{{display:inline-block;background:rgba(8,20,24,.6);padding:2px 16px;border-radius:8px}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="world" data-layout-ignore data-layout-allow-overflow><svg width="{M['W']}" height="{M['H']}" viewBox="0 0 {M['W']} {M['H']}"><defs><clipPath id="land"><path d="{LAND}" clip-rule="evenodd"/></clipPath>{''.join(clips)}</defs>
{img('base', b)}{img('detail', dt)}
<g clip-path="url(#land)">{img('red', dt)}<path d="{WATER}" fill="#8b86ad" opacity=".75"/>{''.join(f'<path d="{d_of(world(r["rings"]))}" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1"/>' for r in M['regions']) if REGIONS else ''}</g>
<path id="pulse" d="{d_of(CELLS[-1])}" clip-path="url(#land)" fill="#ff9d2e" opacity="0"/>
{''.join(svg)}<path d="{LAND}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="4"/><path d="{LAND}" fill="none" stroke="#fff" stroke-width="1.3"/></svg></div>
<div class="shade"></div><div id="title"><i>{esc(P['series'])}</i><h1>{esc(P['place'])}</h1><p>{esc(P.get('sub', ''))}</p></div>{CARD}{CNT}{CAP}
<div id="src" data-layout-ignore><span>{credit}</span><br><span>{esc(note)}</span></div>{AUDIO}
</div><script>
const D={json.dumps(data)},w=document.getElementById('world'),tl=gsap.timeline({{paused:true}});
const ease=gsap.parseEase('power2.inOut'),HB=D.box.map(b=>[document.getElementById('h-'+b[0]),...b.slice(1)]);
function cam(t){{let a=D.stops[0],r=[a[2],a[3],a[4]],since=0;
  for(const p of D.stops.slice(1)){{if(t<=p[0])break;const e=ease(p[1]>p[0]?Math.min(1,(t-p[0])/(p[1]-p[0])):1),s0=r[2],s1=p[4];
    let s=s0*Math.pow(s1/s0,e);const f=Math.abs(s1/s0-1)>.02?(1/s0-1/s)/(1/s0-1/s1):e;
    const x=r[0]+(p[2]-r[0])*f,y=r[1]+(p[3]-r[1])*f;if(s0>1.2&&s1>1.2)s*=1-.22*Math.sin(Math.PI*e);
    r=[x,y,s];since=p[1]}}
  const k=r[2]*(1+(r[2]<1?.004:.012)*Math.max(0,t-since));
  w.style.transform=`translate(${{540-r[0]*k}}px,${{900-r[1]*k}}px) scale(${{k}})`;
  // a label behind the counter or the caption, or cut by the screen edge, fades out, so no brand is half shown
  for(const [el,x,y,hw,hh] of HB){{const X=540+(x-r[0])*k,Y=900+(y-r[1])*k,gap=(a,b,c,d)=>Math.max(a-(X+hw*k),(X-hw*k)-c,b-(Y+hh*k),(Y-hh*k)-d);
    const g=Math.min(gap(320,300,760,388),gap(70,{CT},1010,{1880 if EN else 1600}),gap(60,1795,1020,1880),X-hw*k,1080-X-hw*k,Y-hh*k,1920-Y-hh*k);el.setAttribute('opacity',t>D.back+.2?1:Math.max(0,Math.min(1,g/12)).toFixed(3))}}}}
D.wide.forEach(([id,q,dx,dy,ox,oy])=>{{const at=D.back;tl.to('#l-'+id+' .tg',{{opacity:0,duration:.3}},at).fromTo('#l-'+id,{{x:0,y:0,scale:1,svgOrigin:ox+' '+oy}},{{x:dx,y:dy,scale:q,svgOrigin:ox+' '+oy,duration:.8,ease:'power2.inOut',immediateRender:false}},at+.1)}});
let now=0;const c={{get t(){{return now}},set t(v){{now=v;cam(v)}}}};cam(0);
tl.fromTo(c,{{t:0}},{{t:D.total,duration:D.total,ease:'none'}},0);
D.lit.forEach(([id,t],i)=>{{tl.to('#c-'+id,{{opacity:1,duration:.22,ease:'power1.out'}},t).to('#l-'+id,{{opacity:1,duration:.2}},t+.04)
  .to('#c-'+id+' .warm',{{opacity:0,duration:.45}},t+.2).to('#c-'+id+' .gold',{{opacity:0,duration:.45}},t+.25);
  if(i)tl.set('#n'+i,{{opacity:0}},t);tl.set('#n'+(i+1),{{opacity:1}},i?t:t+.1)}});
tl.to('#title',{{opacity:0,duration:.25}},Math.max(0,Math.min(D.lit[0][1]-.3,D.cards.length?D.cards[0][0]-.1:1e9)));
tl.to('.shade',{{opacity:0,duration:.3}},D.lit[0][1]-.3);
D.cards.forEach(([a,b],i)=>{{tl.to('#card'+i,{{opacity:1,duration:.2}},a+.1).to('#card'+i,{{opacity:0,duration:.2}},b-.2);
  const m=D.lit.filter(l=>l[1]<=a).length;if(m){{tl.set('#n'+m,{{opacity:0}},a);if(b<(D.lit[m]||[0,1e9])[1])tl.set('#n'+m,{{opacity:1}},b)}}}});
D.caps.forEach(([a,b],i)=>{{tl.set('#cap'+i,{{opacity:1}},a);if(b<D.total)tl.set('#cap'+i,{{opacity:0}},b)}});
if(D.finale)tl.to('#pulse',{{opacity:.8,duration:.12,repeat:3,yoyo:true}},D.lit[D.lit.length-1][1]-.5);
window.__timelines=window.__timelines||{{}};window.__timelines['main']=tl;
</script></body></html>''')
json.dump(LT, open('data/lit.json', 'w'))
print('index.html ·', n, 'items ·', TOTAL, 's ·', 'your voice' if VOICE else 'silent, estimated timing')
