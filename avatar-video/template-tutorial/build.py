"""Tutorial builder (full lesson 16:9, short 9:16). Everything comes from content.py.

  python3 build.py script   -> script.json (for the voice) and SCRIPT.md (for approval)
  python3 build.py          -> seg/ch<N>/index.html, one project per chapter, timed by timing.json
timing.json: first article-explainer/scripts/preview_timing.py (estimate, no voice), later voice-video/scripts/build_vo.py.
The build stops if the voice and content.py differ by one character."""
import html, json, os, random, re, shutil, sys
import content as C
H = os.path.dirname(os.path.abspath(__file__)); E = html.escape; FPS = 30
S, CH = C.S, C.CH; TALL = C.FORMAT == "9:16"; W, HT = (1080, 1920) if TALL else (1920, 1080)
BLUE, ORANGE, PURPLE, GREEN = "#3b6fb6", "#c2571a", "#7a4fb0", "#2e8b57"   # me, the program, the model, tools: same in every video

def read(s):
    for a, b in C.SAY_AS.items(): s = s.replace(a, b)
    return s
assert len(CH) - 1 <= (4 if TALL else 8), "too many chapters for the bar: at most 4 in 9:16, 8 in 16:9"
S = [tuple(x) + ((),) * (5 - len(x)) for x in S]      # the 5th part (marks) is optional
for n, (ch, t, cl, pc, mk) in enumerate(S):
    assert 0 <= ch < len(CH) and cl and (n == 0 or ch >= S[n - 1][0]), f"scene {n + 1}: chapter {ch} is out of order or has no name in CH"

if sys.argv[1:] == ["script"]:
    json.dump([{"ch": s[0], "say": read("".join(s[2]))} for s in S], open(os.path.join(H, "script.json"), "w"), ensure_ascii=False, indent=1)
    md = [f"# {C.TITLE}\n"]
    for n, (ch, t, cl, _, _) in enumerate(S):
        if n == 0 or S[n - 1][0] != ch: md.append(f"\n## {ch} {CH[ch] or '开场'}\n")
        md.append(f"**卡片 {n + 1}{'：' + t if t else ''}**  \n" + "".join(cl) + "\n")
    open(os.path.join(H, "SCRIPT.md"), "w").write("\n".join(md)); print(len(S), "cards -> script.json, SCRIPT.md"); sys.exit()

# ---- pictures: each returns html. data-c="k": the element pops in at clause k. @@file from to x y w h@@: a clip from clips/ ----
P, FX, UID = {}, [], [0]          # FX: extra movement of the current card, functions of (card start, clause times, card end) -> js lines
def pic(f): P[f.__name__[2:]] = f; return f
@pic
def p_hook(a, b, c): return f'<div class="hook"><b>{E(a)}</b><b class="o" data-c="{c}">{E(b)}</b></div>'
@pic
def p_map(icons):
    assert len(icons) == len(CH) - 1, "map needs one icon per chapter"
    return '<div class="grid">' + "".join(f'<div class="card" data-c="{i + 1}"><span class="e">{e}</span><b>{i + 1}　{E(CH[i + 1])}</b></div>' for i, e in enumerate(icons)) + "</div>"
@pic
def p_chat(items):
    tag = {"me": "我", "bad": "✗ 太笼统", "ai": "AI", "ask": "它在问你"}
    return '<div class="chat">' + "".join(f'<div class="bub {w}" data-c="{c}">' + (f"<i>{tag[w]}</i>" if w in tag else "") + f"{E(t)}</div>" for w, t, c in items) + "</div>"
@pic
def p_cards(items, src=""):      # (emoji, title, small text, clause)
    return '<div class="row">' + "".join(f'<div class="card" data-c="{c}"><span class="e">{e}</span><b>{E(t)}</b>' + (f"<em>{E(s)}</em>" if s else "") + "</div>" for e, t, s, c in items) + "</div>" + p_src(src)
@pic
def p_vs(l, r):                  # (title, [(line, clause)], clause) for each side
    return '<div class="row two">' + "".join(f'<div class="panel" data-c="{c}" style="border-color:{k}"><b style="background:{k}">{E(t)}</b>' + "".join(f'<p data-c="{lc}">{E(x)}</p>' for x, lc in ls) + "</div>" for (t, ls, c), k in ((l, "#6b7280"), (r, ORANGE))) + "</div>"
@pic
def p_rows(items, src=""): return '<div class="rows">' + "".join(f'<div data-c="{c}"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b, c in items) + "</div>" + p_src(src)
@pic
def p_files(items, pill, src=""):   # (file name, clause), (yellow line, clause)
    return '<div class="row two">' + "".join(f'<div class="file" data-c="{c}"><i>{E(n.rsplit(".", 1)[-1])}</i><b>{E(n)}</b></div>' for n, c in items) + f'</div><div class="pill" data-c="{pill[1]}">{E(pill[0])}</div>' + p_src(src)
@pic
def p_term(lines, src):          # (text, colour h|g|y|"", clause): real output only, say where it is from
    return '<div class="term">' + "".join(f'<p class="{k}" data-c="{c}">{E(t) or "&nbsp;"}</p>' for t, k, c in lines) + "</div>" + p_src(src)
@pic
def p_clip(file, label, c=0, box=None):   # a real screen recording: clips/<file>.mp4, shown from clause c to the end of the card
    x, y, w, h = box or ((60, 560, 960, 720) if TALL else (260, 232, 1400, 630))
    return f"@@{file} {c} end {x} {y} {w} {h}@@" + p_src(label)
@pic
def p_html(raw): return raw      # anything else: positioned boxes with data-c="k"
@pic
def p_end(question, nxt, c): return f'<div class="endq" data-c="0">💬 {E(question)}</div><div class="next" data-c="{c}"><em>{"完整教程在主页" if TALL else "下一集"}</em><b>{E(nxt)}</b></div>'
@pic
def p_loop(m, t, a, b, end):
    return (f'<div class="node" style="left:200px;background:{PURPLE}" data-c="{m[2]}"><b>{E(m[0])}</b>{E(m[1])}</div><div class="node" style="left:1300px;background:{GREEN}" data-c="{t[2]}"><b>{E(t[0])}</b>{E(t[1])}</div>'
            f'<svg class="ov" viewBox="0 0 1920 1080"><g data-c="{a[1]}"><path d="M650 400H1250" stroke="{PURPLE}" stroke-width="10"/><path d="M1240 376l44 24-44 24z" fill="{PURPLE}"/></g><g data-c="{b[1]}"><path d="M1270 580H680" stroke="{GREEN}" stroke-width="10"/><path d="M684 556l-44 24 44 24z" fill="{GREEN}"/></g></svg>'
            f'<div class="lab" style="top:316px;color:{PURPLE}" data-c="{a[1]}">{E(a[0])}</div><div class="lab" style="top:600px;color:{GREEN}" data-c="{b[1]}">{E(b[0])}</div><div class="pill" data-c="{end[1]}">🔁 {E(end[0])}</div>')
@pic
def p_seq(a, b, items):          # who talks to whom: ("left"|"right" = who sends, label, clause); arrows stay
    A, B, y0, dy, hw = (230, 850, 680, 104, 340) if TALL else (420, 1500, 372, 80, 380); assert len(items) <= 7, "seq: at most 7 arrows on one card"
    bot = y0 + dy * len(items) - 20; o = f'<path d="M{A} {y0 - 72}V{bot}M{B} {y0 - 72}V{bot}" stroke="#a89878" stroke-width="6" stroke-dasharray="14 12"/>'; lab = ""
    for i, (who, l, c) in enumerate(items):
        y = y0 + i * dy; left = who == "left"; k = BLUE if left else ORANGE; f, t = (A + 10, B - 40) if left else (B - 10, A + 40); d = 1 if left else -1
        o += f'<g data-c="{c}"><path d="M{f} {y}H{t}" stroke="{k}" stroke-width="7"/><path d="M{t} {y - 16}l{30 * d} 16 {-30 * d} 16z" fill="{k}"/></g>'
        lab += f'<div class="sl" style="left:{A + 20}px;width:{B - A - 40}px;top:{y - (72 if TALL else 58)}px;color:{k}" data-c="{c}">{E(l)}</div>'
    h = lambda x, k, t: f'<div class="head" style="left:{x - hw // 2}px;width:{hw}px;top:{y0 - 152}px;background:{k}">{E(t)}</div>'
    return h(A, BLUE, a) + h(B, ORANGE, b) + f'<svg class="ov" viewBox="0 0 {W} {HT}">{o}</svg>{lab}'
KIND = {"我": BLUE, "程序": ORANGE, "模型": PURPLE, "工具": GREEN}
@pic
def p_flow(items, src=""):       # steps with arrows: (who: 我|程序|模型|工具|"", title, small text, clause)
    assert len(items) <= 5, "flow: at most 5 steps"; o = ""
    for i, (who, t, sm, c) in enumerate(items):
        o += (f'<s data-c="{c}">{"↓" if TALL else "→"}</s>' if i else "") + f'<div class="st" data-c="{c}" style="border-color:{KIND.get(who, "#2b2620")}">' + (f'<i style="background:{KIND[who]}">{who}</i>' if who else "") + f"<b>{E(t)}</b>" + (f"<em>{E(sm)}</em>" if sm else "") + "</div>"
    return f'<div class="flow">{o}</div>' + p_src(src)
@pic
def p_tree(items, src=""):       # folder tree: (depth 0,1,2.., name, note, clause); a name ending in / is a folder
    assert len(items) <= 8, "tree: at most 8 rows"
    pitch, y0, h0 = (106, -34, 76) if TALL else (78, -28, 60); o = ""
    for i, (d, t, x, c) in enumerate(items):
        up = next((i - j for j in range(i - 1, -1, -1) if items[j][0] <= d), 1) - 1     # rows between this item and its last sister or parent
        o += f'<div class="tr" data-c="{c}" style="margin-left:{d * (56 if TALL else 90)}px">' + (f'<s style="top:{y0 - up * pitch}px;height:{h0 + up * pitch}px"></s>' if d else "") + f'<b>{"📁" if t.endswith("/") else "📄"} {E(t)}</b>' + (f"<em>{E(x)}</em>" if x else "") + "</div>"
    return f'<div class="tree">{o}</div>' + p_src(src)
def cells(t): return sum(1.66 if ord(c) > 0x2e7f else 1 for c in t)     # width in Menlo letters
@pic
def p_code(name, lines, result, src):   # lines: (code, clause or None); a line lights up during its clause. result: (text, clause), shown beside the code
    room = 38 if TALL else 47; assert len(lines) <= 10, "code: at most 10 lines on one card"
    for t, _ in lines: assert cells(t) <= room, f"code line is too long ({cells(t):.0f}, room for {room}): {t}"
    UID[0] += 1; u = UID[0]
    def fx(t0, at, end):
        o = []
        for i, (_, c) in enumerate(lines):
            if c is None: continue
            assert c < len(at), f"code: a line waits for clause {c}"; off = at[c + 1] if c + 1 < len(at) else end
            o.append(f'tl.to("#k{u}_{i}",{{backgroundColor:"#ffd45c",color:"#22262e",duration:.2}},{at[c]:.3f});')
            if off < end: o.append(f'tl.to("#k{u}_{i}",{{backgroundColor:"rgba(255,212,92,0)",color:"#dfe3ea",duration:.2}},{off:.3f});')
        return o
    FX.append(fx)
    return (f'<div class="code"><h2>{E(name)}</h2>' + "".join(f'<p id="k{u}_{i}"><i>{i + 1}</i>{E(t) or "&nbsp;"}</p>' for i, (t, _) in enumerate(lines)) + "</div>"
            + '<div class="res"><h2>运行结果</h2>' + "".join(f'<p data-c="{c}">{E(t)}</p>' for t, c in result) + "</div>" + p_src(src))
@pic
def p_tidy(files, big, c, label):   # moving opening: (file name, folder) pairs fly into their folders; counts come from the list
    fold = sorted({d for _, d in files}, key=lambda d: -sum(x == d for _, x in files)); assert 2 <= len(files) <= 36 and len(fold) <= 6, "tidy: 2-36 files, at most 6 folders"
    rnd = random.Random(7); order = files[:]; rnd.shuffle(order); UID[0] += 1; u = UID[0]; cw, chh = 292, 92
    n = len(order); cols = min(3 if TALL else 6, max(2, round((n * (.5 if TALL else 1.8)) ** .5))); x0, y0 = (50, 170) if TALL else (50, 50)
    dx = (W - 2 * x0 - cw) // (cols - 1); rows = -(-n // cols); dy = ((1290 if TALL else 850) - y0 - chh) // max(rows - 1, 1); jx, jy = max(7, (dx - cw) // 3), max(12, (dy - chh) // 3)
    fc = 1 if len(fold) == 1 else 2 if TALL or len(fold) in (2, 4) else 3; fw, fdx, fy0, fdy = (460, 500, 260, 310) if TALL else (540, 600, 90, 330); fx0 = (W - (fc - 1) * fdx - fw) // 2
    place = lambda k: (fx0 + (k % fc) * fdx, fy0 + (k // fc) * fdy); chips, mv = "", []
    def short(t):
        o = ""
        for ch in t:
            if sum(27 if ord(x) > 127 else 16.5 for x in o + ch) > 160: return o + "…"
            o += ch
        return o
    for i, (f, d) in enumerate(order):
        x = max(16, min(x0 + (i % cols) * dx + rnd.randint(-jx, jx), W - cw - 16)); y = max(20, y0 + (i // cols) * dy + rnd.randint(-jy, jy)); r = rnd.randint(-8, 8); a, b = place(fold.index(d))
        st, _, ext = f.rpartition(".") if "." in f else (f, "", "?")
        chips += f'<div class="chip" id="m{u}_{i}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)"><b style="background:{["#3b6fb6", "#a85f12", "#2e8b57", "#7a4fb0", "#b8458b", "#6b7280"][fold.index(d)]}" data-layout-allow-occlusion data-layout-allow-overlap>{E(ext[:4].upper())}</b><span data-layout-allow-occlusion data-layout-allow-overlap>{E(short(st))}</span></div>'
        mv.append((i, r, a + fw // 2 - cw // 2 - x, b + 120 - chh // 2 - y))
    def fx(t0, at, end):
        o = [f'tl.fromTo("#d{u}_{k}",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.3,ease:"back.out(1.6)"}},{t0 + .35 + k * .05:.3f});' for k in range(len(fold))]
        for i, r, a, b in mv:
            z = t0 + .5 + i * max(.008, min(.05, (at[c] - t0 - 1.15) / len(mv)))     # the last file lands before the headline
            o.append(f'tl.fromTo("#m{u}_{i}",{{x:0,y:0,rotation:{r}}},{{x:{a},y:{b},rotation:0,duration:.5,ease:"power2.inOut"}},{z:.3f});tl.to("#m{u}_{i}",{{scale:.25,opacity:0,duration:.16}},{z + .42:.3f});')
        return o
    FX.append(fx)
    return "".join(f'<div class="fd" id="d{u}_{k}" style="left:{place(k)[0]}px;top:{place(k)[1]}px;width:{fw}px"><i></i><b data-layout-allow-occlusion>{E(d)}</b><em data-layout-allow-occlusion>{sum(x == d for _, x in files)} 个</em></div>' for k, d in enumerate(fold)) + f'<div data-layout-allow-overlap>{chips}</div><div class="pill" data-c="{c}">{E(big)}</div>' + p_src(label)
@pic
def p_openclip(file, big, c, label):   # opening with a real recording of the finished thing, and the promise under it
    return p_clip(file, label, 0, (60, 200, 960, 1000) if TALL else (340, 40, 1240, 698)) + f'<div class="pill" data-c="{c}">{E(big)}</div>'
def p_src(s): return f'<div class="src">{E(s)}</div>' if s else ""
P.update(getattr(C, "PICS", {}))  # extra pictures for one video: PICS = {"name": function} in content.py

# ---- times: the start of every clause, from the words of the voice (or the estimate) ----
TM = json.load(open(os.path.join(H, "timing.json"))); D = os.path.join(H, TM["take_dir"])
words = next(p for p in (os.path.join(D, "words.aligned.json"), os.path.join(D, "words.json")) if os.path.exists(p))
TOK = [(c.lower(), w["start_time"]) for w in json.load(open(words)) for c in w["text"] if c.isalnum()]; pos = 0
def start(c):
    global pos
    u = [x.lower() for x in read(c) if x.isalnum()]; got = [t for t, _ in TOK[pos:pos + len(u)]]
    assert u and got == u, f"voice and content.py differ at: {c} (voice has: {''.join(got)}). Run `build.py script` and make the voice again"
    t = TOK[pos][1]; pos += len(u); return t
fr = lambda x: round(round(x * FPS) / FPS, 4)
T = [[start(c) for c in s[2]] for s in S]; assert pos == len(TOK), "the voice says more than content.py"
CUT = [0] + [fr(a[0] - .12) for a in T[1:]] + [fr(TM["total"])]     # a card changes just before its first word
SEG = {}
for n, s in enumerate(S): SEG.setdefault(s[0], CUT[n])
END = {c: ([v for v in SEG.values() if v > SEG[c]] + [CUT[-1]])[0] for c in SEG}

out, uid = {c: ["", [], "", []] for c in SEG}, 0
for n, (ch, title, cl, pc, marks) in enumerate(S):
    assert pc[0] in P, f"card {n + 1}: no picture called {pc[0]}"
    assert n == 0 or pc[0] not in ("tidy", "openclip", "hook"), f"card {n + 1}: {pc[0]} is an opening, first card only"
    assert not (TALL and pc[0] == "loop"), f"card {n + 1}: {pc[0]} is 16:9 only; use flow or seq"
    FX.clear(); base = SEG[ch]; t0 = CUT[n] - base; end = CUT[n + 1] - base; at = [max(a - base, t0) for a in T[n]]; js = out[ch][1]; vids = []
    def cut(m):
        f, a, b, x, y, w, h = m.group(1).split(); a = at[int(a)]; b = end if b == "end" else at[int(b)]
        assert os.path.exists(os.path.join(H, "clips", f + ".mp4")), f"card {n + 1}: clips/{f}.mp4 is missing"
        vids.append(f'<video class="clip rec" id="v{n}_{len(vids)}" src="assets/{f}.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="2" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></video>'); return ""
    def tag(m):
        global uid
        uid += 1; s = m.group(0); k = int(re.search(r'data-c="(\d+)"', s)[1]); assert k < len(at), f"card {n + 1}: an item waits for clause {k}, the last one is {len(at) - 1}"
        js.append(f'tl.fromTo("#e{uid}",{{opacity:0,y:36}},{{opacity:1,y:0,duration:.35,ease:"back.out(1.5)"}},{at[k]:.3f});'); return s[:-1] + f' id="e{uid}">'
    inner = re.sub(r'<[a-z]+ [^<>]*data-c="\d+"[^<>]*>', tag, re.sub("@@(.*?)@@", cut, P[pc[0]](*pc[1:])))
    for f in FX: js.extend(f(t0, at, end))
    for kind, text, k in marks:        # ("hl"|"ring"|"focus", words on an item, clause); focus None = everything back
        assert kind in ("hl", "ring", "focus") and k < len(at), f"card {n + 1}: wrong mark {(kind, text, k)}"
        if text is None: js.append(f'mark("focus","#s{n}",null,{k},{at[k]:.3f});'); continue
        hit = [m.start() for m in re.finditer(re.escape(E(text)), inner)]; assert len(hit) == 1, f"card {n + 1}: mark text {text!r} is there {len(hit)} times, it must be there once"
        ids = re.findall(r'<([a-z]+) [^<>]*data-c="(\d+)"[^<>]* id="(e\d+)">', inner[:hit[0]]); assert ids and ids[-1][0] != "g", f"card {n + 1}: {text!r} is not on an item that can be marked"
        assert int(ids[-1][1]) <= k, f"card {n + 1}: {text!r} is marked before it appears"
        js.append(f'mark("{kind}","#s{n}","#{ids[-1][2]}",{k},{at[k] + (.4 if int(ids[-1][1]) == k and kind != "focus" else 0):.3f});')
    bar = "" if n == 0 else '<div class="chs">' + "".join(f'<span class="{"on" if i == ch else "done" if i < ch else ""}">{i} {E(CH[i])}</span>' for i in range(1, len(CH))) + "</div>"
    out[ch][0] += f'<div class="clip sc" id="s{n}" data-start="{t0:.3f}" data-duration="{end - t0:.3f}" data-track-index="1">{bar}' + (f"<h1>{E(title)}</h1>" if title else "") + f"{inner}</div>\n" + "".join(vids)
    for k, c in enumerate(cl):
        a, b = (t0 if k == 0 else at[k]), (at[k + 1] if k + 1 < len(cl) else end)
        out[ch][2] += f'<div class="clip cap" id="c{n}_{k}" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="3"><span>{E(c.rstrip("，。："))}</span></div>\n'
    out[ch][3].append(round(end - .15, 2))
css = open(os.path.join(H, "style.css")).read() + (open(os.path.join(H, "style-short.css")).read() if TALL else "")
shutil.rmtree(os.path.join(H, "seg"), ignore_errors=True)
for ch, (body, js, caps, marks) in out.items():
    D = os.path.join(H, "seg", f"ch{ch}"); os.makedirs(D + "/assets"); total = round(END[ch] - SEG[ch], 4); nl = "\n"
    for f in ("package.json", "hyperframes.json"): shutil.copy(os.path.join(H, f), D)
    for f in set(re.findall('src="assets/([^"]+)"', body)): shutil.copy(os.path.join(H, "clips", f), D + "/assets")
    json.dump(marks, open(D + "/marks.json", "w"))
    open(D + "/index.html", "w").write(f'''<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={HT}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{HT}">
{body}{caps}</div><script>
const tl=gsap.timeline({{paused:true}});let dim={{}};
function mark(kind,card,id,k,t){{
  if(kind=="hl")return tl.to(id+","+id+".tr>b",{{backgroundColor:"#ffd45c",color:"#2b2620",duration:.25}},t);
  if(kind=="ring")return tl.fromTo(id,{{boxShadow:"0 0 0 0px #c62f22"}},{{boxShadow:"0 0 0 12px #c62f22",duration:.3,ease:"back.out(2)",immediateRender:false}},t);
  const el=id&&document.querySelector(id),out=[];
  if(el)for(const e of document.querySelectorAll(card+" [data-c]"))if(+e.dataset.c<k&&e!==el&&!e.contains(el)&&!el.contains(e)&&!out.some(p=>p.contains(e)))out.push(e);
  const back=(dim[card]||[]).filter(e=>!out.includes(e)),now=out.filter(e=>!(dim[card]||[]).includes(e));
  if(back.length)tl.to(back,{{opacity:1,duration:.25}},t);if(now.length)tl.to(now,{{opacity:.3,duration:.25}},t);dim[card]=out;
}}
{nl.join(js)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>''')
    print(f"ch{ch} {total:.2f} s, {len(marks)} cards")
print(f"total {CUT[-1]:.1f} s" + ("  (ESTIMATED times, no voice yet)" if TM.get("preview") else ""))
