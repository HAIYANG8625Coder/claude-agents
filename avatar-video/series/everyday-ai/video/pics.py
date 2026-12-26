"""Extra 16:9 pictures for this series, on top of template-tutorial/build.py. k = the clause that brings an item in."""
import html
E = html.escape
SRC = "示例，内容是编的"
def src(s=SRC): return f'<div class="src">{E(s)}</div>'
def ring(text, rings):      # rings: (phrase, k): a red frame drawn round words that are already there
    t = E(text)
    for p, k in rings:
        assert t.count(E(p)) == 1, p
        t = t.replace(E(p), f'<span class="phr">{E(p)}<u data-c="{k}" data-layout-ignore></u></span>')
    return t
def doc(no, text, rings, lines, s=SRC):      # a clause on paper, plain words under it
    return (f'<div class="paper"><b>{E(no)}</b><p>{ring(text, rings)}</p></div><div class="plain n{len(lines)}">'
            + "".join(f'<div data-c="{k}">{E(t)}</div>' for t, k in lines) + "</div>" + src(s))
def ask(step, parts, s=SRC):                 # one message to copy; "!" at the start = yellow
    return (f'<div class="msg"><i>{E(step)}</i>' + "".join(f'<p data-c="{k}"{" class=y" if t[0] == "!" else ""}>{E(t.lstrip("!"))}</p>' for t, k in parts) + "</div>" + src(s))
def three(n, what, k1, k2, pill):            # n traps, then the three messages
    return ('<div class="pits">' + "".join(f'<b data-c="0">{E(what)}</b>' for _ in range(n)) + f'</div><div class="says">' + "".join(f'<b data-c="{k1}">第{x}句</b>' for x in "一二三")
            + f'</div><div class="pill" data-c="{k2}">{E(pill)}</div>' + src())
def redact(title, items, k):                 # (label, value): a black bar covers the value at clause k
    return (f'<div class="form"><h2>{E(title)}</h2>' + "".join(f'<div><b>{E(a)}</b><span>{E(v)}<u data-c="{k}" data-layout-ignore></u></span></div>' for a, v in items) + "</div>" + src())
def calc(terms, total, note, s=SRC):         # terms: (sign, number, label, k)
    return ('<div class="calc">' + "".join((f'<s data-c="{k}">{E(sg)}</s>' if sg else "") + f'<div data-c="{k}"><b>{E(n)}</b><em>{E(l)}</em></div>' for sg, n, l, k in terms)
            + f'</div><div class="tot" data-c="{total[2]}"><em>{E(total[0])}</em><b>{E(total[1])}</b></div>' + (f'<div class="nt" data-c="{note[1]}">{E(note[0])}</div>' if note else "") + src(s))
def table(head, rows, s=SRC, w=None):        # rows: (cells, k, "" | "y" | "bad")
    g = f'style="grid-template-columns:{w or " ".join(["1fr"] * len(head))}"'
    return (f'<div class="tb n{len(rows)}"><div class="h" {g}>' + "".join(f"<b>{E(x)}</b>" for x in head) + "</div>"
            + "".join(f'<div class="r {c}" {g} data-c="{k}">' + "".join(f"<span>{E(x)}</span>" for x in r) + "</div>" for r, k, c in rows) + "</div>" + src(s))
def ba(old, new, k, foot, fk):               # before and after of one sentence
    return (f'<div class="ba"><div class="old"><i>原来</i><p>{E(old)}</p></div><div class="new" data-c="{k}"><i>改后</i><p>{E(new)}</p></div></div><div class="pill" data-c="{fk}">{E(foot)}</div>' + src())
def cal(months, amount, k, ask_, ak, foot, fk):
    return ('<div class="cal">' + "".join(f'<div><h2>{E(m)}</h2>' + (f'<b data-c="{k}">{E(amount)}</b>' if on else "<i>没有</i>") + "</div>" for m, on in months)
            + f'</div><div class="nt" style="top:640px" data-c="{ak}">{E(ask_)}</div><div class="pill" data-c="{fk}">{E(foot)}</div>' + src())
def rule(a, b, q, k=1, qk=3):                # the one sentence to remember, then the question
    return f'<div class="rule"><p data-c="0">{E(a)}</p><p class="o" data-c="{k}">{E(b)}</p></div><div class="copy" data-c="2">📋 三句话的原文，在评论区</div><div class="endq" data-c="{qk}">💬 {E(q)}</div>'
def talk(items, s=SRC):                      # like chat, with the example label
    tag = {"me": "小满", "bad": "✗ 太笼统", "ai": "AI", "ask": "它在问你"}
    return '<div class="chat">' + "".join(f'<div class="bub {w}" data-c="{c}">' + (f"<i>{tag[w]}</i>" if w in tag else "") + f"{E(t)}</div>" for w, t, c in items) + "</div>" + src(s)
def last(a, b, k=1):                         # end of a short: the sentence to remember, the prompts, the full lesson
    return f'<div class="rule"><p data-c="0">{E(a)}</p><p class="o" data-c="{k}">{E(b)}</p></div><div class="copy" data-c="2">📋 三句话的原文，在评论区</div><div class="endq" data-c="3">▶ 完整教程在主页</div>'
def clips(label, size, *parts):              # recordings one after another: size = (columns, rows) of termclip.py, parts = (clip, from clause, to clause or "end")
    w = 1640; h = round(w * (size[1] * 46 + 28) / (size[0] * 20))
    if h > 624: w, h = round(w * 624 / h), 624
    return "".join(f"@@{f} {a} {b} {(1920 - w) // 2} {232 + (624 - h) // 2} {w} {h}@@" for f, a, b in parts) + src(label)
def slot(letter, what):                      # a place kept for a recording that is not made yet; replace with clips() before the real render
    return f'<div class="paper" style="top:300px;height:440px;display:flex;flex-direction:column;justify-content:center;text-align:center;border-style:dashed"><b>🎬 镜头 {E(letter)}</b><p>{E(what)}</p></div>' + src("草稿：这里换成真实录屏")
PICS = {f.__name__: f for f in (doc, ask, three, redact, clips, slot, calc, table, ba, cal, rule, talk, last)}
