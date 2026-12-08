#!/usr/bin/env python3
"""EP1 v2 (classic Chinese look): join Seedance 1080p shots per script clip, lay voices
(at fixed times so each line lands on its shot), music, burned English subtitles, end card."""
import json, os, re, subprocess

W = "/workspace"
SH = f"{W}/v2/shots"
OUT = f"{W}/v2/build"
FONT = f"{W}/fonts/Fredoka-SemiBold.ttf"
for d in (OUT, f"{OUT}/txt"):
    os.makedirs(d, exist_ok=True)

# clip -> (shots, [(voice key, subtitle, speaker N/C, start or None)])
CLIPS = [
    (["s01"], [("c01_n", "Long, long ago, in the land of Aolai by the Eastern Sea, there stood Flower-Fruit Mountain. And on its very top sat a magic stone.", "N", None)]),
    (["s02a", "s02b"], [("c02_n", "For thousands of years, the stone soaked up the sun and the moon. Then... CRACK! Out came a stone egg. The wind blew on it, and it became a little stone monkey!", "N", None),
                        ("c02_m", "Achoo! ...Hello, world!", "C", None)]),
    (["s03a", "s03b", "s03c"], [("c03_e1", "Where is that bright light coming from?", "C", 0.5),
                                ("c03_t", "Your Majesty! A stone monkey was born on Flower-Fruit Mountain!", "C", 4.3),
                                ("c03_e2", "Things below are born from heaven and earth. Nothing strange. Let him be.", "C", 9.4)]),
    (["s04a", "s04b"], [("c04_n", "The stone monkey could walk, run and jump. He played with the other monkeys, ate sweet fruit, and splashed in the cool stream on hot days.", "N", None),
                        ("c04_l", "Mmm! Yummy peaches!", "C", None)]),
    (["s05a", "s05b"], [("c05_n", "One day, the monkeys followed the stream to see where it began... and found a giant waterfall!", "N", None),
                        ("c05_a", "Good water! Good water!", "C", None),
                        ("c05_g", "Whoever can go through and come back safe shall be our king!", "C", 10.4)]),
    (["s06"], [("c06_a", "Who will go? Who will go?", "C", None),
               ("c06_m", "I'll go in! I'll go in! One, two, three... jump!", "C", None)]),
    (["s07a", "s07b"], [("c07_m", "No water in here! An iron bridge... stone beds, stone bowls! \"Flower-Fruit Mountain, Blessed Land. Water Curtain Cave, Cave of Heaven!\"", "C", 0.5)]),
    (["s08"], [("c08_m", "Great luck! Great luck! There's a whole home in there, safe from wind and rain. Follow me! Follow me!", "C", None),
               ("c08_l", "Wheee!", "C", None)]),
    (["s09"], [("c09_n1", "The monkeys kept their promise. They bowed down and made him their king.", "N", None),
               ("c09_a", "Long live the Great King!", "C", None),
               ("c09_n2", "And he named himself the Handsome Monkey King.", "N", None)]),
    (["s10a", "s10b"], [("c10_n", "Hundreds of happy years went by.", "N", 0.4),
                        ("c10_l", "Great King, why are you crying?", "C", None),
                        ("c10_m", "We are happy now. But one day we will grow old, and the King of the Underworld will take us away.", "C", None)]),
    (["s11a", "s11b"], [("c11_g", "Only the Buddhas, Immortals and Sages never grow old. They live on faraway magic mountains.", "C", 0.4),
                        ("c11_m", "Then I'll find them, and learn their secret!", "C", None),
                        ("c11_n", "He built a raft, and his friends brought fruit for the journey.", "N", None)]),
    (["s12a", "s12b"], [("c12_a", "Goodbye, Great King! Come back soon!", "C", 0.5),
                        ("c12_n", "All alone, the Monkey King sailed across the great sea. Who will teach him? Find out next time, on Journey to the West!", "N", None)]),
]
END = ("end_n", "N")
LEAD, GAP, TAIL = 0.6, 0.35, 0.5
FS = 58  # subtitle font size at 1080p


def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {cmd}\n{r.stderr[-3000:]}")
    return r.stdout


def dur(p):
    return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {p}").strip())


def chunks(text, maxlen=62):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'])', text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and len(out[-1]) + len(p) + 1 <= maxlen and len(p) < 22:
            out[-1] += " " + p
        elif len(p) > maxlen * 1.6:
            buf = ""
            for s in re.split(r'(?<=,)\s+', p):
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
    if len(lines) > 2:
        half = len(chunk) // 2
        cut = chunk.rfind(" ", 0, half + 8)
        lines = [chunk[:cut], chunk[cut + 1:]]
    return lines


n_txt = 0


def txtfile(s):
    global n_txt
    n_txt += 1
    p = f"{OUT}/txt/t{n_txt}.txt"
    open(p, "w").write(s)
    return p


def subs_filters(subs):
    f = []
    for s, e, text, spk in subs:
        rws = rows(text)
        col = "white" if spk == "N" else "0xFFE27A"
        for i, r in enumerate(rws):
            y = f"h-{80 + 76 * (len(rws) - 1 - i)}-text_h"
            f.append(f"drawtext=fontfile={FONT}:textfile={txtfile(r)}:fontsize={FS}:fontcolor={col}:"
                     f"borderw=6:bordercolor=0x2a1608:shadowx=3:shadowy=3:shadowcolor=0x000000@0.5:"
                     f"x=(w-text_w)/2:y={y}:enable='between(t,{s:.2f},{e:.2f})'")
    return f


timeline = []
names = []
for i, (shots, lines) in enumerate(CLIPS, 1):
    n = f"c{i:02d}"
    if os.path.exists(f"{OUT}/{n}.json"):
        timeline.append(json.load(open(f"{OUT}/{n}.json"))); names.append(n); continue
    # join shots -> one clip, normalised to 1920x1080 24fps
    ins = " ".join(f"-i {SH}/{s}.mp4" for s in shots)
    norm = ";".join(f"[{k}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1,setpts=PTS-STARTPTS[v{k}]" for k in range(len(shots)))
    cat = "".join(f"[v{k}]" for k in range(len(shots)))
    run(f"ffmpeg -nostdin -v error -y {ins} -filter_complex \"{norm};{cat}concat=n={len(shots)}:v=1:a=0[o]\" -map [o] "
        f"-c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p {OUT}/{n}_raw.mp4")
    vlen = dur(f"{OUT}/{n}_raw.mp4")
    t, placed, subs = LEAD, [], []
    for key, text, spk, start in lines:
        wav = f"{W}/vox/{key}.wav"
        d = dur(wav)
        st = start if start is not None else t
        placed.append((wav, st))
        cs = chunks(text)
        tot = sum(len(c) for c in cs)
        cur = st
        for c in cs:
            cd = d * len(c) / tot
            subs.append((cur, cur + cd - 0.05, c, spk))
            cur += cd
        t = st + d + GAP
    need = t - GAP + TAIL
    length = max(vlen, need)
    vf = []
    if need > vlen + 0.05:
        vf.append(f"tpad=stop_mode=clone:stop_duration={need - vlen:.2f}")
    if i == 1:
        for txt, size, y in (("Journey to the West", 120, 90), ("Episode 1 · The Stone Monkey Is Born", 60, 245)):
            vf.append(f"drawtext=fontfile={FONT}:textfile={txtfile(txt)}:fontsize={size}:fontcolor=0xFFF4D6:"
                      f"borderw=7:bordercolor=0x5a2a0a:x=(w-text_w)/2:y={y}:"
                      f"alpha='if(lt(t,0.8),0,if(lt(t,1.6),(t-0.8)/0.8,if(lt(t,5.2),1,if(lt(t,6),(6-t)/0.8,0))))'")
    vf += subs_filters(subs)
    open(f"{OUT}/{n}.vf", "w").write(",".join(vf))
    run(f"ffmpeg -nostdin -v error -y -i {OUT}/{n}_raw.mp4 -filter_script:v {OUT}/{n}.vf -t {length:.2f} "
        f"-c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p {OUT}/{n}.mp4")
    ins = " ".join(f"-i {w}" for w, _ in placed)
    mix = ";".join(f"[{k}]adelay={int(st*1000)}|{int(st*1000)}[a{k}]" for k, (_, st) in enumerate(placed))
    lab = "".join(f"[a{k}]" for k in range(len(placed)))
    run(f"ffmpeg -nostdin -v error -y {ins} -f lavfi -t {length:.2f} -i anullsrc=r=44100:cl=stereo "
        f"-filter_complex \"{mix};{lab}[{len(placed)}]amix=inputs={len(placed)+1}:normalize=0:duration=longest,atrim=0:{length:.2f}\" "
        f"-ar 44100 -ac 2 {OUT}/{n}.wav")
    names.append(n)
    rec = {"clip": n, "shots": shots, "video": round(vlen, 2), "length": round(length, 2),
           "lines": [(k, round(st, 2)) for (k, *_), (_, st) in zip(lines, placed)]}
    json.dump(rec, open(f"{OUT}/{n}.json", "w")); timeline.append(rec)
    print("done", n, flush=True)
    if os.environ.get("ONE"):
        raise SystemExit(0)

# End card: last frame of s12b, softened, with text + narration
wav = f"{W}/vox/end_n.wav"
d = dur(wav)
length = max(8.0, d + 1.6)
vf = ["scale=1920:1080", "loop=loop=-1:size=1", "fps=24", "boxblur=8", "eq=brightness=-0.15", f"trim=0:{length:.2f}", "setpts=PTS-STARTPTS"]
for txt, size, y, col in (("Think about it:", 68, 230, "0xFFE27A"), ("When was a time YOU were brave?", 84, 320, "white"),
                          ("New words today", 60, 540, "0xFFE27A"), ("brave   ·   waterfall   ·   promise", 86, 630, "white")):
    vf.append(f"drawtext=fontfile={FONT}:textfile={txtfile(txt)}:fontsize={size}:fontcolor={col}:borderw=7:"
              f"bordercolor=0x2a1608:x=(w-text_w)/2:y={y}")
run(f"ffmpeg -nostdin -v error -y -sseof -0.2 -i {SH}/s12b.mp4 -vf \"{','.join(vf)}\" -an -t {length:.2f} "
    f"-c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p {OUT}/end.mp4")
run(f"ffmpeg -nostdin -v error -y -i {wav} -f lavfi -t {length:.2f} -i anullsrc=r=44100:cl=stereo -filter_complex "
    f"\"[0]adelay=600|600[v];[v][1]amix=inputs=2:normalize=0:duration=longest,atrim=0:{length:.2f}\" -ar 44100 -ac 2 {OUT}/end.wav")
names.append("end")
timeline.append({"clip": "end", "length": round(length, 2)})

open(f"{OUT}/v.txt", "w").write("".join(f"file '{OUT}/{x}.mp4'\n" for x in names))
open(f"{OUT}/a.txt", "w").write("".join(f"file '{OUT}/{x}.wav'\n" for x in names))
run(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {OUT}/v.txt -c copy {OUT}/video.mp4")
run(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {OUT}/a.txt -c:a pcm_s16le {OUT}/voice.wav")
total = dur(f"{OUT}/voice.wav")
run(f"ffmpeg -nostdin -v error -y -i {OUT}/voice.wav -i {W}/vo/music.mp3 -filter_complex "
    f"\"[1]aresample=44100,apad,atrim=0:{total:.2f},volume=0.30,afade=t=in:d=1.5,afade=t=out:st={total-4:.2f}:d=4[m];"
    f"[0]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=500[md];"
    f"[v2]volume=1.6[vv];[vv][md]amix=inputs=2:normalize=0,alimiter=limit=0.95\" -ar 44100 -ac 2 {OUT}/mix.wav")
run(f"ffmpeg -nostdin -v error -y -i {OUT}/video.mp4 -i {OUT}/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k "
    f"-shortest -movflags +faststart {W}/v2/ep1-stone-monkey-v2.mp4")
json.dump(timeline, open(f"{OUT}/timeline.json", "w"), indent=1)
print("total", round(total, 2))
for x in timeline:
    print(x)
