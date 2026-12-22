"""Mix a product-intro video's sound: voice + looped background music + sound effects at scene changes.

  python3 -I product_intro_mix.py <video folder> [--bgm assets/bgm-src.wav] [--vol 0.11] [--out assets/mix.wav]

Also mixes preset K videos (anim.json): with "voice": false there is no vo.wav, so the music plays alone at 0.7.
Preset K extras in anim.json: "music" (a list of parts stitched at scene starts, e.g. a driving track for the journey,
a calm one under the history, a building one with its own ending for the finale; writes assets/music-bed.wav and the
beat grid assets/beats.json for B(t)), and per scene "hits": [["phrase", "impact-bass-1"]]. With a voice and a
"music" plan, the music sits at 0.32 and a sidechain compressor ducks it under every word.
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
# preset K (science-explainer's science_anim.py) has no voice by default: anim.json instead of intro.json, music only, louder
# preset L (news-brief's news_brief.py) uses brief.json, with the same per-scene "sfx" as intro.json
cfgf = next((os.path.join(D, f) for f in ("intro.json", "brief.json") if os.path.exists(os.path.join(D, f))), os.path.join(D, "anim.json"))
novoice = not os.path.exists(os.path.join(D, "assets", "vo.wav"))  # also a "voice": true preview before the take
if novoice and not json.load(open(cfgf)).get("voice", True) and "--vol" not in sys.argv:
    vol = 0.7
elif novoice and not json.load(open(cfgf)).get("voice", True) is False and not os.path.exists(os.path.join(D, "intro.json")):
    print("no assets/vo.wav yet: mixing music and effects only, for the preview")
cfg = json.load(open(cfgf))
plan = cfg.get("music") if cfgf.endswith("anim.json") else None
for need in ([] if novoice else [os.path.join(D, "assets", "vo.wav")]) + ([] if plan else [bgm]):
    if not os.path.exists(need):
        sys.exit("missing %s (see the docstring for how to get the music)" % need)

timing = json.load(open(os.path.join(D, "timing.json")))
scenes = json.load(open(cfgf))["scenes"]
starts = [l["start"] for l in timing["lines"]]
if cfgf.endswith("anim.json"):  # a 样片 built with science_anim.py --upto N has only the first N scenes
    scenes = scenes[:len(starts)]
if len(starts) != len(scenes):
    sys.exit("timing.json has %d scenes, intro.json %d: record or build the take first" % (len(starts), len(scenes)))
T = timing["total"]

A0 = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
# ---- preset K extras ---------------------------------------------------------------------------------------
import math, re, struct
def decode(f, sr=8000):
    raw = subprocess.run([ff, "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return struct.unpack("<%dh" % (len(raw) // 2), raw)
def beat_grid(f, a, b):
    """Beat times (in the file's own time, between a and b) from onset autocorrelation, tempo 85-150 BPM."""
    x = decode(f); hop = 80  # 10 ms
    env = [math.sqrt(sum(v * v for v in x[i:i + hop]) / hop) for i in range(0, len(x) - hop, hop)]
    on = [0.0] + [max(0.0, env[i] - env[i - 1]) for i in range(1, len(env))]
    lo, hi = int(a * 100), min(len(on), int(b * 100))
    seg = on[lo:hi]
    lag = max(range(40, 71), key=lambda L: sum(seg[i] * seg[i + L] for i in range(len(seg) - L)))
    phase = max(range(lag), key=lambda p: sum(seg[i] for i in range(p, len(seg), lag)))
    return [(lo + i) / 100 for i in range(phase, len(seg), lag)], 6000 / lag

if plan:  # "music": [{"file": "assets/music/x.wav", "at_scene": 0, "from": 0, "vol": 1}, ..., {"file": ..., "at_scene": 11, "end": true}]
    # each part starts at its scene and plays until the next part starts (1.5 s crossfade); "end": true lines the
    # track's own ending up with the end of the video. Writes assets/music-bed.wav and assets/beats.json.
    XF, bed_in, bed_graph, beats_all = 1.5, [], [], []
    for k, part in enumerate(plan):
        f = os.path.join(D, part["file"])
        if not os.path.exists(f): sys.exit("missing music part %s" % f)
        t0 = 0.0 if part.get("at_scene", 0) == 0 else starts[part["at_scene"]] - XF / 2
        t1 = T if k + 1 == len(plan) else starts[plan[k + 1]["at_scene"]] + XF / 2
        dur = len(decode(f)) / 8000 if part.get("end") else None
        src0 = max(0.0, dur - (t1 - t0)) if part.get("end") and dur else float(part.get("from", 0))
        L = t1 - t0
        bed_in += ["-i", f]
        fi = "afade=t=in:d=%s," % (XF if k else 1.0)
        fo = "afade=t=out:st=%.3f:d=%s," % (L - XF, XF) if k + 1 < len(plan) else ""
        ms = int(t0 * 1000)
        bed_graph.append("[%d]%s,atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%s%svolume=%s,adelay=%d|%d[p%d]" % (
            k, A0, src0, src0 + L, fi, fo, part.get("vol", 1), ms, ms, k))
        grid, bpm = beat_grid(f, src0, src0 + L)
        beats_all += [round(t0 + g - src0, 3) for g in grid if t0 + 0.3 < t0 + g - src0 < t1 - 0.3]
        print("music part %d: %s from %.1f s, video %.1f-%.1f s, ~%.0f BPM" % (k, os.path.basename(f), src0, t0, t1, bpm))
    bed_graph.append("".join("[p%d]" % k for k in range(len(plan))) + "amix=inputs=%d:normalize=0:duration=longest,atrim=0:%s[o]" % (len(plan), T))
    bgm = os.path.join(D, "assets", "music-bed.wav")
    subprocess.run([ff, "-y", "-loglevel", "error"] + bed_in + ["-filter_complex", ";".join(bed_graph), "-map", "[o]", "-ar", "44100", bgm], check=True)
    json.dump(sorted(beats_all), open(os.path.join(D, "assets", "beats.json"), "w"))
    if "--vol" not in sys.argv and cfg.get("voice"):
        vol = 0.32  # loud in the gaps; the sidechain below pulls it down under every word

# "hits": [["phrase", "impact-bass-1"], ...] on a scene: an effect exactly when the phrase is said
def phrase_time(phrase):
    td = os.path.join(D, timing.get("take_dir", ".voice-heygen-full"))
    wf = os.path.join(td, "words.aligned.json")
    words = json.load(open(wf if os.path.exists(wf) else os.path.join(td, "words.json")))
    N = lambda t: re.sub(r"[^\w]", "", t.lower())
    stream, pos = "", []
    for w in words:
        for ch in N(w["text"]): stream += ch; pos.append(w["start_time"])
    i = stream.find(N(phrase))
    if i < 0: sys.exit("hit phrase not said: %r" % phrase)
    return pos[i]
# ------------------------------------------------------------------------------------------------------------

VOL = {"impact-bass-1": 0.3, "pop": 0.5, "ping": 0.5, "glitch-1": 0.35, "glitch-2": 0.35, "glitch-3": 0.35}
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

for s_ in scenes:
    for phrase, name in s_.get("hits", []):
        fx.append((name, phrase_time(phrase) - 0.03))
A = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
voice_in = ["-f", "lavfi", "-t", str(T), "-i", "anullsrc=r=44100:cl=stereo"] if novoice else ["-i", os.path.join(D, "assets", "vo.wav")]
args = [ff, "-y", "-loglevel", "error"] + voice_in + (["-i", bgm] if plan else ["-stream_loop", "-1", "-i", bgm])
duck = bool(plan) and not novoice  # preset K with a voice: the music dips under every word and swells in the pauses
graph = ["[0]%s%s" % (A, ",asplit[v][vk]" if duck else "[v]"),
         "[1]%s,atrim=0:%s,volume=%s,afade=t=in:d=1,afade=t=out:st=%s:d=2%s" % (A, T, vol, max(0, T - 2), "[m0]" if duck else "[m]")]
if duck:
    graph.append("[m0][vk]sidechaincompress=threshold=0.015:ratio=5:attack=20:release=450[m]")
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
