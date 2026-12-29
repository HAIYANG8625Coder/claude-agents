#!/usr/bin/env python3
"""Check a 视频号 (WeChat Channels) post file against the form's limits.

Usage: python3 -I check.py <wx-post.md>
  The file has "# 短标题" and "# 描述" sections.
  Checks: short title 6-16 字 (letters, digits and other ASCII count as half),
  only the symbols the form allows, description <= 1000 characters,
  and 1-5 hashtags. Limits read from the form's own errors on 2026-12-29.
Exit code 1 if anything fails.
"""
import re
import sys

ALLOWED = set(" 《》“”\"：:+＋？?%％℃")


def section(text, name):
    m = re.search(r"^# " + name + r"[ \t]*\n(.*?)(?=^# |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


text = open(sys.argv[1], encoding="utf-8").read()
title = section(text, "短标题")
desc = section(text, "描述")
bad = False


def line(label, ok, detail):
    global bad
    bad = bad or not ok
    print("%-10s %-40s %s" % (label, detail, "OK" if ok else "FIX"))


width = sum(0.5 if ord(c) < 128 else 1 for c in title)
line("title", 6 <= width <= 16 and "\n" not in title, "%g 字 (6-16)" % width)
wrong = sorted({c for c in title if not (c.isalnum() or c in ALLOWED)})
line("symbols", not wrong, "not allowed: " + " ".join(map(repr, wrong)) if wrong else "all allowed")
line("desc", 0 < len(desc) <= 1000, "%d / 1000" % len(desc))
tags = re.findall(r"#[^\s#]+", desc)
line("hashtags", 1 <= len(tags) <= 5, "%d (1-5)" % len(tags))

sys.exit(1 if bad else 0)
