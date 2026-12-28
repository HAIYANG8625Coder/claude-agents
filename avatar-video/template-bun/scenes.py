"""The scene menu. Each scene is a function scene(c, ...) -> html; c (build.Ctx) times everything from the voice.
Rules that keep it stable:
- a time is always c.t(clause) or c.t(clause, "spoken words"), plus a small offset. Never a number of seconds from the start of the video.
- a name goes through c.i("x"), so two shots can't share an id.
- item = "text" (appears with its own clause number, in order), or ("text", clause), or ("text", clause, "spoken words").
Picture area: 16:9 = 1920 x 900, 9:16 = 1080 wide, y 120-1290 inside a box that starts 90 lower (phone apps cover the bottom fifth); captions live below it.
Every place is L(wide, tall): the same scene, rearranged for a tall screen."""
import re
from draw import *
V = False                                    # True = 9:16; build.py sets it from content.FORMAT
def L(wide, tall): return tall if V else wide

def units(t): return sum(1 if ord(x) > 0x2e80 else .6 for x in re.sub("<.*?>", "", t))
def fit(t, w, big, small=40):
    s = min(big, int(w / max(1, units(t))))
    if s < small: raise SystemExit(f"too long for its box, shorten it: {t!r}")
    return s
def items(xs, first=0): return [((x, first + n, None) if isinstance(x, str) else (tuple(x) + (None,))[:3]) for n, x in enumerate(xs)]
def box(c, n, t, x, y, w, cls="bub", big=68, h=130):
    return f'<div class="{cls}" id="{c.i(n)}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fit(t, w-70, big)}px;line-height:{h}px">{t}</div>'
def tag(c, n, t, x, y, big=58, bg=YEL): return f'<div class="tag" id="{c.i(n)}" style="left:{x}px;top:{y}px;font-size:{big}px;background:{bg}">{t}</div>'
def clock(c, n, x, y, t): return f'<div class="clk" id="{c.i(n)}" style="left:{x}px;top:{y}px"><svg viewBox="0 0 200 200"><circle cx="100" cy="106" r="80" fill="#fff8ea" stroke="#1f2430" stroke-width="10"/><path d="M84 12h32M100 12v14" stroke="#1f2430" stroke-width="12" stroke-linecap="round"/><path d="M100 106V46" stroke="#e4502f" stroke-width="10" stroke-linecap="round"/></svg><b>{t}</b></div>'
def phone(c, n, img, x, y, w, h):
    c.asset(img); return f'<div class="ph" id="{c.i(n)}" style="left:{x}px;top:{y}px;width:{w+20}px;height:{h}px"><img id="{c.i(n)}-i" src="assets/{img}" style="width:{w}px"></div>'
def ring(c, n, x, y, w, h): return f'<div class="rg" id="{c.i(n)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>'
def src(t): return f'<div class="src">{t}</div>' if t else ""

# ---------- openings and talking ----------
def zoom(c, before, after, tap, result, was="", size=(780, 1600)):
    """Finished page -> zoom to the button, tap -> zoom to the changed result. 3 clauses. tap=(x,y), result=(x,y,w,h), size: pixels of the picture."""
    c.asset(before, after); W, H = size; k = 780 / W; tx, ty = tap[0]*k, tap[1]*k; x, y, w, h = (v*k for v in result)
    cam = lambda px, py, s, cx, cy, more="": f"x:{cx-px*s:.0f},y:{cy-py*s:.0f},scale:{s:.3f},rotation:0{more}"
    a, b, d = c.t(0), c.t(1), c.t(2); cx, s2 = L((790, min(2.1, 1180 / (w + 40))) if was else (960, min(2.1, 1500 / (w + 40))), (540, min(2.1, 900 / (w + 40)))); cy = L(420, 600); W2 = c.i("w")
    c.js(f'tl.set("#{W2}",{{transformOrigin:"0 0"}},0);'); c.fr("w", cam(404, 420, L(1.02, 1.1), *L((560, 500), (540, 590))), cam(404, 400, L(1.1, 1.18), *L((560, 490), (540, 580)), f",duration:{max(1, float(b-a)-.1):.2f},ease:'none'"), a)
    c.pop("q", a + .35, -10); c.pop("q2", a + .75, 10); c.sway("me", a, b - .2); [c.to(o, L("x:1200", "y:1200") + ",duration:.35,ease:'power2.in'", b - .15) for o in ("me", "q", "q2") + L((), ("fl",))]
    c.to("w", cam(tx + 14, ty + 14, L(2.3, 1.75), *L((960, 460), (540, 680)), ",duration:.75,ease:'power3.inOut'"), b); c.show("hand", b + .8); c.fr("hand", "x:260,y:260", "x:0,y:0,duration:.4,ease:'power2.out'", b + .8)
    c.to("hand", "scale:.82,transformOrigin:'40% 0%',duration:.1,yoyo:true,repeat:1", b + 1.3); c.show("af", b + 1.4); c.sound("click", b + 1.35, .9); c.need(b + 1.4, .7)
    c.to("hand", "autoAlpha:0,duration:.12", d - .1); c.to("w", cam(x + w/2 + 14, y + h/2 + 14, s2, cx, cy, ",duration:.55,ease:'power4.inOut'"), d); c.sound("whoosh-short", d, .6)
    c.ring("r", d + .65); out = ""
    if was: c.pop("was", d + .95, -5); out = f'<div class="tag" id="{c.i("was")}" style="{L(f"left:{cx + w*s2/2 + 50:.0f}px;top:364px", f"left:690px;top:{cy + h*s2/2 + 130:.0f}px")};font-size:72px"><s>{was}</s></div>'
    c.need(d + .95, 1.3)
    return f'''<div id="{W2}" class="world"><div class="page" style="height:{H*k+28:.0f}px"><img src="assets/{before}"><img id="{c.i("af")}" src="assets/{after}"></div></div>{L("", f'<div class="floor" id="{c.i("fl")}"></div>')}{bun(c.i("me"), *L((1130, 330, 640), (260, 850, 540)), "flat", ra="M330 262q50-10 30-90")}
  <div class="q" id="{c.i("q")}" style="{L("left:1130px;top:200px", "left:170px;top:960px")}">?</div><div class="q" id="{c.i("q2")}" style="{L("left:1660px;top:150px", "left:800px;top:930px")}">?</div><svg class="hd" id="{c.i("hand")}" viewBox="0 0 100 120" style="{L("left:930px;top:470px", "left:510px;top:690px")}">{HAND}</svg>
  {ring(c, "r", cx - w*s2/2 - 24, cy - h*s2/2 - 16, w*s2 + 48, h*s2 + 32)}{out}'''

def say(c, chips=(), who="bun", no="", mood="talk"):
    """One character talks; up to 4 chips pop in around it. no="</>" shows a crossed-out sign (use the top-left chip place)."""
    xs = items(chips); y0 = 330 if no else 200; P = L([(80, 420), (1360, 230), (1360, 520), (80, 640)], [(50, y0+600), (550, y0+600), (300 if len(xs) == 3 else 50, y0+770), (550, y0+770)])
    if len(xs) > 4: raise SystemExit("say: at most 4 chips")
    c.talk("me", c.t(0) + .3, c.end() - .2) if who == "bun" and mood == "talk" else None
    c.hop("me", c.t(0) + .45); c.blink("me", c.t(0) + 1.1, c.end() - .5); h = ""
    if no: h += f'<div class="no" id="{c.i("no")}">{no}<i id="{c.i("sl")}"></i></div>'; c.pop("no", c.t(0) + .5); c.fr("sl", "scaleX:0", "scaleX:1,duration:.22", c.t(0) + 1.05)
    for n, (t, k, w) in enumerate(xs): h += box(c, f"c{n}", t, *P[n], 480); c.pop(f"c{n}", c.t(k, w) + .1, (-4, 4, -3, 3)[n], read=t)
    at = L((590, 190, 800), (180, y0, 720)); me = bun(c.i("me"), *at, mood, ra="M330 262q70-20 66-96") if who == "bun" else bot(c.i("me"), *at, "happy" if mood == "talk" else "eyes", ra="M340 240q50-20 44-110")
    return me + h

def guess(c, want="你想要的", misses=("要登录？", "存记录？", "平均分？")):
    """Metaphor for a vague request: throwing darts blindfolded. Exactly 3 wrong guesses."""
    if len(misses) != 3: raise SystemExit("guess: exactly 3 wrong guesses")
    a = c.t(0); c.sway("it", a, a + 2.4); out = ""
    for n, (dt, x, y, r, lx, ly) in enumerate(L(((.35, 430, -130, -14, 900, 110), (.9, 860, -110, -10, 1500, 100), (1.45, 400, 210, 16, 880, 700)), ((.35, -210, -645, -14, 40, 125), (.9, 220, -620, -10, 730, 125), (1.45, -240, -300, 16, 40, 690)))):
        t = a + dt; c.show(f"d{n}", t); c.js(f'tl.fromTo("#{c.i("it")}-ra",{{rotation:0}},{{rotation:38,svgOrigin:"340 240",duration:.1,yoyo:true,repeat:1}},{t-.08:.2f});')
        c.fr(f"d{n}", "x:0,y:0,rotation:0", f"x:{x},y:{y},rotation:{r},duration:.24,ease:'none'", t); c.pop(f"m{n}", t + .24, r/3, snd="click" if n < 2 else "error")
        out += f'<svg class="dart" id="{c.i(f"d{n}")}" viewBox="0 0 200 60"><path d="M40 30h140" stroke="#1f2430" stroke-width="10" stroke-linecap="round"/><path d="M8 6l44 24L8 54l14-24z" fill="#ffc93c" stroke="#1f2430" stroke-width="6"/></svg>' + f'<div class="tag" id="{c.i(f"m{n}")}" style="left:{lx}px;top:{ly}px;font-size:{fit(misses[n], 300, 56)}px;background:#fff">{misses[n]}</div>'
    c.need(a + 1.7, .8)
    return f'<svg class="board" viewBox="0 0 600 600"><circle cx="300" cy="300" r="280" fill="#fff8ea" stroke="#1f2430" stroke-width="12"/><circle cx="300" cy="300" r="190" fill="#bfe8d4" stroke="#1f2430" stroke-width="8"/><circle cx="300" cy="300" r="106" fill="#ffc93c" stroke="#1f2430" stroke-width="8"/></svg><div class="want" style="font-size:{fit(want, 190, 44, 30)}px">{want}</div>' + bot(c.i("it"), *L((110, 260, 640), (30, 830, 560)), "blind", ra="M340 240q50-20 44-90") + out

# ---------- the conversation ----------
def prompt(c, who, text, keys, tags=()):
    """The whole prompt on screen; only the lines that matter light up. keys = [("words in text", clause)], tags = short labels under the box."""
    body = text; n_ = units(text); big = L((88, 72, 55), (84, 70, 52))[(n_ >= 45) + (n_ >= 75)]
    for n, (t, k, w) in enumerate(items(keys)):
        if body.count(t) != 1: raise SystemExit(f"prompt: {t!r} must be in the text exactly once")
        body = body.replace(t, f'<span class="key" id="{c.i(f"k{n}")}">{t}</span>'); c.key(f"k{n}", c.t(k, w) + (.5 if k == 0 and not w else .15), min(.9, .06*units(t) + .2))
    x, out = 90, ""
    for n, (t, k, w) in enumerate(items(tags)): out += tag(c, f"t{n}", t, *L((x, 770, 50), (50, 900 + 128*n, fit(t, 440, 54)))); x += L(int(units(t)*50 + 130), 0); c.pop(f"t{n}", c.t(k, w) + .3, (-3, 2, -2)[n % 3], read=t)
    if x > 1400: raise SystemExit("prompt: the tags don't fit in one row")
    c.fr("me", "y:560", "y:0,duration:.4,ease:'back.out(1.5)'", c.t(0) + .3); c.blink("me", c.t(0) + 1.2); c.hop("me", c.t(c.n - 1) + .3)
    paras = "".join(f"<p>{p}</p>" for p in body.split("\n"))
    return f'<div class="box" id="{c.i("b")}" style="{L("left:80px;top:50px;width:1330px", "left:40px;top:140px;width:1000px")};font-size:{big}px"><span class="who">{who}</span>{paras}</div>' + bun(c.i("me"), *L((1420, 440, 480), (600, 925, 460))) + out

def ask(c, cards, time="", note=""):
    """It asks: up to 3 cards fly out of the computer. cards = [("icon name", "text", clause)]; icons: beer tea phone box."""
    if len(cards) > 3: raise SystemExit("ask: at most 3 cards")
    out = clock(c, "ck", *L((200, 60), (330, 130)), time) if time else ""
    for n, (ic, t, k) in enumerate(cards):
        a = c.t(k); c.hop("it", a - .1, 46) if k else None; c.show(f"c{n}", a + .05); c.fr(f"c{n}", L("x:-560", "y:600") + ",scale:.2,rotation:-16", L("x:0", "y:0") + ",scale:1,rotation:0,duration:.42,ease:'back.out(1.4)'", a + .05); c.sound("pop", a + .05); c.need(a + .4, .5 + .08*units(t))
        out += f'<div class="card" id="{c.i(f"c{n}")}" style="top:{L(96+250*n, 320+215*n)}px">{icon(ic)}<b style="font-size:{fit(t, L(860, 700), 72)}px">{t}</b></div>'
    return bot(c.i("it"), *L((40, 290, 640), (310, 950, 430))) + out + src(note)

def deal(c, text):
    """Agreed: high five, the hard hat drops on the computer."""
    a = c.t(0); c.pop("b", a + .4, -2, read=text); c.talk("me", a + .4, a + 1.3); c.fr("hat", "y:-460", "y:0,duration:.35,ease:'bounce.out'", a + 1.2)
    c.to("me", "x:100,duration:.18,yoyo:true,repeat:1", a + 1.6); c.to("it", "x:-100,duration:.18,yoyo:true,repeat:1", a + 1.6); c.pop("sp", a + 1.75, 0, snd="sparkle"); c.to("sp", "scale:1.5,autoAlpha:0,duration:.3", a + 2.2); c.need(a + 2.2, .5)
    return bun(c.i("me"), *L((200, 250, 700), (-10, 560, 540)), "talk", ra="M330 250q60-20 90-60") + bot(c.i("it"), *L((1030, 250, 700), (555, 560, 540)), "happy", la="M60 240q-60-10-90-50", extra=f'<g id="{c.i("hat")}">{HAT}</g>') + box(c, "b", text, *L((410, 40, 1100), (50, 200, 980))) + f'<svg class="spark" id="{c.i("sp")}" viewBox="0 0 200 200"><path d="M100 10v50M100 140v50M10 100h50M140 100h50M36 36l34 34M130 130l34 34M164 36l-34 34M70 130l-34 34" stroke="#e4502f" stroke-width="14" stroke-linecap="round"/></svg>'

# ---------- example, work, proof ----------
def cast(c, people, tags=(), star=None):
    """2-4 friends at a table. people = [("name", "icon")]; star=(index, clause) dims the others."""
    N = len(people); gap = L(1760, 1060) // N; bw = L(460, 340); out = '<div class="table"></div>'
    if not 2 <= N <= 4: raise SystemExit("cast: 2 to 4 people")
    for n, (nm, ic) in enumerate(people):
        x = L(80 + gap*n + (gap - 430)//2, 10 + gap*n + (gap - 340)//2)
        out = bun(c.i(f"p{n}"), x, L(90, 420), bw, extra=ACC[n]) + out + f'<div class="nm" style="left:{L(x+70, x+95)}px">{nm}</div><div class="cup" id="{c.i(f"u{n}")}" style="left:{L(x+262, x+100)}px">{icon(ic)}</div>'
        k = star[1] if star and star[0] == n else 0; c.pop(f"u{n}", c.t(k) + (.15 if k else .6 + .12*n)); c.hop(f"p{n}", c.t(c.n-1) + .3 + .12*n); c.blink(f"p{n}", c.t(0) + .8 + .3*n)
        if star and star[0] != n: c.to(f"p{n}", "opacity:.45,duration:.25", c.t(star[1]) + .1); c.to(f"p{n}", "opacity:1,duration:.25", c.t(star[1]+1)) if star[1] + 1 < c.n else None
    ts = items(tags); w = L(1700, 1040) // max(1, len(ts))
    for n, (t, k, wd) in enumerate(ts): out += tag(c, f"t{n}", t, L(110, 20) + w*n + (w - units(t)*58 - 84)/2, L(545, 200)); c.pop(f"t{n}", c.t(k, wd), (-4, 4)[n % 2], read=t)
    return out

def work(c, img, time, tags=(), scroll=0, note=""):
    """It builds: hard hat, hammer, stopwatch; then the real page slides up. scroll = how far the page scrolls in the last clause (px at 430 wide)."""
    a = c.t(0); c.js(f'tl.fromTo("#{c.i("ham")}",{{rotation:-35}},{{rotation:25,transformOrigin:"50% 100%",duration:.18,yoyo:true,repeat:7,ease:"power1.in"}},{a+.3:.2f});')
    for j in range(4): c.sound("click", a + .48 + .36*j)
    c.up("p", a + 1.1); c.need(a + 1.6, .5); out = ""
    for n, (t, k, w) in enumerate(items(tags, 1 if c.n > 1 else 0)): out += tag(c, f"t{n}", t, *L((1470, 260 + 150*n), (50, 860 + 150*n)), fit(t, 340, 58)); c.pop(f"t{n}", c.t(k, w) + (.2 if k else 1.7), (-4, 3)[n % 2], read=t)
    if scroll: c.to("p-i", f"y:{-scroll},duration:1.6,ease:'power1.inOut'", c.t(c.n-1) + .5); c.need(c.t(c.n-1) + 2.1, .4)
    return bot(c.i("it"), *L((120, 300, 620), (0, 390, 520)), extra=f"<g>{HAT}</g>") + f'<svg class="ham" id="{c.i("ham")}" viewBox="0 0 160 200"><path d="M80 60v130" stroke="#1f2430" stroke-width="18" stroke-linecap="round"/><path d="M24 16h112v52H24z" fill="#fff8ea" stroke="#1f2430" stroke-width="10"/></svg>' + clock(c, "ck", *L((150, 50), (60, 140)), time) + phone(c, "p", img, *L((980, 50, 430, 820), (560, 140, 450, 1130))) + out + src(note)

def sums(c, lines, check=(), title="网页上"):
    """Check it on paper. lines = [("400 ÷ 4 = ", "100", clause)]; check = rows that get a tick in the last clause."""
    if len(lines) > 4 or len(check) > 4: raise SystemExit("sums: at most 4 lines and 4 checks")
    out = ""; c.up("pa", c.t(0)); last = {}
    for j, (a, b, k) in enumerate(lines):
        d = min(1.4, .07*units(a+b) + .4); t = max(c.t(k) + .2, last[k] + .15 if k in last else c.t(k)); w = min(L(960, 840), 76*units(a+b)); last[k] = t + d
        c.fr(f"q{j}", 'clipPath:"inset(0 100% 0 0)"', f'clipPath:"inset(0 0% 0 0)",duration:{d:.2f},ease:"none"', t); c.need(t + d, .4); c.js(f'tl.set("#{c.i("pen")}",{{x:0,y:{122*j}}},{t:.2f});tl.fromTo("#{c.i("pen")}",{{x:0}},{{x:{w:.0f},duration:{d:.2f},ease:"none",immediateRender:false}},{t:.2f});')
        out += f'<p id="{c.i(f"q{j}")}" style="font-size:{fit(a+b, L(980, 860), 76)}px">{a}<b>{b}</b></p>'
    h = bun(c.i("me"), *L((60, 400, 520), (280, 850, 520)), ra="M330 262q50-20 56-60") + f'<div class="paper" id="{c.i("pa")}">{out}</div><svg class="pen" id="{c.i("pen")}" viewBox="0 0 60 220"><path d="M8 8h44v150L30 212L8 158z" fill="#f07a3a" stroke="#1f2430" stroke-width="8" stroke-linejoin="round"/></svg>'
    if check:
        z = c.t(c.n-1); c.to("pen", "autoAlpha:0,duration:.1", z - .1); c.to("pa", "x:-540,scale:.8,duration:.45,ease:'power3.inOut'", z) if not V else None; c.to("me", "x:-1000,duration:.4", z - .1); c.fr("pg", "x:1100", "x:0,duration:.5,ease:'power3.out'", z)
        h += f'<div class="pg" id="{c.i("pg")}"><i>{title}</i>' + "".join(f'<p style="font-size:{fit(r, 500, 56)}px">{r}<span id="{c.i(f"ok{j}")}">✓</span></p>' for j, r in enumerate(check)) + "</div>"
        for j in range(len(check)): c.pop(f"ok{j}", z + .8 + .28*j)
        c.need(z + .8 + .28*len(check), 1)
    return h

def compare(c, left, right, marks=(), time="", names=("改之前", "改之后"), note=""):
    """Two real pages side by side (the numbers are the same in both formats). marks = [("left"|"right", (x,y,w,h) in px of a 560-wide page, clause)]; the other side fades."""
    out = "".join(f'<div class="lbl" style="left:{x}px;background:{b}">{t}</div>' for x, b, t in ((L(250, 75), "#6b7280", names[0]), (L(1190, 585), "#2e7a4d", names[1])))
    X, Y, w0, h0 = L(((170, 1110), 130, 560, 760), ((40, 550), 260, 470, 830)); z = w0/560
    out += phone(c, "l", left, X[0], Y, w0, h0) + phone(c, "r", right, X[1], Y, w0, h0); c.up("r", c.t(0) + .3)
    for n, (side, (x, y, w, h), k) in enumerate(marks):
        t = c.t(k) + (1.0 if k == 0 else .5); out += ring(c, f"g{n}", X[side != "left"] + x*z, Y + y*z, w*z + 20, h*z + 20); c.ring(f"g{n}", t); c.need(t + .3, .9)
        o = "r" if side == "left" else "l"; c.to(o, "opacity:.35,duration:.2", t - .1); c.to("l" if o == "r" else "r", "opacity:1,duration:.2", t - .1)
        if n: c.to(f"g{n-1}", "autoAlpha:0,duration:.15", t - .3)
    return out + (clock(c, "ck", *L((815, 250), (350, 1110)), time).replace('class="clk"', L('class="clk col"', 'class="clk"')) if time else "") + L('<div class="arr">→</div>', "") + src(note)

# ---------- ideas ----------
def forget(c, memories, hello="你好，要做什么？", word="新对话"):
    """A new chat wipes the memory: bubbles around the computer, then a curtain. 2 clauses."""
    P = L([(130, 230), (190, 480), (1330, 230), (1370, 480)], [(50, 190), (110, 1060), (590, 290), (600, 1140)]); b = c.t(1); out = ""
    for n, t in enumerate(memories[:4]): out += f'<div class="mem" id="{c.i(f"m{n}")}" style="left:{P[n][0]}px;top:{P[n][1]}px;font-size:{fit(t, 340, 60)}px">{t}</div>'; c.pop(f"m{n}", c.t(0) + .35 + .12*n, (-4, 3, 4, -3)[n]); c.js(f'tl.set("#{c.i(f"m{n}")}",{{autoAlpha:0}},{b+.1:.2f});')
    c.need(c.t(0) + .8, .9); c.fr("door", f"x:{-L(1920, 1080)}", "x:0,duration:.35,ease:'power2.in'", b - .35); c.to("door", f"x:{L(1920, 1080)}," + "duration:.4,ease:'power2.out'", b + .45); c.sound("whoosh-short", b - .35, .7); c.pop("h", b + 1, 2, read=hello); c.hop("it", b + 1)
    return bot(c.i("it"), *L((620, 300, 680), (220, 500, 640))) + out + f'<div class="door" id="{c.i("door")}">{word}</div>' + box(c, "h", hello, *L((1230, 230), (390, 330)), 640)

def note(c, file, title, rules, tagline="", read=None, focus=None, src_=""):
    """Rules written into a file. read = clause where every line lights up; focus = (line index, clause)."""
    if len(rules) > 6: raise SystemExit("note: at most 6 rules")
    out = ""; t = c.t(0) + .5
    for j, r in enumerate(rules): out += f'<p id="{c.i(f"u{j}")}" style="font-size:{fit(r, L(850, 740), 58)}px"><span class="key" id="{c.i(f"k{j}")}">{r}</span></p>'; c.fr(f"u{j}", 'clipPath:"inset(0 100% 0 0)"', 'clipPath:"inset(0 0% 0 0)",duration:.28,ease:"none"', t + .28*j)
    c.sound("typing", t); c.need(t + .28*len(rules), .3)
    if read is not None:
        for j in range(len(rules)): c.key(f"k{j}", c.t(read) + .15 + .24*j, .22)
        c.hop("it", c.t(read) + .1); c.need(c.t(read) + .15 + .24*len(rules), .3)
    if focus:
        for j in range(len(rules)): c.to(f"u{j}", "scale:1.08,transformOrigin:'0% 50%',duration:.3" if j == focus[0] else "opacity:.4,duration:.2", c.t(focus[1]) + .2)
    if tagline: (x, k, w), = items([tagline]); c.pop("tg", c.t(k, w) + .3, 3, read=x); out2 = tag(c, "tg", x, L(1880, 1055) - units(x)*50 - 84, L(40, 130), 50)
    else: out2 = ""
    return bot(c.i("it"), *L((60, 330, 600), (310, 985, 390)), ra="M340 240q50-20 60-70") + f'<div class="fold"></div><div class="md"><i>{file}</i><b>{title}</b>{out}</div>' + out2 + src(src_)

def look(c, left, right):
    """Check it yourself: two bubbles, then the magnifier. 2 clauses. left/right = item."""
    (a, k1, w1), (b, k2, w2) = items([left, right] if not isinstance(left, str) else [(left, 0), (right, 0)]); same = k1 == k2 and not w2
    c.pop("a", c.t(k1, w1) + .2, -4, read=a); c.pop("b", c.t(k2, w2) + (1.1 if same else .1), 4, read=b); z = c.t(c.n-1); z = z + 1.6 if c.n == 1 else z + .1
    c.show("mag", z); c.fr("mag", "x:500,y:200", "x:0,y:0,duration:.45,ease:'back.out(1.5)'", z); c.to("mag", "x:-206,y:100,duration:.7,ease:'sine.inOut'", z + .6); c.need(z + 1.3, .5)
    return bun(c.i("me"), *L((560, 250, 760), (150, 450, 780)), ra="M330 262q50-10 60-60") + f'<svg class="mag" id="{c.i("mag")}" viewBox="0 0 200 260"><circle cx="100" cy="94" r="74" fill="rgba(255,255,255,.15)" stroke="#1f2430" stroke-width="16"/><path d="M100 170v80" stroke="#1f2430" stroke-width="26" stroke-linecap="round"/></svg>' + box(c, "a", a, *L((60, 150, 560), (40, 210, 480))) + box(c, "b", b, *L((1300, 130, 560), (560, 210, 480)))

def recap(c, title, steps):
    """The page to save: one row per step, at most 5. Clause 0 = title, clause n = step n."""
    if len(steps) > 5 or c.n != len(steps) + 1: raise SystemExit("recap: at most 5 steps, and one clause for the title plus one per step")
    for j in range(len(steps)): t = c.t(j+1) + .05; c.sound("pop", t); c.fr(f"r{j}", "x:-1400", "x:0,duration:.35,ease:'back.out(1.2)'", t); c.hop("me", t, 26)
    c.need(c.t(c.n-1) + .4, 2.2); c.blink("me", c.t(1))
    return f'<div class="ttl">{title}</div>' + "".join(f'<div class="rw" id="{c.i(f"r{j}")}" style="top:{L(196+136*j, 280+132*j)}px;font-size:{fit(s, L(1000, 800), 62)}px"><b>{"①②③④⑤"[j]}</b>{s}</div>' for j, s in enumerate(steps)) + bun(c.i("me"), *L((1340, 420, 520), (310, 945, 440)), la="M70 250q-60-10-80-60")

def end(c, question, sign=""):
    """One question for the comments."""
    a = c.t(0); c.pop("q", a + .3, -1, read=question); c.talk("me", a + .3, c.end() - .6); c.blink("me", a + 1); out = ""
    if sign: (x, k, w), = items([sign], c.n - 1); c.pop("s", c.t(k, w) + (.2 if k else 1.3), 2, read=x); out = tag(c, "s", x, L(960, 540) - (units(x)*58 + 84)/2, L(780, 1080))
    z = c.t(c.n-1); [(c.hop("me", z + d), c.hop("it", z + d + .15)) for d in (.3, 1.4)]; c.need(z + 1.8, .8)
    return bun(c.i("me"), *L((230, 280, 680), (-10, 520, 540)), "talk", ra="M330 250q60-20 66-100") + bot(c.i("it"), *L((1000, 280, 680), (555, 520, 540)), "happy", la="M60 240q-50-10-60-100") + box(c, "q", question, *L((330, 60, 1260), (50, 230, 980))) + out

def html(c, fn): """Anything new: fn(c) -> html, using the same c helpers."""; return fn(c)
MENU = {f.__name__: f for f in (zoom, say, guess, prompt, ask, deal, cast, work, sums, compare, forget, note, look, recap, end, html)}
BG = dict(zoom=MINT, say=YEL, guess=RED, prompt=GRN, ask=MINT, deal=YEL, cast=PINK, work=MINT, sums=YEL, compare=PAPER, forget=PUR, note=PAPER, look=RED, recap=YEL, end=MINT, html=PAPER)
CSS = '''@font-face{font-family:"PingFang SC";src:local("PingFang SC"),local("PingFangSC-Semibold")}
*{margin:0;box-sizing:border-box}i,s{font-style:normal}body{background:#1f2430}
#root{position:relative;width:1920px;height:1080px;overflow:hidden;background:#1f2430;font-family:"PingFang SC";color:#1f2430;font-weight:600}
.shot{position:absolute;inset:0;overflow:hidden}.ch{position:absolute;overflow:visible}
.cap{position:absolute;left:0;right:0;top:926px;text-align:center;z-index:50}.cap span{display:inline-block;white-space:nowrap;background:#1f2430;color:#fff;line-height:104px;border-radius:26px;padding:0 48px}.cap b{color:#ffc93c}
.world{position:absolute;left:0;top:0;width:808px}.page{position:relative;width:808px;border:14px solid #1f2430;border-radius:70px;overflow:hidden;background:#f3f3f1}.page img{position:absolute;left:0;top:0;width:780px}
.q{position:absolute;font-size:190px;line-height:1.1;color:#e4502f;font-weight:800}.hd{position:absolute;width:200px}
.no{position:absolute;left:110px;top:130px;width:420px;height:230px;font:800 170px/230px Menlo,monospace;text-align:center}.no i{position:absolute;left:30px;top:158px;width:360px;height:22px;border-radius:11px;background:#e4502f;rotate:-18deg;transform-origin:0 50%}
.bub{position:absolute;background:#fff;border:9px solid #1f2430;border-radius:44px;text-align:center;white-space:nowrap}
.tag{position:absolute;background:#ffc93c;border:8px solid #1f2430;border-radius:22px;line-height:96px;padding:0 34px;white-space:nowrap}
.box{position:absolute;background:#fff;border:9px solid #1f2430;border-radius:40px;padding:32px 56px;line-height:1.52}.box p+p{margin-top:12px}.who{display:block;font-size:42px;line-height:56px;color:#a8431a}
.key{border-radius:14px;background-image:linear-gradient(#ffc93c,#ffc93c);background-repeat:no-repeat;background-size:0% 100%;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.board{position:absolute;left:1130px;top:190px;width:600px}.want{position:absolute;left:1330px;top:440px;width:200px;text-align:center;line-height:100px;white-space:nowrap}.dart{position:absolute;left:640px;top:400px;width:230px}
.clk{position:absolute;display:flex;align-items:center;gap:18px;white-space:nowrap}.clk svg{width:170px}.clk b{font-size:84px}.clk.col{flex-direction:column;gap:0;width:230px}.clk.col b{font-size:64px}
.card{position:absolute;left:720px;width:1110px;height:210px;background:#fff;border:9px solid #1f2430;border-radius:36px;display:flex;align-items:center;gap:40px;padding:0 50px;white-space:nowrap}.card svg{width:128px}
.src{position:absolute;right:60px;top:1034px;font-size:30px;line-height:40px}.spark{position:absolute;left:855px;top:395px;width:220px}
.table{position:absolute;left:0;right:0;top:500px;height:620px;background:#a8562c;border-top:12px solid #1f2430}.nm{position:absolute;top:745px;font-size:56px;line-height:90px;background:#fff8ea;border:7px solid #1f2430;border-radius:18px;padding:0 24px;white-space:nowrap}.cup{position:absolute;top:695px;width:150px}
.ham{position:absolute;left:575px;top:455px;width:170px}.ph{position:absolute;border:10px solid #1f2430;border-radius:46px;overflow:hidden;background:#f3f3f1}.ph img{position:absolute;left:0;top:0;display:block}.rg{position:absolute;border:10px solid #e4502f;border-radius:22px}
.paper{position:absolute;left:640px;top:80px;width:1130px;height:680px;background:#fff;border:9px solid #1f2430;border-radius:20px;padding:70px 60px}.paper p{line-height:122px;white-space:nowrap}.paper b{color:#b93a1d}.pen{position:absolute;left:720px;top:20px;width:52px;rotate:28deg}
.pg{position:absolute;left:1150px;top:150px;width:700px;background:#fff;border:9px solid #1f2430;border-radius:30px;padding:22px 40px}.pg i{font-size:46px;color:#2e7a4d}.pg p{line-height:100px;white-space:nowrap}.pg span{position:absolute;right:36px;font-size:76px;color:#2e8b57}
.lbl{position:absolute;top:26px;width:420px;text-align:center;color:#fff;border-radius:20px;font-size:54px;line-height:84px}.arr{position:absolute;left:830px;top:480px;width:200px;text-align:center;font-size:170px;line-height:180px;color:#b93a1d}
.mem{position:absolute;background:#fff;border:8px solid #1f2430;border-radius:60px;line-height:110px;padding:0 46px;white-space:nowrap}.door{position:absolute;inset:0;background:#1f2430;color:#ffc93c;font-size:200px;line-height:900px;text-align:center}
.fold{position:absolute;left:700px;top:100px;width:1130px;height:750px;background:#ffc93c;border:9px solid #1f2430;border-radius:14px 30px 30px 30px}.md{position:absolute;left:760px;top:60px;width:980px;height:740px;background:#fff;border:9px solid #1f2430;border-radius:16px;padding:30px 56px}.md i{display:block;font-size:46px;line-height:60px;color:#a8431a}.md b{font-size:62px;line-height:100px}.md p{line-height:86px;white-space:nowrap}
.mag{position:absolute;left:1090px;top:330px;width:280px}.ttl{position:absolute;left:90px;top:46px;font-size:84px;line-height:120px;white-space:nowrap}.rw{position:absolute;left:90px;width:1180px;height:116px;background:#fff;border:8px solid #1f2430;border-radius:28px;line-height:98px;padding:0 40px;white-space:nowrap}.rw b{color:#b93a1d;margin-right:30px}
'''
CSS_TALL = '''
#root{width:1080px;height:1920px}.in{position:absolute;left:0;top:90px;width:1080px;height:1920px}.cap{top:1425px}.cap span{padding:0 36px}.src{right:0;left:0;text-align:center;top:1462px;font-size:32px}
.floor{position:absolute;left:0;right:0;top:880px;bottom:0;background:#bfe8d4;border-top:12px solid #1f2430}
.no{left:330px;top:110px}.board{left:330px;top:180px}.want{left:530px;top:430px}.dart{left:480px;top:900px}
.box{padding:32px 50px}.card{left:50px;width:980px;height:190px;gap:30px;padding:0 36px}.card svg{width:110px}
.spark{left:432px;top:660px}.table{top:665px;height:1300px}.nm{top:890px;font-size:50px}.cup{top:730px;width:140px}
.ham{left:382px;top:520px;width:142px}.paper{left:50px;top:140px;width:980px;height:600px;padding:52px 50px}.pen{left:120px;top:62px}
.pg{left:50px;top:775px;width:980px;padding:14px 50px}.pg span{right:50px}.lbl{top:140px;width:400px}
.door{top:-90px;line-height:1700px}.fold{left:40px;top:290px;width:1000px;height:680px}.md{left:80px;top:215px;width:880px;height:730px}
.mag{left:694px;top:532px;width:287px}.ttl{left:50px;top:140px;font-size:80px}.rw{left:50px;width:980px;padding:0 34px}.rw b{margin-right:20px}
'''
