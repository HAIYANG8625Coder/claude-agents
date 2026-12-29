"""renders/silent.mp4 + voice + music + effects -> the final MP4.  python3 sound.py <ffmpeg> <out.mp4>"""
import json, re, subprocess, sys
from pathlib import Path
FF, OUT = sys.argv[1:3]; P = json.load(open("music/plan.json")); T, PRE = P["end"], P["preview"]
BED, SFX = (1, 1) if PRE else (.3, .45)            # under the voice, music sits about 17 dB lower
# tunes live in avatar-video/music-library: tunes.json says where each one gets going (start) and its level (vol)
LIB = next((p/"music-library" for p in Path.cwd().parents if (p/"music-library/tunes.json").exists()), Path("music")); TUNES = json.loads((LIB/"tunes.json").read_text()) if (LIB/"tunes.json").exists() else {}
f = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"; a, g, names = ["-i", "renders/silent.mp4"], [], []
def add(path, chain, pre=()): a.extend([*pre, "-i", str(path)]); n = len(names) + 1; g.append(f"[{n}:a]{f},{chain}[a{n}]"); names.append(f"[a{n}]")
miss = set()
for m, s, e in P["beds"]:
    w, d, u = next((x for x in (LIB/f"{m}.mp3", LIB/f"{m}.wav", Path(f"music/{m}.wav")) if x.exists()), LIB/f"{m}.mp3"), e - s, TUNES.get(m, {})
    if w.exists(): add(w, f"atrim=0:{d:.2f},volume={u.get('vol', .36)*BED:.3f},afade=t=in:d=0.2,afade=t=out:st={max(0, d-.7):.2f}:d=0.7,adelay={int(s*1000)}:all=1", ["-stream_loop", "-1", "-ss", str(u.get("start", 0))])
    else: miss.add(w.name)
for n, t, v in P["fx"]:
    w = Path(f"music/{n}.mp3")
    if w.exists(): add(w, f"volume={v*SFX:.3f},adelay={int(t*1000)}:all=1")
    else: miss.add(w.name)
if not PRE: add("assets/vo-paced.wav", "anull")
if miss: print("WARNING missing sounds, left out:", *sorted(miss), "(see references/bun-style.md)")
if not names: sys.exit("no sound files at all")
g.append("".join(names) + f"amix=inputs={len(names)}:normalize=0:duration=longest,alimiter=limit=.84:level=0,apad,atrim=0:{T}[m]")
subprocess.run([FF, "-v", "error", "-y", *a, "-filter_complex", ";".join(g), "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
r = subprocess.run([FF, "-hide_banner", "-i", OUT, "-vf", "blackdetect=d=0.1", "-af", "silencedetect=n=-45dB:d=0.7,volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
print(OUT, re.search(r"Duration: ([\d:.]+)", r)[1], "| peak", re.search(r"max_volume: (.*)", r)[1])
for x in re.findall(r"black_start:\S+|silence_start: \S+", r): print("WARNING", x)
