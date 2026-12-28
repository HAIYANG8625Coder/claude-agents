"""Save a take that HeyGen made but the nested session did not write to disk, so nobody has to make it twice.

Usage: python3 -I recover_take.py <script.json> <take folder> <started: unix time>
heygen_take.sh runs this by itself. It looks only at Claude Code's own session files changed since the take started,
and accepts a response only when its words are exactly the words of script.json.
"""
import json, pathlib, re, sys, urllib.parse, urllib.request

script, out, since = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), float(sys.argv[3])
key = lambda s: "".join(c.lower() for c in s if c.isalnum())
want = key("".join(l["say"] for l in json.loads(script.read_text())))

def walk(o):
    if isinstance(o, str) and o.lstrip()[:1] in ("{", "["):
        try: o = json.loads(o)
        except ValueError: return
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)

root = pathlib.Path.home() / ".claude/projects"
files = [f for pat in ("*/*/tool-results/*", "*/*.jsonl") for f in root.glob(pat) if f.is_file() and f.stat().st_mtime >= since]
for f in sorted(files, key=lambda f: -f.stat().st_mtime):
    text = f.read_text(errors="ignore")
    if "original_words" not in text: continue
    for part in (text.splitlines() if f.suffix == ".jsonl" else [text]):
        found = list(walk(part)) if "original_words" in part else []
        words = next((d["original_words"] for d in found if d.get("original_words")), None)
        url = next((v for d in found for k, v in d.items() if re.search("audio.*url", k, re.I) and isinstance(v, str) and v.startswith("https://")), None)
        if not words or not url or key("".join(w["text"] for w in words)) != want: continue
        host = urllib.parse.urlparse(url).hostname or ""
        if not re.search(r"(^|\.)heygen\.(com|ai)$|^heygen-[\w-]+\.s3[\w.-]*\.amazonaws\.com$", host): sys.exit("not a HeyGen address: " + host)
        audio = urllib.request.urlopen(url, timeout=60).read()
        (out / "full.raw").write_bytes(audio); (out / "words.json").write_text(json.dumps(words, ensure_ascii=False))
        print("recovered the finished take: %d words, %d KB" % (len(words), len(audio) // 1024)); sys.exit()
sys.exit("no finished take to recover")
