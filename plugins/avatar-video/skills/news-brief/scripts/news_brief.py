"""Build a tech-news window video (style preset L, 科技快讯) from brief.json in the video folder.

The frame never changes: brand tag, a 2-3 line headline (the last line(s) in the accent colour), a faded
watermark, one browser-style window and a quote-mark subtitle band. Only the evidence inside the window
changes, once per sentence. How-to: ../SKILL.md. Worked example: avatar-video/brand/news-brief/example/.

brief.json
  {"brand": "Michael · AI 快讯",            tag line, top left (default from the skill)
   "window": "MICHAEL.AI",                  window title bar text
   "mark": "AI",                            watermark letters down the right edge (2-4 letters)
   "accent": "#2f6bff",                     optional, the accent colour
   "head": ["真是太讽刺了：", "全球最大的影子图书馆"],   white headline lines
   "head_accent": ["安娜档案馆被迫关门"],        accent headline line(s); 3 lines in all at most
   "sig": "AI 克隆声音 · 素材来自公开网页",       optional footer for the last 2.6 s
   "scenes": [
     {"say": "spoken sentence(s) for this shot",
      "media": "assets/shots/01.png",       a PNG/JPG screenshot or photo, or an .mp4 clip (muted)
      "move": "down",                       down (scroll a tall screenshot top→bottom), in (slow zoom 1→1.08),
                                            out (1.08→1), still. Default: down for tall PNGs, in otherwise
      "fit": "top",                         top (width-fit, from the top; default for screenshots),
                                            cover (fill the window, crop), contain (whole picture, white bars)
      "src": "来源：TorrentFreak",           small source chip in the window corner (required for screenshots)
      "card": {"n": "500万", "t": "盗版图书", "s": "2021年6月 · 法院文件"},   instead of media: a big-number card
      "bars": {"title": "全球产量 vs 中国订单", "rows": [["中国市场订单", 600, "600万张"], ["2027年全球产量", 300, "最多300万张"]],
               "note": "据路透社 2026年10月报道"},   instead of media: a bar chart for a comparison (bars grow in)
      "quote": {"text": "exact words from the page", "mark": "the part to mark yellow", "s": "OpenAI · 2026-12-20"},
                                            instead of media: a quote card labelled 原文摘录, for a page we can read but
                                            not screenshot. Verbatim only (≤ 320 characters); needs src
      "sfx": "whoosh"}, ...]}               optional sound at the scene start (product_intro_mix.py)

English version ("lang": "en")
  Same fields, English text. Captions are cut into chunks of at most 20 characters. Write a number or a name the
  voice should say differently as {spoken words|SHOWN}, e.g. "about {fifteen thousand|15,000} messages".
  "layout": "tiktok" moves everything up and the source chip to the left, clear of TikTok's buttons and caption. There
  captions are whole clauses on up to two lines (38 characters), and photos, illustrations and clips (media outside
  assets/shots/) zoom in and out in turn and keep a small chip instead of the full-width source strip.

Writes script.json and index.html. Then run sync.py (scene and caption timing):
  python3 -I news_brief.py <folder> [--placeholder]
  python3 -I ../../voice-video/scripts/sync.py <folder> [--dir .voice-fake] --karaoke --cut
--placeholder writes a fake take (0.2 s per Chinese character) so the cuts can be previewed before the voice.
After the real take (build_vo.py) run this again without --placeholder, then sync.py.
"""
import json, os, re, struct, sys
from html import escape as esc

here = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1]
placeholder = "--placeholder" in sys.argv
cfg = json.load(open(os.path.join(D, "brief.json")))
beats = open(os.path.join(D, "beats.js")).read() if os.path.exists(os.path.join(D, "beats.js")) else ""
scenes = cfg["scenes"]
n = len(scenes)

EN = cfg.get("lang", "zh") == "en"
TT = cfg.get("layout") == "tiktok"
ALT = re.compile(r"\{([^{}|]*)\|([^{}|]*)\}")          # {spoken|shown}, English only
spoken = lambda x: ALT.sub(r"\1", x) if EN else x
shown = lambda x: ALT.sub(r"\2", x) if EN else x
script = [{"say": spoken(s["say"])} for s in scenes]
json.dump(script, open(os.path.join(D, "script.json"), "w"), ensure_ascii=False, indent=1)

# ---- placeholder take
tj = os.path.join(D, "timing.json")
if placeholder:
    words, t, lines = [], 0.3, []
    for i, s in enumerate(script):
        st = None
        for tok in re.findall(r"[^\W_]+|[,.;:?!]" if EN else r"[A-Za-z0-9]+|[一-鿿]|[，。？：、！；]", s["say"]):
            if tok in "，、：；,;:":
                t += 0.15; continue
            if tok in "。？！.?!":
                t += 0.4; continue
            d = (0.12 + 0.05 * len(tok)) if EN else 0.35 if tok.isascii() else 0.2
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
if len(timing["lines"]) != n:
    sys.exit("timing.json has %d lines but brief.json has %d scenes: re-run with --placeholder or record a new take"
             % (len(timing["lines"]), n))
total = timing["total"]
A = lambda i: 0.0 if i == 0 else round(timing["lines"][i]["start"] - 0.05, 3)   # scene i on screen from A(i) to B(i)
B = lambda i: round(timing["lines"][i + 1]["start"] - 0.05, 3) if i + 1 < n else total

# ---- layout: the headline sets where the window starts; the window and subtitle band fill the rest
head, head_a = cfg.get("head", []), cfg.get("head_accent", [])
nl = len(head) + len(head_a)
if not 1 <= nl <= 3:
    sys.exit("the headline needs 1-3 lines in all (head + head_accent), found %d" % nl)
units = lambda s: sum(0.55 if c.isascii() else 1 for c in s)
hsize = int(min(86, 880 / max(units(l) for l in head + head_a)))
# TikTok covers about the last 370 px (caption) and the right edge (buttons), so its layout sits higher
tagtop, headtop, wbot, ctop, sigtop = (130, 215, 1340, 1362, 1514) if TT else (196, 290, 1440, 1490, 1800)
wtop = int(headtop + nl * hsize * 1.24 + 44)
wh = wbot - wtop                      # the window's bottom edge stays put whatever the headline
VW, VH = 902, wh - 10 - 70            # inner view size (window minus borders and title bar)

def png_size(p):
    with open(p, "rb") as f:
        h = f.read(24)
    return struct.unpack(">II", h[16:24]) if h[:8] == b"\x89PNG\r\n\x1a\n" else None

# ---- scenes inside the window, the camera move for each, and full clips over the window for .mp4 media
scene_html, moves, clips = [], [], ""
# one-line card texts shrink to stay inside the window (they never wrap)
fitw = lambda s, px, k=1.04: "" if units(str(s)) * px * k <= 820 else ' style="font-size:%dpx"' % int(820 / (units(str(s)) * k))
for i, s in enumerate(scenes):
    a, b = A(i), B(i)
    dur = round(b - a, 3)
    src = '<div class="src">%s</div>' % s["src"] if s.get("src") else ""
    if s.get("card"):
        c = s["card"]
        scene_html.append('          <div class="scene" id="sc%d"><div class="card"><div class="n pop"%s>%s</div><div class="t pop"%s>%s</div>%s</div>%s</div>'
                          % (i, fitw(c.get("n", ""), 200, 1.1), c.get("n", ""), fitw(c.get("t", ""), 60), c.get("t", ""),
                             '<div class="s pop"%s>%s</div>' % (fitw(c["s"], 38), c["s"]) if c.get("s") else "", src))
        continue
    if s.get("bars"):
        # {"title": "...", "rows": [["label", value, "shown value"], ...], "note": "source line"}; the first row is
        # the accent colour, the others grey; bars grow on the scene start, one after another
        bc = s["bars"]
        top = max(float(r[1]) for r in bc["rows"]) or 1
        rows = []
        for k, r in enumerate(bc["rows"]):
            w = max(0.02, float(r[1]) / top)
            rows.append('<div class="row%s"><div class="rl%s"><span>%s</span><b class="pop">%s</b></div>'
                        '<div class="track"><div class="fill" id="bar%d_%d" style="width:%.1f%%"></div></div></div>'
                        % (" dim" if k else "", " dim" if k else "", r[0], r[2] if len(r) > 2 else r[1], i, k, w * 100))
            moves.append('      tl.fromTo("#bar%d_%d", { scaleX: 0 }, { scaleX: 1, duration: 0.8, ease: "power2.out" }, %.3f);' % (i, k, a + 0.25 + 0.45 * k))
        scene_html.append('          <div class="scene" id="sc%d"><div class="bars"><div class="bt">%s</div>%s%s</div>%s</div>'
                          % (i, bc.get("title", ""), "".join(rows), '<div class="bs">%s</div>' % bc["note"] if bc.get("note") else "", src))
        continue
    if s.get("quote"):
        q = s["quote"]
        text, mark = q["text"], q.get("mark") or ""
        if mark and mark not in text:
            sys.exit("scene %d: the quote's mark is not part of its text" % i)
        # the largest size at which the text fills at most ~440 px of height on ~790 px lines (rough character widths)
        fs = next((f for f in range(56, 30, -2) if (int(units(text) * f * 1.02 / 790) + 1) * f * 1.45 <= min(440, VH - 250)), 30)
        body = esc(text)
        if mark:
            body = body.replace(esc(mark), "<mark>%s</mark>" % esc(mark), 1)
        scene_html.append('          <div class="scene" id="sc%d"><div class="quote"><div class="ql">%s</div><div class="qt" style="font-size:%dpx">%s</div>%s</div>%s</div>'
                          % (i, "From the source" if EN else "原文摘录", fs, body, '<div class="qs">%s</div>' % esc(q["s"]) if q.get("s") else "", src))
        continue
    m = s.get("media")
    if not m:
        sys.exit("scene %d needs \"media\", \"quote\", \"card\" or \"bars\"" % i)
    if not os.path.exists(os.path.join(D, m)):
        sys.exit("scene %d: %s not found (capture it with shoot.mjs, or fix the path)" % (i, m))
    if m.lower().endswith(".mp4"):
        # a muted clip laid exactly over the window's view, on its own track, for this scene only
        scene_html.append('          <div class="scene" id="sc%d">%s</div>' % (i, src))
        clips += ('      <video id="clip%d" class="clip" src="%s" muted playsinline data-start="%s" data-duration="%s" data-track-index="%d" '
                  'style="position:absolute;left:89px;top:%dpx;width:%dpx;height:%dpx;object-fit:cover;border-radius:0 0 12px 12px;background:#111"></video>\n'
                  % (i, m, a, dur, 10 + i, wtop + 75, VW, VH))
        if s.get("src"):
            clips += ('      <div class="clip src" data-start="%s" data-duration="%s" data-track-index="%d" style="position:absolute;right:98px;top:%dpx;bottom:auto">%s</div>\n'
                      % (a, dur, 40 + i, wtop + wh - 60, s["src"]))
        continue
    size = png_size(os.path.join(D, m))
    tall = size and size[1] / size[0] * VW > VH * 1.25
    fit = s.get("fit") or ("top" if size and (tall or size[0] >= 1200) else "cover")
    cls = {"top": "", "cover": "fit", "contain": "contain"}[fit]
    pic = TT and not os.path.normpath(m).startswith(os.path.join("assets", "shots"))   # a photo or an illustration, not a page
    move = s.get("move") or ("down" if fit == "top" and tall else "out" if pic and i % 2 else "in")
    scene_html.append('          <div class="scene" id="sc%d"><img id="im%d" class="%s" src="%s" alt="">%s</div>'
                      % (i, i, cls, m, src if pic else src.replace('class="src"', 'class="src strip"')))
    if move == "down" and fit == "top" and size:
        travel = max(0, int(size[1] / size[0] * VW - VH))
        # shoot.mjs writes <shot>.json with the highlights' place: stop the glide with the marked lines in the
        # window's middle, never past them (a short crop otherwise scrolls the marker out at the top)
        meta = os.path.join(D, os.path.splitext(m)[0] + ".json")
        if os.path.exists(meta):
            mk = json.load(open(meta)).get("marks") or []
            if mk:
                k = VW / size[0]
                mid = (min(t for t, _ in mk) + max(b for _, b in mk)) / 2 * k
                travel = int(max(0, min(travel, mid - VH * 0.5)))
        # hold 0.4 s, glide down, hold the last 0.6 s (read the highlighted line before it moves)
        if travel:
            moves.append('      tl.fromTo("#im%d", { y: 0 }, { y: -%d, duration: %.3f, ease: "sine.inOut" }, %.3f);'
                         % (i, travel, max(0.6, dur - 1.0), a + 0.4))
    elif move in ("in", "down"):
        moves.append('      tl.fromTo("#im%d", { scale: 1 }, { scale: 1.08, duration: %.3f, ease: "none" }, %.3f);' % (i, dur, a))
    elif move == "out":
        moves.append('      tl.fromTo("#im%d", { scale: 1.08 }, { scale: 1, duration: %.3f, ease: "none" }, %.3f);' % (i, dur, a))

# ---- captions: one per clause, sized to fit between the quote marks
def english_chunks(say, most=20):
    """Cut at punctuation, then into even groups of whole words; {spoken|shown} is one word."""
    for clause in re.split(r"[,;:?!.]+(?=\s|$)|\s*[—–]\s*", say):
        toks = re.findall(r"(?:[^\s{]*\{[^{}]*\}[^\s{]*)+|\S+", clause)
        # the fewest lines of at most `most` characters, then the most even ones (no single leftover word)
        wide = lambda a, b: len(shown(" ".join(toks[a:b])))
        best = [(0, 0, 0)]                            # best[k] = (lines, unevenness, start of the last line) for the first k words
        for k in range(1, len(toks) + 1):
            best.append(min((best[a][0] + 1, best[a][1] + max(0, most - wide(a, k)) ** 2, a)
                            for a in range(k) if wide(a, k) <= most or a == k - 1))
        cuts, k = [], len(toks)
        while k:
            cuts.append((best[k][2], k)); k = best[k][2]
        for a, b in reversed(cuts):
            yield " ".join(toks[a:b])

if EN:
    caps = [c for s in scenes for c in english_chunks(s["say"], 38 if TT else 20) if re.search(r"\w", c)]
else:
    caps = [c.strip() for s in script for c in re.split(r"[，。？：、！；,?!]", s["say"]) if c.strip()]
cap_html = "\n".join('        <div class="cap" id="c%d" style="font-size:%dpx"%s>%s</div>'
                     % (i, 54 if TT else int(max(40, min(62, 640 / units(shown(c))))),
                        ' data-say="%s"' % esc(spoken(c)) if shown(c) != c else "", esc(shown(c)) if EN else c) for i, c in enumerate(caps))

head_html = "\n".join(['        <div>%s</div>' % l for l in head] + ['        <div class="a">%s</div>' % l for l in head_a])
# watermark: the letters stacked down the right edge, very faint, as an SVG data URI
from urllib.parse import quote
mk = cfg.get("mark", "AI")[:5]
mark_svg = quote('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="1500"><g fill="white" fill-opacity="0.05" '
                 'font-family="Helvetica Neue,Arial" font-weight="900" font-size="300" text-anchor="middle">'
                 + "".join('<text x="190" y="%d">%s</text>' % (260 + 290 * k, ch) for k, ch in enumerate(mk)) + '</g></svg>')
mark_svg = "data:image/svg+xml," + mark_svg
audio = "assets/mix.wav" if os.path.exists(os.path.join(D, "assets", "mix.wav")) else "assets/vo.wav"
if not os.path.exists(os.path.join(D, audio)):
    # no voice yet (placeholder preview): a silent track of the right length, so check and render work
    import wave
    os.makedirs(os.path.join(D, "assets"), exist_ok=True)
    with wave.open(os.path.join(D, "assets", "silence.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b"\0\0" * int(22050 * total))
    audio = "assets/silence.wav"
html = open(os.path.join(here, "news_brief_template.html")).read()
for k, v in {"{{TOTAL}}": str(total), "{{ACCENT}}": cfg.get("accent", "#2f6bff"), "{{HSIZE}}": str(hsize),
             "{{WTOP}}": str(wtop), "{{LANG}}": "en" if EN else "zh", "{{TAGTOP}}": str(tagtop), "{{HEADTOP}}": str(headtop), "{{SIGTOP}}": str(sigtop),
             "{{SRCSIDE}}": "left" if TT else "right", "{{WH}}": str(wh), "{{CTOP}}": str(ctop), "{{LAYOUT}}": "tiktok" if TT else "plain", "{{MARKSVG}}": mark_svg,
             "{{BRAND}}": cfg.get("brand", "Michael · AI News" if EN else "Michael · AI 快讯"), "{{HEAD}}": head_html, "{{WINDOW}}": cfg.get("window", "MICHAEL.AI"),
             "{{SCENES}}": "\n".join(scene_html), "{{CLIPS}}": clips, "{{CAPS}}": cap_html, "{{MOVES}}": "\n".join(moves),
             "{{BEATS}}": beats, "{{AUDIO}}": audio, "{{SIG}}": cfg.get("sig", "AI voice clone · visuals from public web pages" if EN else "AI 克隆声音 · 画面来自公开网页")}.items():
    html = html.replace(k, v)
open(os.path.join(D, "index.html"), "w").write(html)
print("scenes %d · captions %d · length %.1f s%s · headline %d px · window %d-%d px · audio %s"
      % (n, len(caps), total, " (placeholder)" if placeholder else "", hsize, wtop, wtop + wh, audio))
