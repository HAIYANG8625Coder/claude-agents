#!/usr/bin/env python3
"""Build a code Christmas tree: build.py <settings.json> <out-dir>

Settings are merged over assets/defaults.json, so list only what changes.
Writes <out-dir>/index.html, one file with no dependencies.
"""
import html
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
KNOWN = {"url", "theme", "langs", "code", "baubles", "gifts", "themes", "words"}


def fail(message):
    sys.exit(f"build.py: {message}")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    base = json.loads((ASSETS / "defaults.json").read_text(encoding="utf-8"))
    mine = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if set(mine) - KNOWN:
        fail(f"unknown settings: {', '.join(sorted(set(mine) - KNOWN))}")
    cfg = {**base, **mine}

    themes = {**base["themes"], **mine.get("themes", {})}
    if cfg["theme"] not in themes:
        fail(f"unknown theme {cfg['theme']!r}, pick one of {', '.join(themes)}")
    theme = {**base["themes"]["cranberry"], **themes[cfg["theme"]]}
    for key, value in theme.items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            fail(f"theme colour {key} must look like #1a2b3c, got {value!r}")

    if not cfg["langs"]:
        fail("langs needs at least one language")
    words = {}
    for lang in cfg["langs"]:
        given = mine.get("words", {}).get(lang, {})
        extra = set(given) - set(base["words"]["en"])
        if extra:
            fail(f"unknown words in {lang}: {', '.join(sorted(extra))}")
        if lang not in base["words"]:
            missing = set(base["words"]["en"]) - set(given)
            if missing:
                fail(f"language {lang} still needs: {', '.join(sorted(missing))}")
        words[lang] = {**base["words"].get(lang, {}), **given}

    if len(cfg["gifts"]) != 3 or not cfg["baubles"]:
        fail("gifts needs exactly 3 labels, baubles at least 1")
    if cfg["code"] and len(cfg["code"]) < 400:
        fail("code is too short to wrap a tree, use 400+ characters or leave it empty")
    url = cfg["url"]
    if url and not re.fullmatch(r"https://[^\s<>\"]+/", url):
        fail("url must start with https:// and end with /")

    first = words[cfg["langs"][0]]
    page = {k: html.escape(v) for k, v in {**first, **theme}.items() if isinstance(v, str)}
    page["htmlLang"] = html.escape(cfg["langs"][0])
    page["social"] = "\n".join([
        f'<meta property="og:url" content="{html.escape(url)}">',
        f'<meta property="og:image" content="{html.escape(url)}og.png">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]) if url else ""
    data = {"words": words, "theme": theme, "baubles": cfg["baubles"], "gifts": cfg["gifts"], "code": cfg["code"]}
    page["config"] = json.dumps(data, ensure_ascii=False, indent=1).replace("<", "\\u003c")

    template = (ASSETS / "template.html").read_text(encoding="utf-8")
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: page[m[1]], template), encoding="utf-8")
    print(out / "index.html")
    if url:
        print("next: scripts/shoot.sh makes og.png, the picture shown when the link is shared")


main()
