"""Shared helpers for the two Singapore economy videos (layout copied from 2026-12-20-sg-da-jobs/build.py)."""
import json, os, re

_DA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "2026-12-20-sg-da-jobs", "build.py"), encoding="utf-8").read()
BASE_CSS = re.search(r'CSS = """(.*?)"""', _DA, re.S).group(1)
EXTRA_CSS = """
.cr{display:flex;align-items:center;gap:14px;background:#fff;border-radius:18px;padding:12px 22px;margin-bottom:12px;font-size:38px;font-weight:700}
.cr .n{width:48px;height:48px;border-radius:12px;background:#14213d;color:#fff;display:flex;align-items:center;justify-content:center;font-size:30px;flex:none}
.cr .nm{width:370px;flex:none;line-height:1.2}
.cr .bar{height:40px;border-radius:0 10px 10px 0;background:#cfc9bb;flex:none} .cr .bar.hot{background:#d1495b} .cr .bar.navy{background:#14213d}
.cr b{margin-left:auto;font-size:38px;white-space:nowrap}
.cr small{display:block;font-size:26px;color:#8a8577;font-weight:600}
.big{background:#14213d;color:#fff;border-radius:26px;padding:34px 44px;margin-bottom:26px}
.big span{font-size:40px;display:block;color:#cbd5e1} .big b{font-size:112px;color:#ffd166;letter-spacing:-1px;line-height:1.15}
.big small{font-size:34px;color:#cbd5e1;margin-left:14px;font-weight:600}
.pair{display:flex;gap:24px;margin-bottom:26px} .pair>div{flex:1;background:#fff;border-radius:24px;padding:28px 30px;text-align:center}
.pair span{display:block;font-size:34px;color:#4a5568} .pair b{font-size:84px;line-height:1.2;color:#14213d} .pair .hot b{color:#d1495b}
.pair small{display:block;font-size:30px;color:#8a8577;margin-top:6px}
.chg{display:flex;align-items:center;gap:16px;background:#fff;border-radius:20px;padding:16px 26px;margin-bottom:14px;font-size:42px;font-weight:700}
.chg .nm{flex:1} .chg .a{color:#8a8577} .chg .z{color:#14213d;font-size:50px} .chg .d{width:170px;text-align:right;font-size:40px} .chg .up{color:#2a9d8f} .chg .dn{color:#d1495b}
"""
CSS = BASE_CSS + EXTRA_CSS

def money(v): return "S$" + format(v, ",")

def crow(i, name, val, label, top, hot=False, sub=None, w=290, navy=False, nmw=370):
    cls = "hot" if hot else ("navy" if navy else "")
    nm = name + ('<small>%s</small>' % sub if sub else "")
    return ('<div class="cr pop"><span class="n">%s</span><div class="nm" style="width:%dpx">%s</div><div class="bar %s" style="width:%dpx"></div><b>%s</b></div>'
            % (i, nmw, nm, cls, max(8, round(val / top * w)), label))

def hbars(rows, top, hot=()):
    return "".join('<div class="co pop"><div class="cn">%s</div><div class="cs">%s</div><div class="pb %s" style="width:%dpx">%s</div></div>'
                   % (n, sub, "yes" if i in hot else "no", round(v / top * 880), lab) for i, (n, v, lab, sub) in enumerate(rows))

def bar2(a, b, pct):
    """a, b = (name, sub, value, label); b is the highlighted one."""
    hi = max(a[2], b[2])
    out = ""
    for (n, s, v, lab), cls in ((a, "no"), (b, "yes")):
        out += '<div class="co pop"><div class="cn">%s</div><div class="cs">%s</div><div class="pb %s" style="width:%dpx">%s</div></div>' % (n, s, cls, round(v / hi * 880), lab)
    return out + '<div class="x3 pop">%s</div>' % pct

def card(t, p, red=False):
    return '<div class="card pop"%s><b>%s</b><p>%s</p></div>' % (' style="border-left-color:#d1495b"' if red else "", t, p)

def chg(name, a, z, d, up=True):
    return '<div class="chg pop"><span class="nm">%s</span><span class="a">%s</span><span>→</span><span class="z">%s</span><span class="d %s">%s</span></div>' % (name, a, z, "up" if up else "dn", d)

def build(S, scene, folder, label):
    """S = [(chunks, {"kind":..}), ...]; chunk = 'shown|spoken' or 'text'. Writes script.json, index.html, review/review.html."""
    os.chdir(folder); os.makedirs("review", exist_ok=True)
    segs = []
    for chunks, meta in S:
        pairs = [c.split("|", 1) if "|" in c else [c, c] for c in chunks]
        segs.append((pairs, meta))
    json.dump([{"say": "".join(p[1] for p in pairs)} for pairs, _ in segs], open("script.json", "w"), ensure_ascii=False, indent=1)
    caps, c, first = [], 0, []
    for pairs, _ in segs:
        first.append(c)
        for shown, said in pairs:
            caps.append('<div class="cap" id="c%d"%s>%s</div>' % (c, ' data-say="%s"' % said if said != shown else "", shown.rstrip("，。")))
            c += 1
    scenes = "\n".join(scene(i, m["kind"]) for i, (_, m) in enumerate(segs))
    total = json.load(open("timing.json"))["total"] if os.path.exists("timing.json") else 120
    audio_src = "assets/mix.wav" if os.path.exists("assets/mix.wav") else "assets/vo.wav"
    audio = ('<audio id="vo" src="%s" data-start="0" data-duration="%s" data-track-index="5"></audio>' % (audio_src, total)
             if os.path.exists("assets/vo.wav") else "")
    html = """<!doctype html><html lang="zh" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>%s</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="%s" data-width="1080" data-height="1920">
%s
%s
%s
</div><script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
// voice-video:sync:begin
// voice-video:sync:end
window.__timelines["main"] = tl;
</script></body></html>""" % (CSS, total, scenes, "\n".join(caps), audio)
    open("index.html", "w", encoding="utf-8").write(html)
    review = """<!doctype html><html lang="zh"><head><meta charset="UTF-8"><style>%s
.scene.show{opacity:1} .cap.show{visibility:visible}</style></head><body><div id="root">%s
%s</div><script>
const n=+(new URLSearchParams(location.search).get('s')||0), fc=%s;
document.getElementById('sc'+n).classList.add('show'); document.getElementById('c'+fc[n]).classList.add('show');
</script></body></html>""" % (CSS, scenes, "\n".join(caps), json.dumps(first))
    open("review/review.html", "w", encoding="utf-8").write(review)
    print(label, "scenes %d · captions %d · %d chars" % (len(segs), c, sum(len(p[1]) for pairs, _ in segs for p in pairs)))
