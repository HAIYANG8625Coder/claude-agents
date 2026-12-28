"""Build an animated science explainer (style preset K, 科普动画, 16:9) from three small files in the video folder.

Inputs in <video folder> (how-to: ../SKILL.md and ../references/build.md, rules: avatar-video/brand/SCIENCE-ANIMATION-PLAYBOOK.md):
  anim.json    {"series": "一分钟科普", "voice": false,
                "scenes": [{"lines": ["subtitle line", ...], "sfx": "whoosh" (optional), "hold": 1.0 (optional)}, ...]}
               One scene per entry. Each line becomes one or more subtitles (split at ，。？！：；).
               "voice": false = no narration: music + subtitles at a reading pace (the default for this preset).
               "voice": true  = Michael's cloned voice reads the lines (record the take as in SKILL.md steps 2-3).
               "hold" adds seconds at the end of a scene for the picture to play out (with a voice, as silence
               inserted into assets/vo.wav after the scene's last word; the untouched take stays in vo.unheld.wav).
  scenes.html  one <div class="scene" id="scN"> per scene, in order, using the kit classes in the template.
               Mark the keyword of a subtitle in anim.json with 【】: "海底，躺着一根【光缆】" (shown orange).
  beats.js     the motion, timed on subtitle words: pop("#id", W("phrase")), show, hide, draw("#path", t, d),
               count("#n", to, t, d), cam("#world", t, d, {scale: 3}), spin("#m i", t, d); B(t) snaps t to the
               nearest music beat (within 0.18 s), e.g. pop("#x", B(W("phrase"))).
  anim.json extras: "fly": true (wrap each scene's content in <div class="cam">: the camera flies scene to scene),
               "music": [...] and "hits" (see product_intro_mix.py), 〔shown|spoken〕 for numbers the voice reads.

  python3 -I science_anim.py <folder> [--upto N]
  python3 -I sync.py <folder> --push
--upto N builds only the first N scenes: the 样片 (sample) Michael approves before the full video.
Without a voice, this script writes the reading-pace take (.voice-silent) and timing.json itself, so the video is
ready to sync and render. With "voice": true, run it with --placeholder for a preview, then after build_vo.py again
without it (it reads the real timing.json).
"""
import json, os, random, re, sys

here = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1]
upto = int(sys.argv[sys.argv.index("--upto") + 1]) if "--upto" in sys.argv else None
cfg = json.load(open(os.path.join(D, "anim.json")))
scenes = cfg["scenes"][:upto] if upto else cfg["scenes"]
voice = cfg.get("voice", False)
fake = (not voice) or "--placeholder" in sys.argv
scenes_html = open(os.path.join(D, "scenes.html")).read()
beats = open(os.path.join(D, "beats.js")).read() if os.path.exists(os.path.join(D, "beats.js")) else ""

KEY = re.compile(r"【(.*?)】")
SAY = re.compile(r"〔(.*?)\|(.*?)〕")  # 〔shown|spoken〕: "〔1945|一九四五〕年" shows 1945, the voice reads 一九四五
plain = lambda s: SAY.sub(r"\2", KEY.sub(r"\1", s))
script = [{"say": plain("".join(s["lines"]))} for s in scenes]
json.dump(script, open(os.path.join(D, "script.json"), "w"), ensure_ascii=False, indent=1)

# subtitles: one per clause, keyword in orange
caps = [c.strip() for s in scenes for c in re.split(r"[，。？：！；]", "".join(s["lines"])) if c.strip()]
def cap(i, c):
    shown = SAY.sub(r"\1", KEY.sub(r"<b>\1</b>", c))
    say = (' data-say="%s"' % plain(c)) if SAY.search(c) else ""
    return '        <div class="cap" id="c%d"%s>%s</div>' % (i, say, shown)
cap_html = "\n".join(cap(i, c) for i, c in enumerate(caps))

# no voice: a reading-pace "take", so sync.py times the subtitles and scenes exactly as for a voice
tj = os.path.join(D, "timing.json")
if fake:
    tdir = ".voice-silent" if not voice else ".voice-fake"
    words, t, lines = [], 0.5, []
    for i, (s, sc) in enumerate(zip(script, scenes)):
        if i: t += 0.35  # a breath between scenes, so a new picture shows before its first subtitle
        st, cst, n = None, None, 0
        for tok in re.findall(r"[A-Za-z0-9.]+|[一-鿿]|[，。？：、！；]", s["say"]):
            if tok in "，、：；。？！" and voice:  # a placeholder voice: about Michael's pace at 0.92
                t += 0.2 if tok in "，、：；" else 0.45
                cst, n = None, 0
                continue
            if tok in "，、：；。？！":  # each subtitle stays up long enough to read: 0.6 s + 0.2 s a character
                t = max(t + (0.3 if tok in "，、：；" else 0.6), (cst or t) + 0.6 + 0.2 * n)
                if words and n: words[-1]["end_time"] = round(t - 0.3, 3)  # sync.py keeps the last subtitle of a scene up until here
                cst, n = None, 0
                continue
            d = (0.3 if tok.isascii() else 0.19) if not voice else (0.35 if tok.isascii() else 0.25)
            if st is None: st = t
            if cst is None: cst = t
            n += len(tok) if tok.isascii() else 1
            words.append({"text": tok, "start_time": round(t, 3), "end_time": round(t + d, 3)})
            t += d
        t += float(sc.get("hold", 0))
        lines.append({"i": i, "start": st, "end": words[-1]["end_time"], "text": s["say"]})
    os.makedirs(os.path.join(D, tdir), exist_ok=True)
    json.dump(words, open(os.path.join(D, tdir, "words.json"), "w"), ensure_ascii=False)
    json.dump({"total": round(t + 1.5, 3), "take_dir": tdir, "lines": lines}, open(tj, "w"), ensure_ascii=False, indent=1)
if not os.path.exists(tj):
    sys.exit("no timing.json: record the take and run build_vo.py first, or run with --placeholder")
if voice and not fake and any(sc.get("hold") for sc in scenes):
    # "hold" on a voiced video: insert that much silence after the scene's last word, so the picture (and the music)
    # can play out before the next line. Works from the untouched build_vo.py output, so it can run any number of times.
    import wave
    vo, vo0, tj0 = (os.path.join(D, "assets", "vo.wav"), os.path.join(D, "assets", "vo.unheld.wav"), os.path.join(D, "timing.unheld.json"))
    t0 = json.load(open(tj))
    if t0.get("held"):
        if not os.path.exists(vo0): sys.exit("timing.json is held but assets/vo.unheld.wav is missing: run build_vo.py again")
        t0 = json.load(open(tj0))
    else:
        os.replace(vo, vo0); json.dump(t0, open(tj0, "w"), ensure_ascii=False, indent=1)
    src = os.path.join(D, t0["take_dir"]); wf = os.path.join(src, "words.aligned.json")
    words0 = json.load(open(wf if os.path.exists(wf) else os.path.join(src, "words.json")))
    w = wave.open(vo0); prm = w.getparams(); data = w.readframes(prm.nframes); w.close()
    fr, bpf = prm.framerate, prm.sampwidth * prm.nchannels
    cuts = []  # (time in the unheld take, seconds of silence)
    for i, sc in enumerate(scenes[:len(t0["lines"])]):
        h = float(sc.get("hold", 0))
        if h <= 0: continue
        at = t0["lines"][i]["end"] + 0.15 if i + 1 < len(t0["lines"]) else t0["total"]
        cuts.append((at, h))
    out, last = b"", 0
    for at, h in cuts:
        k = min(len(data), int(at * fr) * bpf); out += data[last:k] + b"\0" * (int(h * fr) * bpf); last = k
    out += data[last:]
    w = wave.open(vo, "wb"); w.setparams(prm); w.writeframes(out); w.close()
    shift = lambda t: t + sum(h for at, h in cuts if t >= at)
    held = os.path.join(D, ".voice-held"); os.makedirs(held, exist_ok=True)
    # the scene's last subtitle stays up through its pause: stretch its last word to the end of the silence
    extra = [0.0] * len(words0)  # the word closest to each held line's end gets the pause added to its end
    for i, sc in enumerate(scenes[:len(t0["lines"])]):
        h = float(sc.get("hold", 0))
        if h > 0:
            j = min(range(len(words0)), key=lambda k: abs(words0[k]["end_time"] - t0["lines"][i]["end"]))
            extra[j] = h
    json.dump([dict(x, start_time=round(shift(x["start_time"]), 3), end_time=round(shift(x["end_time"]) + extra[k], 3)) for k, x in enumerate(words0)],
              open(os.path.join(held, "words.json"), "w"), ensure_ascii=False)
    t1 = dict(t0, take_dir=".voice-held", held=True, total=round(t0["total"] + sum(h for _, h in cuts), 3),
              lines=[dict(l, start=round(shift(l["start"]), 3), end=round(shift(l["end"]), 3)) for l in t0["lines"]])
    json.dump(t1, open(tj, "w"), ensure_ascii=False, indent=1)
    print("holds: %d pauses, +%.1f s" % (len(cuts), sum(h for _, h in cuts)))
timing = json.load(open(tj))
if len(timing["lines"]) != len(script):
    sys.exit("timing.json has %d lines but anim.json has %d scenes: re-run (with --placeholder) or record a new take"
             % (len(timing["lines"]), len(script)))
total = timing["total"]

ids = re.findall(r'\bid="([^"]+)"', scenes_html)
dupes = sorted({x for x in ids if ids.count(x) > 1})
if dupes:  # GSAP selects every match: a molecule "#w7" once rotated a wave path "#w7" in another scene
    sys.exit("scenes.html has duplicate ids: %s (give each scene's elements their own prefix)" % ", ".join(dupes))
for i in range(len(scenes)):
    if len(re.findall(r'<div class="scene[^"]*" id="sc%d"' % i, scenes_html)) != 1:
        sys.exit("scenes.html needs exactly one <div class=\"scene\" id=\"sc%d\">" % i)
if upto:  # drop the scenes past the sample
    parts = re.split(r'(?=\n[ \t]*<div class="scene[^"]*" id="sc\d+")', scenes_html)
    scenes_html = "".join(p for p in parts if not (re.search(r'id="sc(\d+)"', p) and int(re.search(r'id="sc(\d+)"', p).group(1)) >= upto))
    # beats for later scenes would ask for words that are not said yet: keep beats up to the "// scN" marker
    m = re.search(r"^\s*//\s*sc%d\b" % upto, beats, re.M)
    if m: beats = beats[:m.start()]

# a fixed starfield (seeded, so every render is the same)
rnd = random.Random(7)
stars = "".join('<i style="left:%.1f%%;top:%.1f%%;width:%dpx;height:%dpx;opacity:%.2f"></i>' % (
    rnd.uniform(0, 100), rnd.uniform(0, 100), s, s, rnd.uniform(0.25, 0.9)) for s in [rnd.choice([2, 2, 2, 3, 4]) for _ in range(140)])

# the music's beat grid (written by product_intro_mix.py): B(t) in beats.js snaps a moment to the nearest beat
bj = os.path.join(D, "assets", "beats.json")
beat_list = json.load(open(bj)) if os.path.exists(bj) else []
def snap(t, w=0.18):
    b = min(beat_list, key=lambda x: abs(x - t)) if beat_list else t
    return b if abs(b - t) <= w else t
# "fly": true = the camera flies through: each scene's .cam wrapper zooms past, the next one comes in from far away
fly = ""
if cfg.get("fly"):
    L = []
    starts = [l["start"] for l in timing["lines"]]
    for i in range(1, len(scenes)):
        t = snap(starts[i] - 0.1)
        L.append('tl.to("#sc%d > .cam", { scale: 1.7, opacity: 0, duration: 0.45, ease: "power2.in" }, %.3f);' % (i - 1, t - 0.4))
        L.append('tl.fromTo("#sc%d > .cam", { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.75, ease: "power3.out", immediateRender: false }, %.3f);' % (i, t))
    fly = "\n".join("      " + x for x in L)
audio = next((a for a in ("assets/mix.wav", "assets/vo.wav") if os.path.exists(os.path.join(D, a))), "")  # none yet: a silent preview
audio_tag = ('<audio id="vo" class="clip" src="%s" data-start="0" data-duration="%s" data-track-index="6"></audio>' % (audio, total)) if audio else ""
html = open(os.path.join(here, "science_anim_template.html")).read()
for k, v in {"{{TOTAL}}": str(total), "{{SERIES}}": cfg.get("series", ""), "{{SCENES}}": scenes_html, "{{CAPS}}": cap_html,
             "{{BEATS}}": beats + ("\n      // ---- fly-through camera (science_anim.py, \"fly\": true)\n" + fly if fly else ""),
             "{{BEATLIST}}": json.dumps([round(b, 3) for b in beat_list]), "{{AUDIO}}": audio_tag, "{{STARS}}": stars}.items():
    html = html.replace(k, v)
# "size": [1080, 1920] = a vertical (or any other) frame; the subtitle band sits 180 px above the bottom
W, H = cfg.get("size", [1920, 1080])
if [W, H] != [1920, 1080]:
    html = (html.replace("width=1920, height=1080", "width=%d, height=%d" % (W, H))
                .replace("width:1920px; height:1080px", "width:%dpx; height:%dpx" % (W, H))
                .replace('data-width="1920" data-height="1080"', 'data-width="%d" data-height="%d"' % (W, H))
                .replace("#caps { position:absolute; left:0; right:0; top:900px;", "#caps { position:absolute; left:0; right:0; top:%dpx;" % (H - 180))
                .replace(".cap { position:absolute; left:120px; right:120px;", ".cap { position:absolute; left:60px; right:60px;"))
# "chapter": "<b>01</b> 大模型" = replace the "— series —" tag with this HTML (a chapter bar, styled by the theme)
if cfg.get("chapter"):
    html = html.replace("— %s —" % cfg.get("series", ""), cfg["chapter"], 1)
# "theme": "theme.css" = a CSS file in the video folder, added after the kit styles (another look: colours, background, fonts)
if cfg.get("theme"):
    html = html.replace("    </style>", open(os.path.join(D, cfg["theme"])).read() + "\n    </style>", 1)
open(os.path.join(D, "index.html"), "w").write(html)
print("scenes %d · subtitles %d · length %.1f s · %s · audio %s" % (len(scenes), len(caps), total,
      "reading pace (no voice)" if not voice else ("placeholder voice" if fake else "voice"), audio or "none yet"))
