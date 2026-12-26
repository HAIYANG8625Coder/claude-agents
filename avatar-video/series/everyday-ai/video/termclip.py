"""Terminal recording (rec.py: one JSON line per screen change) -> readable mp4 clips.
python3 termclip.py <recordings folder> <clips.json> <out folder> [--stills]
clips.json: {name: {"src": "take", "rows": [first, last], "cols": 88, "parts": [[from, to, seconds shown]], "mark": [[text, second]]}}
Every screen is drawn from the recorded text and colours; only speed, crop and the yellow marker are added; HIDE drops notices that are not part of the conversation."""
import gzip, html, json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
REC, CJ, OUT = sys.argv[1:4]; STILL = "--stills" in sys.argv; COLS, CW, RH = 88, 20, 46
PAD, FG, BG = 14, "#eceae4", "#1f1e1c"
BASE = ["#3a3835","#f0776c","#7fc98b","#e8c15a","#82aaf0","#c39bf0","#6fc7d1","#d8d5cc","#8f8b82","#ff8f85","#98dba2","#f5d57a","#9fc0ff","#d5b5ff","#8fdde5","#ffffff"]
def c256(n):
    if n < 16: return BASE[n]
    if n > 231: v = 8 + (n - 232) * 10; return f"rgb({v},{v},{v})"
    n -= 16; f = lambda x: 0 if x == 0 else 55 + 40 * x; return f"rgb({f(n // 36)},{f(n // 6 % 6)},{f(n % 6)})"
HIDE = ("tmux focus-events", "You've got mail", "/snow to turn off")
def width(ch): return 0 if unicodedata.combining(ch) or ch in "\u200b\ufe0f\ufe0e" else 2 if unicodedata.east_asian_width(ch) in "WF" else 1
def row_html(line, y, mark, st):
    line = re.sub(r"\x1b\][^\x1b\x07]*(\x1b\\|\x07)", "", line)      # links
    col = 0; o = []; plain = ""
    for m in re.finditer(r"\x1b\[([0-9;:]*)m|([^\x1b])", line):
        if m[2] is None:
            p = [int(x or 0) for x in re.split("[;:]", m[1])] or [0]; i = 0
            while i < len(p):
                a = p[i]
                if a == 0: st.clear()
                elif a in (1, 2, 3, 4, 7): st[a] = 1
                elif a == 22: st.pop(1, 0); st.pop(2, 0)
                elif a in (23, 24, 27): st.pop(a - 20, 0)
                elif a in (38, 48):
                    if p[i + 1] == 5: st[a] = c256(p[i + 2]); i += 2
                    else: st[a] = "rgb(%d,%d,%d)" % tuple(p[i + 2:i + 5]); i += 4
                elif a in (39, 49): st.pop(a - 1, 0)
                elif 30 <= a <= 37 or 90 <= a <= 97: st[38] = BASE[a - 30 if a < 40 else a - 82]
                elif 40 <= a <= 47: st[48] = BASE[a - 40]
                i += 1
            continue
        ch = m[2]; w = width(ch); plain += ch
        if not w: continue
        fg, bg = st.get(38, FG), st.get(48)
        if 7 in st: fg, bg = bg or BG, fg
        s = f"left:{col * CW}px;width:{w * CW}px;color:{fg};" + (f"background:{bg};" if bg else "") + ("font-weight:700;" if 1 in st else "") + ("opacity:.6;" if 2 in st else "")
        k = ' class="b"' if 0x2190 <= ord(ch) <= 0x27bf or ch in "⏸⎿" else ""
        if ch != " " or bg: o.append(f'<s{k} style="{s}">{html.escape(ch)}</s>')
        col += w
    if any(t in plain for t in HIDE): return ""
    hit = any(t in plain for t in mark)
    return f'<div class="r{" m" if hit else ""}" style="top:{y}px">{"".join(o)}</div>'
CSS = f"*{{margin:0;box-sizing:border-box}}body{{background:{BG};position:relative;overflow:hidden;font:500 38px/{RH}px 'Noto Sans Mono CJK SC','PingFang SC',monospace}}.r{{position:absolute;left:0;width:{COLS * CW}px;height:{RH}px}}.r s{{position:absolute;top:0;height:{RH}px;text-decoration:none;white-space:pre;text-align:center}}.m{{background:rgba(255,212,92,.36)}}.b{{font-family:'DejaVu Sans Mono',monospace;font-size:34px}}.cur{{position:absolute;width:{CW}px;height:{RH - 6}px;background:{FG};opacity:.6}}"
def page(rec, rows, marks, cols):
    a, b = rows; L = rec["s"].split("\n"); st = {}      # colours carry over from one row to the next
    body = "".join(h for i, h in enumerate([row_html(L[i] if i < len(L) else "", (i - a) * RH + PAD, marks, st) for i in range(b + 1)]) if i >= a)
    x, y, f = (rec["c"].split(",") + ["0"])[:3]
    if f == "1" and a <= int(y) <= b: body += f'<div class="cur" style="left:{int(x) * CW}px;top:{(int(y) - a) * RH + 3 + PAD}px"></div>'
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body style="width:{cols * CW}px;height:{(b - a + 1) * RH + 2 * PAD}px">{body}</body>'
SPEC = json.load(open(CJ)); os.makedirs(OUT, exist_ok=True); T = os.path.join(OUT, "tmp"); os.makedirs(T, exist_ok=True); jobs, lists = {}, {}
for name, c in SPEC.items():
    R = [json.loads(l) for l in gzip.open(f"{REC}/{c['src']}.jsonl.gz", "rt")]; seq = []; t = 0
    for a, b, d in c["parts"]:
        k0 = max((i for i, r in enumerate(R) if r["t"] <= a), default=0); ks = [k0] + [i for i, r in enumerate(R) if a < r["t"] <= b]; sc = d / max(b - a, .001)
        for j, k in enumerate(ks):
            s = 0 if j == 0 else (R[k]["t"] - a) * sc; e = (R[ks[j + 1]]["t"] - a) * sc if j + 1 < len(ks) else d; seq.append((k, t + s, t + e))
        t += d
    L = []
    for k, s, e in seq:                      # split where a marker starts
        cuts = [s] + sorted(x for _, x in c.get("mark", []) if s < x < e) + [e]
        for u, v in zip(cuts, cuts[1:]):
            if v - u < .001: continue
            on = tuple(m for m, x in c.get("mark", []) if x <= u + 1e-6); f = f"{name}-{k}-{len(on)}.png"; jobs[f] = (R[k], c["rows"], on, c.get("cols", COLS)); L.append((f, v - u))
    lists[name] = L
if STILL: jobs = {L[-1][0]: jobs[L[-1][0]] for L in lists.values()}
json.dump([[f, page(*j), j[3] * CW, (j[1][1] - j[1][0] + 1) * RH + 2 * PAD] for f, j in jobs.items()], open(f"{T}/jobs.json", "w"))
open(f"{T}/shot.cjs", "w").write("""const{chromium}=require('playwright'),fs=require('fs');(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]+'/jobs.json'));const b=await chromium.launch();let i=0;
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage();while(i<J.length){const[f,h,w,t]=J[i++];await p.setViewportSize({width:w,height:t});await p.setContent(h);await p.screenshot({path:process.argv[2]+'/'+f})}}));await b.close()})()""")
subprocess.run(["node", f"{T}/shot.cjs", T], check=True); print(len(jobs), "screens")
if STILL: sys.exit()
def mk(name):
    L = lists[name]; open(f"{T}/{name}.txt", "w").write("ffconcat version 1.0\n" + "".join(f"file {f}\nduration {d:.4f}\n" for f, d in L) + f"file {L[-1][0]}\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{T}/{name}.txt", "-vf", "fps=30,tpad=stop_mode=clone:stop_duration=20,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-tune", "stillimage", "-g", "30", "-an", f"{OUT}/{name}.mp4"], check=True)
    return f"{name} {sum(d for _, d in L):.1f}s"
with ThreadPoolExecutor(3) as ex: print(*ex.map(mk, lists), sep="\n")
