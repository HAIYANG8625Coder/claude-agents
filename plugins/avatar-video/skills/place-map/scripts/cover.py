#!/usr/bin/env python3
"""Covers from the finished map (run after build.py): cover/xhs-3x4.png and cover/shorts-9x16.png.
   Text comes from "cover" in place.json: {"pill": "...", "title": "line one|*yellow* line two", "foot": "..."}"""
import html, json, os, re, subprocess, sys, tempfile
P = json.load(open('place.json', encoding='utf-8')); C = P.get('cover') or sys.exit('STOP: add "cover" to place.json')
h = open('index.html', encoding='utf-8').read(); css = re.search(r'<style>(.*?)</style>', h, re.S)[1]; svg = re.search(r'<svg width.*?</svg>', h, re.S)[0]
D = json.loads(re.search(r'const D=(\{.*?\}),w=', h, re.S)[1]); s = D['stops'][-1]; src = re.search(r'<div id="src"[^>]*><span>(.*?)</span>', h)[1]
for i, q, dx, dy, ox, oy in D['wide']:
    svg = svg.replace(f'<g id="l-{i}" class="logo">', f'<g id="l-{i}" class="logo" transform="translate({dx} {dy}) translate({ox} {oy}) scale({q}) translate({-ox} {-oy})">')
rich = lambda t: re.sub(r'\*(.+?)\*', r'<b>\1</b>', html.escape(t, quote=False)).replace('|', '<br>')
nums = [float(v) for v in re.findall(r'[-\d.]+', re.search(r'<clipPath id="land"><path d="([^"]*)"', svg)[1])]; mh = max(nums[1::2]) - min(nums[1::2])   # map height
CH = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'); os.makedirs('cover', exist_ok=True)
longest = max(sum(1 if ord(ch) > 0x2e7f or ch == '%' else .66 if ch.isdigit() else .58 for ch in l.replace('*', '')) for l in C['title'].split('|')); fs = int(min(150, 980 / longest)); lines = C['title'].count('|') + 1
for name, H, top, floor in (('xhs-3x4', 1440, 70, 1310), ('shorts-9x16', 1920, 250, 1560)):
    a = top + 74 + 26 + lines * fs * 1.23 + 30; k = min(s[4], (floor - a) / mh); half = mh * k / 2; my = (a + floor) / 2; page = f'''<!doctype html><meta charset="utf-8"><style>{css}
    body{{margin:0;width:1080px;height:{H}px;overflow:hidden;position:relative;background:#12323b;font-family:"PingFang SC"}}
    .cell,.logo{{opacity:1!important}}.warm,.gold,.tg{{display:none}}#world{{transform:translate({540 - s[2] * k}px,{my - s[3] * k}px) scale({k})}}
    .sh{{position:absolute;left:0;right:0;top:0;height:{a + 60}px;background:linear-gradient(rgba(5,16,20,.88) 60%,rgba(5,16,20,0))}}
    .t{{position:absolute;left:0;right:0;top:{top}px;text-align:center;color:#fff}}.t i{{display:inline-block;font-style:normal;font-size:42px;font-weight:600;line-height:74px;padding:0 34px;border-radius:37px;background:#ffd84a;color:#17130c}}
    .t h1{{margin-top:26px;font-size:{fs}px;line-height:1.23;font-weight:800;letter-spacing:2px;white-space:nowrap}}.t h1 b{{color:#ffd84a;font-weight:800}}
    .f{{position:absolute;left:0;right:0;top:{min(floor, my + half + 10)}px;text-align:center;color:#fff;font-size:52px;line-height:70px;font-weight:700;text-shadow:0 0 14px #000,0 0 14px #000}}
    .c{{position:absolute;left:0;right:0;bottom:12px;text-align:center;color:#dfe9ea;font-size:20px;font-weight:500;text-shadow:0 0 6px #000}}</style><body><div id="world">{svg}</div><div class="sh"></div>
    <div class="t"><i>{rich(C.get('pill') or P['series'])}</i><h1>{rich(C['title'])}</h1></div><div class="f">{rich(C.get('foot', ''))}</div><div class="c">{'' if P.get('areas') == 'regions' else ('Areas are illustrative · ' if P.get('lang') == 'en' else '分区仅为示意 · ')}{src}</div>'''
    open('_cover.html', 'w', encoding='utf-8').write(page)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CH, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--user-data-dir=' + prof, '--allow-file-access-from-files', f'--window-size=1080,{H}', f'--screenshot={os.getcwd()}/cover/{name}.png', 'file://' + os.getcwd() + '/_cover.html'], stderr=subprocess.DEVNULL, check=True)
    print(f'cover/{name}.png')
os.remove('_cover.html')
