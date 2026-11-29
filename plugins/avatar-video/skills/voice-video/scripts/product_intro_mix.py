"""Mix a product-intro video's sound: voice + looped background music + sound effects at scene changes.

  python3 -I product_intro_mix.py <video folder> [--bgm assets/bgm-src.wav] [--vol 0.11] [--out assets/mix.wav]

Reads assets/vo.wav, timing.json (scene start times) and intro.json. A scene can ask for a sound effect at its
start with "sfx": "whoosh" (any file name in HyperFrames' bundled sfx folder, without .mp3: pop, whoosh,
whoosh-short, whoosh-cinematic, glitch-1, sparkle, ping, chime, click, impact-bass-1, riser, ...).
If no scene names one, the preset J default is used: pop on the hook, whoosh on the 2nd quarter of the scenes,
sparkle on the second-to-last scene, ping on the last. The hook always gets a pop unless scene 0 says "sfx": "none".

The music: the default is HeyGen catalog track fd9688e1 ("light discreet upbeat background music, warm
tech-creative mood", 82 s), used on the Muse video. Its download link expires, so fetch it fresh with the HeyGen
MCP (search_audio_sounds, query "light discreet upbeat background music, warm tech-creative mood", pick id
fd9688e1...) and save it as assets/bgm-src.wav. It loops under the voice at --vol (0.11), fades in over 1 s and
out over the last 2 s. Then run product_intro.py again so index.html plays assets/mix.wav.
"""
import json, os, shutil, subprocess, sys

D = sys.argv[1]
def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
bgm = os.path.join(D, opt("--bgm", "assets/bgm-src.wav"))
vol = float(opt("--vol", "0.11"))
out = os.path.join(D, opt("--out", "assets/mix.wav"))

def find_up(rel):
    d = os.path.abspath(D)
    while d != "/":
        p = os.path.join(d, rel)
        if os.path.exists(p): return p
        d = os.path.dirname(d)
ff = find_up("node_modules/@ffmpeg-installer/darwin-arm64/ffmpeg") or shutil.which("ffmpeg")
sfx_dir = find_up("node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx")
if not ff or not sfx_dir:
    sys.exit("ffmpeg or HyperFrames' sfx folder not found: run npm install in avatar-video/")
for need in (os.path.join(D, "assets", "vo.wav"), bgm):
    if not os.path.exists(need):
        sys.exit("missing %s (see the docstring for how to get the music)" % need)

timing = json.load(open(os.path.join(D, "timing.json")))
scenes = json.load(open(os.path.join(D, "intro.json")))["scenes"]
starts = [l["start"] for l in timing["lines"]]
if len(starts) != len(scenes):
    sys.exit("timing.json has %d scenes, intro.json %d: record or build the take first" % (len(starts), len(scenes)))
T = timing["total"]

VOL = {"pop": 0.5, "ping": 0.5, "glitch-1": 0.35, "glitch-2": 0.35, "glitch-3": 0.35}
fx = []
if any("sfx" in s for s in scenes):
    for i, s in enumerate(scenes):
        name = s.get("sfx") or ("pop" if i == 0 else None)
        if name and name != "none":
            fx.append((name, 0.05 if i == 0 else starts[i] - 0.15))
else:
    n = len(scenes)
    fx = [("pop", 0.05)] + [("whoosh", starts[i] - 0.15) for i in range(max(1, n // 4), n - 2, max(1, n // 4))]
    if n > 2: fx.append(("sparkle", starts[n - 2] - 0.15))
    if n > 1: fx.append(("ping", starts[n - 1] - 0.15))

A = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
args = [ff, "-y", "-loglevel", "error", "-i", os.path.join(D, "assets", "vo.wav"), "-stream_loop", "-1", "-i", bgm]
graph = ["[0]%s[v]" % A, "[1]%s,atrim=0:%s,volume=%s,afade=t=in:d=1,afade=t=out:st=%s:d=2[m]" % (A, T, vol, max(0, T - 2))]
for k, (name, at) in enumerate(fx):
    f = os.path.join(sfx_dir, name + ".mp3")
    if not os.path.exists(f):
        sys.exit("no sound effect %r in %s" % (name, sfx_dir))
    args += ["-i", f]
    ms = int(max(0, at) * 1000)
    graph.append("[%d]%s,adelay=%d|%d,volume=%s[e%d]" % (k + 2, A, ms, ms, VOL.get(name, 0.45), k))
graph.append("[v][m]" + "".join("[e%d]" % k for k in range(len(fx))) +
             "amix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.84[o]" % (len(fx) + 2))
args += ["-filter_complex", ";".join(graph), "-map", "[o]", "-ar", "44100", out]
subprocess.run(args, check=True)
print("wrote %s · music %s at %.2f · %d effects: %s" % (out, os.path.basename(bgm), vol, len(fx),
      ", ".join("%s %.1fs" % (n, t) for n, t in fx)))
