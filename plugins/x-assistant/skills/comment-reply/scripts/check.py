#!/usr/bin/env python3
"""Check drafted comment replies before they are shown or sent.

Usage: python3 -I check.py <replies.md> [--sent <older.md> ...]

Each reply in the file is one block:
## 1 | tiktok | <video> | <commenter>
> <their comment>
<the reply, on one line>
"""
import re, sys

LIMITS = {"tiktok": 150, "xhs": 300, "wechat": None, "youtube": None}  # None: limit not known
HEAD = re.compile(r"^## +(\d+) *\| *(\S+) *\| *(.+?) *\| *(.+?) *$")


def read(path):
    out, cur, bad = [], None, []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if line.startswith("## "):
            m = HEAD.match(line)
            if not m:
                bad.append(f"line {n}: heading must be '## <n> | <platform> | <video> | <commenter>'")
                cur = None
                continue
            cur = {"n": m[1], "platform": m[2].lower(), "video": m[3], "name": m[4], "comment": [], "reply": []}
            out.append(cur)
        elif cur and line.startswith(">"):
            cur["comment"].append(line[1:].strip())
        elif cur and line.strip():
            cur["reply"].append(line.strip())
    return out, bad


def key(r):
    return r["platform"], r["video"], r["name"], " ".join(r["comment"])


def main(argv):
    if not argv:
        sys.exit(__doc__)
    old = argv[argv.index("--sent") + 1:] if "--sent" in argv else []
    replies, errors = read(argv[0])
    sent = {key(r) for p in old for r in read(p)[0]}
    if not replies:
        errors.append("no replies found")
    seen, nums = set(), set()
    for r in replies:
        text, e, w = " ".join(r["reply"]), [], []
        if r["platform"] not in LIMITS:
            e.append(f"unknown platform (use {', '.join(LIMITS)})")
        limit = LIMITS.get(r["platform"])
        if not text:
            e.append("empty reply")
        if len(r["reply"]) > 1:
            e.append("more than one line: Enter can send a comment early")
        if not r["comment"]:
            e.append("the viewer's comment is missing")
        if limit and len(text) > limit:
            e.append(f"{len(text)} characters, limit {limit}")
        if r["n"] in nums:
            e.append("number used twice")
        if key(r) in seen:
            e.append("same comment answered twice")
        if key(r) in sent:
            e.append("already answered in an earlier file")
        if re.search(r"[—–]|--", text):
            w.append("dash")
        if re.search(r"https?://|www\.", text):
            w.append("link: platforms often hide comments with links")
        if re.search(r"#\S|(^|\s)@\S", text):
            w.append("hashtag or @name")
        if re.search(r"关注我|点个关注|follow me|subscribe|link in bio", text, re.I):
            w.append("asks for a follow")
        if re.search(r"词元|技能", text):
            w.append("keep the English words token and skill")
        nums.add(r["n"]); seen.add(key(r))
        size = f"{len(text)}/{limit}" if limit else str(len(text))
        print(f"#{r['n']:<3}{r['platform']:<8} {size:<8}" + ("ERROR " + "; ".join(e) if e else "OK") + ("  CHECK " + "; ".join(w) if w else ""))
        errors += e
    for b in [x for x in errors if x.startswith("line ") or x == "no replies found"]:
        print("ERROR", b)
    print(f"{len(replies)} replies, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
