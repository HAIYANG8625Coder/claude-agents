"""content.py -> script.json (words for the voice), or -> index.html + SCRIPT.md + music/plan.json, timed from the voice.
   python3 build.py script     words only, before any voice
   python3 build.py            the whole video page; uses estimated times until the real voice exists
Every picture tells build.py how long it needs. Where the voice moves on too early, a short pause is added to the voice."""
import json, re, subprocess, sys, wave
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import content, scenes
stop = lambda m: sys.exit("build.py: " + m)
plain = lambda s: re.sub("<.*?>", "", s)
FMT = getattr(content, "FORMAT", "16:9"); scenes.V = TALL = {"16:9": False, "9:16": True}[FMT]; PW, PH = (1080, 1920) if TALL else (1920, 1080)
SHOTS = content.SHOTS; LINES = [l for s in SHOTS for l in s["lines"]]
FX_FILES = {"pop", "click", "ping", "error", "typing", "sparkle", "whoosh-short", "impact-bass-1"}; HOLD, LONG = .35, 1.6

def spoken(l):
    s = plain(l)
    for a, b in getattr(content, "SAY_AS", {}).items(): s = s.replace(a, b)
    s = re.sub("[“”\"]", "", s); return s if s[-1] in "，。？！：" else s + "。"
SCRIPT = [{"say": spoken(l)} for l in LINES]
if sys.argv[1:] == ["script"]:
    (H / "script.json").write_text(json.dumps(SCRIPT, ensure_ascii=False, indent=1)); print("script.json:", len(SCRIPT), "lines,", sum(len(x["say"]) for x in SCRIPT), "characters"); sys.exit()

# ---------- voice times ----------
TJ = json.loads((H / "timing.json").read_text()); L = TJ["lines"]; PRE = bool(TJ.get("preview"))
if [l["text"] for l in L] != [x["say"] for x in SCRIPT]: stop("the voice and content.py differ. Run `build.py script`, then preview_timing.py, or record a new take.")
D = H / TJ["take_dir"]; WF = D / "words.aligned.json"; WORDS = json.loads((WF if WF.exists() else D / "words.json").read_text())
TOK = [(ch.lower(), w["start_time"]) for w in WORDS for ch in w["text"] if ch.isalnum()]
class T(float):
    """a time that remembers its line, so a picture that needs longer stretches the right line"""
    def __new__(cls, v, k): o = float.__new__(cls, v); o.k = k; return o
    def __add__(self, x): return T(float(self) + x, self.k)
    def __sub__(self, x): return T(float(self) - x, self.k) if not isinstance(x, T) else float(self) - float(x)
class Ctx:
    """one shot; lines first..first+n-1. All times come from here."""
    def __init__(s, no, first, n, pause): s.no, s.first, s.n, s.p, s.out, s.fx, s.want = no, first, n, pause, [], [], {}
    def new(s, t, line): return t + sum(s.p[:line])
    def t(s, k, words=None):
        g = s.first + k
        if not 0 <= k < s.n: stop(f"shot {s.no}: there is no clause {k} (it has {s.n})")
        if words is None: return T(0 if g == 0 else s.new(L[g]["start"], g) - .08, g)
        u = [x.lower() for x in words if x.isalnum()]
        for i in range(len(TOK) - len(u) + 1):
            if L[g]["start"] - .05 <= TOK[i][1] <= L[g]["end"] and [x[0] for x in TOK[i:i+len(u)]] == u: return T(s.new(TOK[i][1], g), g)
        stop(f"shot {s.no}, clause {k}: {words!r} is not spoken in {L[g]['text']!r}")
    def end(s): g = s.first + s.n; return T(s.new(L[g]["start"], g) - .08 if g < len(L) else s.new(TJ["total"], len(L)), g - 1)
    def i(s, x): return f"s{s.no}-{x}"
    def js(s, x): s.out.append(x)
    def need(s, t, hold=HOLD):
        if isinstance(t, T): s.want[t.k] = max(s.want.get(t.k, 0), float(t) + hold)
    def sound(s, n, t, v=.55): s.fx.append([n, round(max(0, float(t)), 2), v])
    def asset(s, *names):
        for n in names: PICS.add(n)
    def show(s, x, t): s.js(f'tl.set("#{s.i(x)}",{{autoAlpha:0}},0);tl.set("#{s.i(x)}",{{autoAlpha:1}},{t:.2f});')
    def to(s, x, p, t): s.js(f'tl.to("#{s.i(x)}",{{{p}}},{t:.2f});')
    def fr(s, x, a, b, t): s.js(f'tl.fromTo("#{s.i(x)}",{{{a}}},{{{b}}},{t:.2f});')
    def pop(s, x, t, r=0, snd="pop", read=""): s.show(x, t); s.js(f'pop("#{s.i(x)}",{t:.2f},{r});'); s.sound(snd, t); s.need(t, .38 + (max(.7, .14*scenes.units(read)) if read else .2))
    def ring(s, x, t): s.fr(x, "autoAlpha:0,scale:1.2", 'autoAlpha:1,scale:1,duration:.3,ease:"back.out(2)"', t); s.sound("ping", t, .4)
    def key(s, x, t, d=.5): s.to(x, f'backgroundSize:"100% 100%",duration:{d:.2f},ease:"none"', t); s.need(t + d)
    def up(s, x, t): s.fr(x, scenes.L("y:1100", "y:1900"), 'y:0,duration:.5,ease:"back.out(1.2)"', t); s.sound("whoosh-short", t, .4)
    def hop(s, x, t, h=36): s.js(f'hop("#{s.i(x)}",{t:.2f},{h});')
    def blink(s, x, *ts): s.js("".join(f'blink("{s.i(x)}",{t:.2f});' for t in ts))
    def talk(s, x, a, b): s.js(f'talk("{s.i(x)}",{a:.2f},{b:.2f});') if b - a > .3 else None
    def sway(s, x, a, b): n = max(1, int((b - a) / .6)); s.fr(x, "rotation:-3", f'rotation:3,transformOrigin:"50% 100%",duration:.6,yoyo:true,repeat:{n},ease:"sine.inOut"', a)

def lay(pause):
    out, g = [], 0
    for no, sh in enumerate(SHOTS):
        c = Ctx(no, g, len(sh["lines"]), pause); name, *args = sh["scene"]; kw = args.pop() if args and isinstance(args[-1], dict) else {}
        if name not in scenes.MENU: stop(f"shot {no}: no scene {name!r}. Menu: {' '.join(scenes.MENU)}")
        h = scenes.MENU[name](c, *args, **kw); out.append((c, sh, name, h)); g += c.n
    return out
PICS = set(); pause = [0.0]*len(L)
first = lay(pause)
for c, *_ in first:                                   # how much longer does each line need?
    for k, z in c.want.items():
        nxt = L[k+1]["start"] - .08 if k + 1 < len(L) else TJ["total"]; pause[k] = max(pause[k], z - nxt)
for k, l in enumerate(L):                             # a caption stays at least long enough to read
    nxt = L[k+1]["start"] if k + 1 < len(L) else TJ["total"]; pause[k] = round(max(pause[k], .4 + .165*scenes.units(LINES[k]) - (nxt - l["start"]), 0), 2)
laid = lay(pause); END = round(float(laid[-1][0].end()), 2); warn = []
for k, x in enumerate(pause):
    if x > LONG: warn.append(f"line {k+1} {plain(LINES[k])!r}: the picture needs {x:.1f} s more than the voice gives. Say more, or show less.")

# ---------- checks that caught real mistakes ----------
ffs = [*H.glob("../../node_modules/@ffmpeg-installer/*/ffmpeg"), *H.glob("../node_modules/@ffmpeg-installer/*/ffmpeg")]; FF = str(ffs[0].resolve()) if ffs else stop("ffmpeg not found: run npm install in avatar-video/")
for p in sorted(PICS):
    f = H / "assets" / p
    if not f.exists(): stop(f"missing picture assets/{p}")
    px = subprocess.run([FF, "-v", "error", "-i", str(f), "-vf", "scale=1:1:flags=area,format=gray", "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
    if px and px[0] < 90: warn.append(f"assets/{p} is dark (night-mode screenshot?): take it again in light mode")
for l in LINES:
    if scenes.units(plain(l)) > 22: stop(f"caption too long for one line, split it: {plain(l)!r}")
html = "".join(h for *_, h in laid); ids = re.findall(r'\bid="([^"]+)"', html); dup = {i for i in ids if ids.count(i) > 1}
if dup: stop(f"the same id is used twice: {sorted(dup)}")

# ---------- page ----------
starts = [0.0 if c.first == 0 else float(c.t(0)) for c, *_ in laid] + [END]; ENTER = ["up", "side", "iris"]
IN = {"up": f'y:{PH}|' + 'y:0,duration:.4,ease:"power3.out"', "side": f'x:{PW}|' + 'x:0,duration:.4,ease:"power3.out"', "iris": 'clipPath:"circle(0% at 50% 50%)"|clipPath:"circle(75% at 50% 50%)",duration:.45,ease:"power2.in"'}
js, body, fx, caps, beds = "", "", [], [], []
for n, (c, sh, name, h) in enumerate(laid):
    a, b = starts[n], starts[n+1]; bg = sh.get("bg") or (scenes.PAPER if name == "say" and "bot" in str(sh["scene"][-1]) else scenes.BG[name])
    if n and bg == last and not sh.get("bg"): bg = next(x for x in (scenes.PINK, scenes.MINT) if x != last)      # two shots in a row never look the same
    last = bg; body += f'<div class="shot" id="s{n}" style="background:{bg}">{f"""<div class="in">{h}</div>""" if TALL else h}</div>'
    js += f'show("#s{n}",{a:.2f},{b + .45 if n < len(laid)-1 else END + 1:.2f});'
    if n: x, y = IN[sh.get("enter", ENTER[n % 3])].split("|"); js += f'tl.fromTo("#s{n}",{{{x}}},{{{y}}},{a:.2f});'; fx.append(["whoosh-short", a, .5])
    js += "".join(c.out) + "\n"; fx += c.fx
    if sh.get("music") or not beds: beds.append([sh.get("music", "clean"), a, END]); beds[-2:-1] = [[*beds[-2][:2], a]] if len(beds) > 1 else []
    for k in range(c.n): caps.append([float(c.t(k)) if k or n else 0, 0, sh["lines"][k].rstrip("，。")])
for x, y in zip(caps, caps[1:] + [[END]]): x[1] = y[0]
bad = {f[0] for f in fx} - FX_FILES
if bad: stop(f"unknown sound {bad}; use {sorted(FX_FILES)}")
js += "".join(f'show("#cp{i}",{a:.2f},{b if b < END else END + 1:.2f});tl.fromTo("#cp{i} span",{{y:26,scale:.92}},{{y:0,scale:1,duration:.22,ease:"back.out(2)"}},{a:.2f});' for i, (a, b, t) in enumerate(caps))
body += "".join(f'<div class="cap" id="cp{i}"><span style="font-size:{scenes.fit(t, scenes.L(1700, 950), 66)}px">{t}</span></div>' for i, (a, b, t) in enumerate(caps))
JS = '''const tl=gsap.timeline({paused:true});
const show=(id,a,b)=>{tl.set(id,{autoAlpha:0},0);tl.set(id,{autoAlpha:1},a);if(b<%s)tl.set(id,{autoAlpha:0},b)};
const pop=(id,t,r=0)=>tl.fromTo(id,{scale:0,rotation:r-14},{scale:1,rotation:r,duration:.38,ease:"back.out(2.2)"},t);
const hop=(id,t,h=34)=>{tl.to(id,{y:-h,duration:.15,ease:"power2.out"},t);tl.to(id,{y:0,duration:.17,ease:"power2.in"},t+.15)};
const blink=(i,t)=>{if(document.getElementById(i+"-eyes"))tl.to("#"+i+"-eyes",{scaleY:.08,transformOrigin:"50%% 50%%",duration:.07,yoyo:true,repeat:1},t)};
const talk=(i,a,b)=>{const n=Math.floor((b-a)/.13);tl.fromTo("#"+i+"-mouth",{scaleY:1},{scaleY:.35,transformOrigin:"50%% 30%%",duration:.13,yoyo:true,repeat:n%%2?n:n+1,ease:"none"},a)};
''' % END + js + f'tl.set({{}},{{}},{END});window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;'
(H / "index.html").write_text(f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width={PW}, height={PH}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{scenes.CSS}{scenes.CSS_TALL if TALL else ""}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{PW}" data-height="{PH}">{body}</div><script>{JS}</script></body></html>''')

# ---------- opening music: chosen on purpose, and not the one the last videos opened with ----------
if not SHOTS[0].get("music"): warn.append("the first shot names no music; 'clean' is used. Choose one from music-library/tunes.json.")
used = []
for q in sorted(H.parent.glob("20*/music/plan.json"), key=lambda q: q.parent.parent.name, reverse=True):
    if q.parent.parent.name.split("-wide")[0] != H.name.split("-wide")[0] and len(used) < 3:
        try: used.append(json.loads(q.read_text())["beds"][0][0])
        except (KeyError, IndexError, ValueError): pass
if beds[0][0] in used: warn.append(f"opening music {beds[0][0]!r} was also used by one of the last 3 videos {used}: choose another from music-library/tunes.json.")

# ---------- voice with the pauses, sound plan, script ----------
(H / "music").mkdir(exist_ok=True)
if not PRE:
    r = wave.open(str(H / "assets/vo.wav")); p = r.getparams(); d = r.readframes(p.nframes); w = p.sampwidth*p.nchannels; out = b""; a = 0
    for k, x in enumerate(pause):
        if x <= 0: continue
        cut = (L[k]["end"] + (L[k+1]["start"] if k + 1 < len(L) else TJ["total"])) / 2; z = int(cut*p.framerate)*w; out += d[a:z] + bytes(int(x*p.framerate)*w); a = z
    o = wave.open(str(H / "assets/vo-paced.wav"), "wb"); o.setparams(p); o.writeframes(out + d[a:]); o.close()
(H / "music/plan.json").write_text(json.dumps(dict(end=END, preview=PRE, fx=fx, beds=beds, marks=[round(max(0, b - .12), 2) for a, b, t in caps])))
(H / "SCRIPT.md").write_text(f"# {content.TITLE}\n\n{'Silent preview, estimated times. Nothing is recorded yet.' if PRE else 'Voiced.'} {END:.0f} s\n\n" + "\n".join(f"- {int(a//60)}:{a%60:04.1f}  {plain(t)}" for a, b, t in caps) + "\n")
print(f"index.html {FMT} {END} s, {len(laid)} shots, {len(caps)} captions, pauses added {sum(pause):.1f} s", "(PREVIEW, estimated times)" if PRE else "")
for x in warn: print("WARNING", x)
