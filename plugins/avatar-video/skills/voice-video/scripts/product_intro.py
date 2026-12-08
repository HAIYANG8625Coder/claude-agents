"""Build a product-intro video (style preset J, after 小西设计所) from three small files in the video folder.

Inputs in <video folder> (how-to: ../references/product-intro.md, worked example: avatar-video/brand/product-intro/muse/):
  intro.json   {"pill": "Meta Muse 是什么？",
                "scenes": [{"lines": ["spoken line", ...], "bg": "#ffe3ec,#fff5e1" (optional),
                            "clip": "assets/hook.mp4" (optional)}, ...]}
               One scene per entry; its lines are spoken in one go (one script.json sentence).
               "clip": a 1080x1920 screen recording of the real product (record_page.mjs) that fills the whole
               frame for that scene, muted; the captions move to a dark band at the bottom and turn white while
               it plays. Leave that scene's div in scenes.html empty.
  scenes.html  the scene cards, <div class="scene" id="sc0"> ... in order, using the kit classes in the template.
               A sequence diagram arrow is a macro: {{arrow q1 0 1 205 "① 找出不用的订阅"}} (lanes 0-3, y in px,
               optional classes after the label: hot, dash).
  beats.js     hand-made tweens timed on spoken words: pop("#id", W("phrase")), show(...), sq("#q1", "phrase"),
               stamp("#id", W(...)), fill("#bar", W(...), 1.4). TOTAL is the video length.

Writes script.json and index.html. Then always run sync.py (it fills in the scene and caption timing):
  python3 -I product_intro.py <folder> [--placeholder]
  python3 -I sync.py <folder> [--dir .voice-fake] --karaoke --push --cut
--placeholder also writes a fake take (.voice-fake/words.json, timing.json: 0.2 s per Chinese character) so the
cards can be previewed and approved before any voice is recorded. After the real take (build_vo.py), run this
script again without --placeholder (it reads the real length from timing.json), then sync.py.
"""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1]
placeholder = "--placeholder" in sys.argv
cfg = json.load(open(os.path.join(D, "intro.json")))
scenes_html = open(os.path.join(D, "scenes.html")).read()
beats = open(os.path.join(D, "beats.js")).read() if os.path.exists(os.path.join(D, "beats.js")) else ""

PALETTE = ["#ffe3ec,#fff5e1", "#e3ecff,#f3e8ff", "#e8f7ff,#eef0ff", "#efe6ff,#ffe6f4", "#eceff3,#dfe3ea",
           "#e3f9ec,#f1ffe6", "#e6efff,#f0e9ff", "#fff8e1,#ffeef0", "#fff0e6,#fff8ec", "#e6f6ff,#eaf0ff",
           "#ffe9e9,#fff6f0", "#f3f3f3,#ffeaea", "#e6fff3,#eef7ff", "#ede7ff,#ffe7f3"]

script = [{"say": "".join(s["lines"])} for s in cfg["scenes"]]
json.dump(script, open(os.path.join(D, "script.json"), "w"), ensure_ascii=False, indent=1)

# captions: one per clause, exactly as spoken (add data-say by hand in scenes.html only if you change a caption)
caps = [c.strip() for s in script for c in re.split(r"[，。？：、！；]", s["say"]) if c.strip()]
cap_html = "\n".join('        <div class="cap" id="c%d">%s</div>' % (i, c) for i, c in enumerate(caps))

# placeholder take, so the cards can be previewed before the voice
tj = os.path.join(D, "timing.json")
if placeholder:
    words, t, lines = [], 0.3, []
    for i, s in enumerate(script):
        st = None
        for tok in re.findall(r"[A-Za-z0-9]+|[一-鿿]|[，。？：、！；]", s["say"]):
            if tok in "，、：；":
                t += 0.15; continue
            if tok in "。？！":
                t += 0.4; continue
            d = 0.35 if tok.isascii() else 0.2
            if st is None: st = t
            words.append({"text": tok, "start_time": round(t, 3), "end_time": round(t + d, 3)})
            t += d
        lines.append({"i": i, "start": st, "end": words[-1]["end_time"], "text": s["say"]})
    os.makedirs(os.path.join(D, ".voice-fake"), exist_ok=True)
    json.dump(words, open(os.path.join(D, ".voice-fake", "words.json"), "w"), ensure_ascii=False)
    json.dump({"total": round(t + 0.9, 3), "take_dir": ".voice-fake", "lines": lines}, open(tj, "w"), ensure_ascii=False, indent=1)
if not os.path.exists(tj):
    sys.exit("no timing.json: run with --placeholder for a preview, or record the take and run build_vo.py first")
timing = json.load(open(tj))
if len(timing["lines"]) != len(script):
    sys.exit("timing.json has %d lines but intro.json has %d scenes: re-run with --placeholder or record a new take"
             % (len(timing["lines"]), len(script)))
total = timing["total"]

# sequence-diagram arrows: {{arrow id fromLane toLane y "label" [hot] [dash]}}
LX = [125, 375, 625, 875]
def arrow(m):
    aid, a, b, y, label, cls = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), (m.group(6) or "").strip()
    x1, x2 = LX[a], LX[b]
    left, w, d = min(x1, x2) + 16, abs(x2 - x1) - 32, "r" if x2 > x1 else "l"
    return ('<div class="hid sq" id="%s"><div class="arr %s %s" style="left:%dpx;top:%dpx;width:%dpx"></div>'
            '<div class="al %s" style="left:%dpx;top:%dpx">%s</div></div>') % (aid, d, cls, left, y, w, cls, (x1 + x2) / 2 - 250, y - 50, label)
scenes_html = re.sub(r'\{\{arrow (\S+) (\d) (\d) (\d+) "([^"]*)"((?: \w+)*)\}\}', arrow, scenes_html)

# one background per scene (preset rule: the colour changes on every scene)
n = len(cfg["scenes"])
for i in range(n):
    bg = cfg["scenes"][i].get("bg") or PALETTE[i % len(PALETTE)]
    scenes_html, k = re.subn(r'<div class="scene" id="sc%d"' % i,
                             '<div class="scene" id="sc%d" style="--sbg:linear-gradient(160deg,%s)"' % (i, bg), scenes_html)
    if k != 1:
        sys.exit("scenes.html needs exactly one <div class=\"scene\" id=\"sc%d\"> (found %d)" % (i, k))

# full-screen product clips: a muted 1080x1920 video over the stage for the whole scene, a dark band at the
# bottom, and white captions in that band while it plays (times from timing.json, so re-run after the real take)
clips_html, clip_js = "", []
for i, sc in enumerate(cfg["scenes"]):
    if not sc.get("clip"):
        continue
    if not os.path.exists(os.path.join(D, sc["clip"])):
        sys.exit("scene %d: clip %s not found (record it with record_page.mjs)" % (i, sc["clip"]))
    a = 0.0 if i == 0 else round(timing["lines"][i]["start"] - 0.05, 3)
    b = round(timing["lines"][i + 1]["start"] - 0.05, 3) if i + 1 < n else total
    clips_html += ('      <video id="clip%d" class="clip" src="%s" muted playsinline data-start="%s" data-duration="%s" '
                   'data-track-index="%d" style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;'
                   'background:#0e131a"></video>\n' % (i, sc["clip"], a, round(b - a, 3), 10 + i))
    clips_html += ('      <div id="clipband%d" class="clip" data-start="%s" data-duration="%s" data-track-index="%d" '
                   'style="position:absolute;left:0;right:0;bottom:0;height:420px;'
                   'background:linear-gradient(180deg,rgba(8,10,20,0),rgba(8,10,20,.82) 45%%,rgba(8,10,20,.9))"></div>\n'
                   % (i, a, round(b - a, 3), 40 + i))
    clip_js.append('      capsOn(%s); capsOff(%s);' % (a, b))
if clip_js:
    beats = ('      // full-screen clips (intro.json "clip"): captions sit in the dark band and turn white\n'
             '      const capsOn = (t) => { tl.set("#caps", { top: 1650 }, t); tl.set(".cap", { color: "#fff", textShadow: "0 4px 18px rgba(0,0,0,.6)" }, t); };\n'
             '      const capsOff = (t) => { tl.set("#caps", { top: 1150 }, t); tl.set(".cap", { color: "#16161d", textShadow: "none" }, t); };\n'
             + "\n".join(clip_js) + "\n" + beats)

audio = "assets/mix.wav" if os.path.exists(os.path.join(D, "assets", "mix.wav")) else "assets/vo.wav"
html = open(os.path.join(here, "product_intro_template.html")).read()
for k, v in {"{{TOTAL}}": str(total), "{{PILL}}": cfg["pill"], "{{SCENES}}": scenes_html, "{{CAPS}}": cap_html,
             "{{BEATS}}": beats, "{{AUDIO}}": audio, "{{CLIPS}}": clips_html, "{{BG0}}": cfg["scenes"][0].get("bg") or PALETTE[0]}.items():
    html = html.replace(k, v)
open(os.path.join(D, "index.html"), "w").write(html)
print("scenes %d · captions %d · length %.1f s%s · audio %s%s" % (n, len(caps), total, " (placeholder)" if placeholder else "", audio,
      " · full-screen clips in scenes " + ", ".join(str(i) for i, sc in enumerate(cfg["scenes"]) if sc.get("clip")) if clip_js else ""))
