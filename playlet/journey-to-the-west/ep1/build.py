#!/usr/bin/env python3
"""Build Journey to the West EP1: clips + voices + music + burned English subtitles + end card."""
import json, os, re, subprocess

W = "/workspace"
FONT = f"{W}/fonts/Fredoka-SemiBold.ttf"
os.makedirs(f"{W}/seg", exist_ok=True)
os.makedirs(f"{W}/txt", exist_ok=True)
os.makedirs(f"{W}/vox", exist_ok=True)

NARR = "N"
# (voice key, subtitle text, speaker type)  speaker type: N = narrator (white), C = character (yellow)
CLIPS = [
    [("c01_n", "Long, long ago, in the land of Aolai by the Eastern Sea, there stood Flower-Fruit Mountain. And on its very top sat a magic stone.", "N")],
    [("c02_n", "For thousands of years, the stone soaked up the sun and the moon. Then... CRACK! Out came a stone egg. The wind blew on it, and it became a little stone monkey!", "N"),
     ("c02_m", "Achoo! ...Hello, world!", "C")],
    [("c03_e1", "Where is that bright light coming from?", "C"),
     ("c03_t", "Your Majesty! A stone monkey was born on Flower-Fruit Mountain!", "C"),
     ("c03_e2", "Things below are born from heaven and earth. Nothing strange. Let him be.", "C")],
    [("c04_n", "The stone monkey could walk, run and jump. He played with the other monkeys, ate sweet fruit, and splashed in the cool stream on hot days.", "N"),
     ("c04_l", "Mmm! Yummy peaches!", "C")],
    [("c05_n", "One day, the monkeys followed the stream to see where it began... and found a giant waterfall!", "N"),
     ("c05_a", "Good water! Good water!", "C"),
     ("c05_g", "Whoever can go through and come back safe shall be our king!", "C")],
    [("c06_a", "Who will go? Who will go?", "C"),
     ("c06_m", "I'll go in! I'll go in! One, two, three... jump!", "C")],
    [("c07_m", "No water in here! An iron bridge... stone beds, stone bowls! \"Flower-Fruit Mountain, Blessed Land. Water Curtain Cave, Cave of Heaven!\"", "C")],
    [("c08_m", "Great luck! Great luck! There's a whole home in there, safe from wind and rain. Follow me! Follow me!", "C"),
     ("c08_l", "Wheee!", "C")],
    [("c09_n1", "The monkeys kept their promise. They bowed down and made him their king.", "N"),
     ("c09_a", "Long live the Great King!", "C"),
     ("c09_n2", "And he named himself the Handsome Monkey King.", "N")],
    [("c10_n", "Hundreds of happy years went by.", "N"),
     ("c10_l", "Great King, why are you crying?", "C"),
     ("c10_m", "We are happy now. But one day we will grow old, and the King of the Underworld will take us away.", "C")],
    [("c11_g", "Only the Buddhas, Immortals and Sages never grow old. They live on faraway magic mountains.", "C"),
     ("c11_m", "Then I'll find them, and learn their secret!", "C"),
     ("c11_n", "He built a raft, and his friends brought fruit for the journey.", "N")],
    [("c12_a", "Goodbye, Great King! Come back soon!", "C"),
     ("c12_n", "All alone, the Monkey King sailed across the great sea. Who will teach him? Find out next time, on Journey to the West!", "N")],
]
END = ("end_n", "Think about it: when was a time YOU were brave? New words today: brave, waterfall, promise.", "N")

LEAD, GAP, TAIL, SRC = 0.7, 0.35, 0.6, 15.0


def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {cmd}\n{r.stderr[-3000:]}")
    return r.stdout


def dur(path):
    return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {path}").strip())


def prep_voice(key):
    """Normalise to 44.1k stereo wav; crowd lines (_a) get two pitch-shifted copies layered in."""
    out = f"{W}/vox/{key}.wav"
    src = f"{W}/vo/{key}.mp3"
    if key.endswith("_a"):
        run(f"ffmpeg -v error -y -i {src} -filter_complex "
            f"\"[0]aresample=44100,asplit=3[a][b][c];"
            f"[b]asetrate=44100*1.18,aresample=44100,atempo=0.85,adelay=70|70,volume=0.8[b2];"
            f"[c]asetrate=44100*0.86,aresample=44100,atempo=1.16,adelay=140|140,volume=0.7[c2];"
            f"[a][b2][c2]amix=inputs=3:normalize=0,volume=0.8\" -ac 2 -ar 44100 {out}")
    else:
        run(f"ffmpeg -v error -y -i {src} -ac 2 -ar 44100 {out}")
    return out, dur(out)


def chunks(text, maxlen=62):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'])|\s+—\s+', text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and len(out[-1]) + len(p) + 1 <= maxlen and len(p) < 22:
            out[-1] += " " + p
        elif len(p) > maxlen * 1.6:
            sub = re.split(r'(?<=,)\s+', p)
            buf = ""
            for s in sub:
                if buf and len(buf) + len(s) + 1 > maxlen:
                    out.append(buf); buf = s
                else:
                    buf = (buf + " " + s).strip()
            if buf:
                out.append(buf)
        else:
            out.append(p)
    return out


def rows(chunk, width=40):
    words, lines, cur = chunk.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) > 2:  # rebalance into two rows
        half = len(chunk) // 2
        cut = chunk.rfind(" ", 0, half + 8)
        lines = [chunk[:cut], chunk[cut + 1:]]
    return lines


txt_n = 0


def drawtexts(subs, title=False):
    """subs: list of (start, end, text, speaker). Returns drawtext filter chain."""
    global txt_n
    f = []
    for (s, e, text, spk) in subs:
        rws = rows(text)
        color = "white" if spk == "N" else "0xFFE27A"
        for i, r in enumerate(rws):
            txt_n += 1
            p = f"{W}/txt/t{txt_n}.txt"
            open(p, "w").write(r)
            y = f"h-{58 + 52 * (len(rws) - 1 - i)}-text_h"
            f.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize=40:fontcolor={color}:"
                     f"borderw=4:bordercolor=0x2a1608:shadowx=2:shadowy=2:shadowcolor=0x000000@0.5:"
                     f"x=(w-text_w)/2:y={y}:enable='between(t,{s:.2f},{e:.2f})'")
    return f


timeline = []
voice_tracks = []
for i, lines in enumerate(CLIPS, 1):
    n = f"c{i:02d}"
    t = LEAD
    placed, subs = [], []
    for key, text, spk in lines:
        wav, d = prep_voice(key)
        placed.append((wav, t))
        cs = chunks(text)
        total = sum(len(c) for c in cs)
        cur = t
        for c in cs:
            cd = d * len(c) / total
            subs.append((cur, cur + cd - 0.05, c, spk))
            cur += cd
        t += d + GAP
    length = max(SRC, t - GAP + TAIL)
    extra = max(0.0, length - SRC)
    vf = [f"trim=0:{SRC}", "setpts=PTS-STARTPTS", "scale=1280:720:force_original_aspect_ratio=decrease",
          "pad=1280:720:(ow-iw)/2:(oh-ih)/2", "fps=24"]
    if extra > 0:
        vf.append(f"tpad=stop_mode=clone:stop_duration={extra:.2f}")
    if i == 1:  # title card
        for txt, size, y in (("Journey to the West", 84, 70), ("Episode 1 · The Stone Monkey Is Born", 42, 175)):
            txt_n += 1
            p = f"{W}/txt/t{txt_n}.txt"
            open(p, "w").write(txt)
            vf.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize={size}:fontcolor=0xFFF4D6:"
                      f"borderw=5:bordercolor=0x5a2a0a:x=(w-text_w)/2:y={y}:"
                      f"alpha='if(lt(t,0.8),0,if(lt(t,1.6),(t-0.8)/0.8,if(lt(t,5.2),1,if(lt(t,6),(6-t)/0.8,0))))'")
    vf += drawtexts(subs)
    open(f"{W}/seg/{n}.vf", "w").write(",".join(vf))
    run(f"ffmpeg -v error -y -i {W}/clips/{n}.mp4 -filter_script:v {W}/seg/{n}.vf -an "
        f"-t {length:.2f} -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p {W}/seg/{n}.mp4")
    # voice track for this clip
    ins = " ".join(f"-i {w}" for w, _ in placed)
    mix = ";".join(f"[{k}]adelay={int(st*1000)}|{int(st*1000)}[v{k}]" for k, (_, st) in enumerate(placed))
    labels = "".join(f"[v{k}]" for k in range(len(placed)))
    run(f"ffmpeg -v error -y {ins} -f lavfi -t {length:.2f} -i anullsrc=r=44100:cl=stereo "
        f"-filter_complex \"{mix};{labels}[{len(placed)}]amix=inputs={len(placed)+1}:normalize=0:duration=longest,"
        f"atrim=0:{length:.2f}\" -ar 44100 -ac 2 {W}/seg/{n}.wav")
    timeline.append({"clip": n, "length": round(length, 2), "extended": round(extra, 2),
                     "subs": [(round(s, 2), round(e, 2), c) for s, e, c, _ in subs]})

# End card: frozen last frame of c12 (softened) + text + narration
wav, d = prep_voice(END[0])
length = max(8.0, d + 1.6)
card = [("Think about it:", 46, 150, "0xFFE27A"), ("When was a time YOU were brave?", 56, 215, "white"),
        ("New words today", 40, 360, "0xFFE27A"), ("brave   ·   waterfall   ·   promise", 58, 420, "white")]
vf = ["select='eq(n,0)'", "scale=1280:720:force_original_aspect_ratio=decrease", "pad=1280:720:(ow-iw)/2:(oh-ih)/2",
      "loop=loop=-1:size=1", "fps=24", "boxblur=6", "eq=brightness=-0.12", f"trim=0:{length:.2f}", "setpts=PTS-STARTPTS"]
for txt, size, y, col in card:
    txt_n += 1
    p = f"{W}/txt/t{txt_n}.txt"
    open(p, "w").write(txt)
    vf.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize={size}:fontcolor={col}:borderw=5:"
              f"bordercolor=0x2a1608:x=(w-text_w)/2:y={y}")
run(f"ffmpeg -v error -y -sseof -0.2 -i {W}/clips/c12.mp4 -vf \"{','.join(vf)}\" -an -t {length:.2f} "
    f"-c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p {W}/seg/end.mp4")
run(f"ffmpeg -v error -y -i {wav} -f lavfi -t {length:.2f} -i anullsrc=r=44100:cl=stereo -filter_complex "
    f"\"[0]adelay=600|600[v];[v][1]amix=inputs=2:normalize=0:duration=longest,atrim=0:{length:.2f}\" "
    f"-ar 44100 -ac 2 {W}/seg/end.wav")
timeline.append({"clip": "end", "length": round(length, 2)})

# Concatenate video and voice
names = [f"c{i:02d}" for i in range(1, 13)] + ["end"]
open(f"{W}/seg/v.txt", "w").write("".join(f"file '{W}/seg/{x}.mp4'\n" for x in names))
open(f"{W}/seg/a.txt", "w").write("".join(f"file '{W}/seg/{x}.wav'\n" for x in names))
run(f"ffmpeg -v error -y -f concat -safe 0 -i {W}/seg/v.txt -c copy {W}/seg/video.mp4")
run(f"ffmpeg -v error -y -f concat -safe 0 -i {W}/seg/a.txt -c:a pcm_s16le {W}/seg/voice.wav")
total = dur(f"{W}/seg/voice.wav")

# Music under voice, ducked; final mix
run(f"ffmpeg -v error -y -i {W}/seg/voice.wav -i {W}/vo/music.mp3 -filter_complex "
    f"\"[1]aresample=44100,apad,atrim=0:{total:.2f},volume=0.30,afade=t=in:d=1.5,"
    f"afade=t=out:st={total-4:.2f}:d=4[m];"
    f"[0]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=500[md];"
    f"[v2]volume=1.6[vv];[vv][md]amix=inputs=2:normalize=0,alimiter=limit=0.95\" "
    f"-ar 44100 -ac 2 {W}/seg/mix.wav")
run(f"ffmpeg -v error -y -i {W}/seg/video.mp4 -i {W}/seg/mix.wav -map 0:v -map 1:a -c:v copy "
    f"-c:a aac -b:a 192k -shortest -movflags +faststart {W}/ep1-stone-monkey-final.mp4")
json.dump(timeline, open(f"{W}/seg/timeline.json", "w"), indent=1)
print("total", total)
for x in timeline:
    print(x["clip"], x["length"], x.get("extended", ""))
