#!/usr/bin/env python3
"""Voice + optional quiet music + a soft pop on every light-up -> assets/mix.wav. Run in the video folder after build.py:
     python3 -I <skill>/scripts/mix.py [music file]"""
import json, os, subprocess, sys, glob
def up(p):                                                  # find a path in this folder or any folder above it
    d = os.getcwd()
    while True:
        g = glob.glob(os.path.join(d, p))
        if g: return g[0]
        if d == os.path.dirname(d): sys.exit('STOP: cannot find ' + p)
        d = os.path.dirname(d)
F = up('node_modules/@ffmpeg-installer/*/ffmpeg'); POP = up('.claude/skills/media-use/audio/assets/sfx/pop.mp3')
lit = json.load(open('data/lit.json')); T = json.load(open('timing.json'))['total']; music = sys.argv[1] if len(sys.argv) > 1 else None
af = 'aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo'
c = [F, '-v', 'error', '-y', '-i', 'assets/vo.wav', '-i', POP] + (['-stream_loop', '-1', '-i', music] if music else [])
f = [f'[0]{af},apad,atrim=0:{T}[v]', f'[1]{af},volume=0.16,asplit={len(lit)}' + ''.join(f'[q{i}]' for i in range(len(lit)))]
f += [f'[q{i}]adelay={int(t * 1000)}:all=1[p{i}]' for i, t in enumerate(lit)]
if music: f.append(f'[2]{af},atrim=0:{T},loudnorm=I=-32:TP=-9,aresample=44100,afade=t=in:d=0.4,afade=t=out:st={T - 1.4}:d=1.4[m]')
f.append('[v]' + ('[m]' if music else '') + ''.join(f'[p{i}]' for i in range(len(lit))) + f'amix=inputs={len(lit) + 1 + bool(music)}:normalize=0:duration=first,alimiter=limit=0.8:level=false[o]')
subprocess.run(c + ['-filter_complex', ';'.join(f), '-map', '[o]', '-ar', '44100', 'assets/mix.wav'], check=True)
print('assets/mix.wav', T, 's ·', len(lit), 'pops ·', 'music' if music else 'no music')
