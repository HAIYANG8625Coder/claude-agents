#!/bin/bash
# Worked example: the real EP6 edit list (《凌晨三点的K线》第六集 · 旧雨), 1:45.
# Clips: k1 airport, k2 condo, k3 café entrance, x1/x2/x3 Xiaoyu at the table,
# h1/h2/h3 Chen Hao at the table, x3p pickup of one line, a1 Arif at the window.
source ./build-lib.sh
printf '凌晨三点的K线' > t1.txt;  printf '第六集 · 旧雨' > t2.txt;  printf '下一集 · 霾' > e2.txt
printf '周六下午 · 吉隆坡国际机场' > l1.txt;  printf '下午 4:00 · 孟沙' > l2.txt
printf '陈浩' > b1.txt;  printf '我到吉隆坡了。' > b2.txt;  printf '你妈给了我你的地址。' > b3.txt

# cold open: the two sharpest lines, then the title
seg h2 0.6 3.9                     # 汇鑫的事，不是你的错。
seg x3 0.0 1.5                     # 签字的人是我。
black 0.5
black 2.4 "$(title_card t1.txt t2.txt)"

# story
seg k1 0 12.08 "$(lab l1.txt)"     # multi-shot: arrivals, typing, close-up
seg k2 0 8.08 "$(bubble b1.txt b2.txt b3.txt 4.2 7.6)"
seg k3 0 8.08 "$(lab l2.txt)"
seg x1 0 1.6                       # 我妈叫你来的。
seg h1 0 2.3                       # 她担心你，叫我带你回家。
seg x1 2.0 3.6                     # Xiaoyu listening (covers his long pause)
seg h1 4.8 10.4                    # 我自己也想见你。两年了……
seg x1 8.8 12.0                    # 因为如果我打电话，我就走不了了。
seg h1 13.2 15.08                  # ……是因为别人吗？
seg x2 0 7.5                       # monologue, first half
jseg h2 4.4 6.4 x2 7.5 9.5         # his worried face over her pause
seg x2 9.5 15.08                   # monologue, second half
seg h2 0.6 4.3                     # 汇鑫的事，不是你的错。
seg x3 0.0 3.0                     # 签字的人是我。
seg x3 3.0 6.1                     # USB insert (trimmed before a dissolve at 6.2 s)
# question with a stumbled syllable (7.93-8.27 s) removed, over him looking at the USB
ffmpeg -y -loglevel error -i x3.mp4 -filter_complex \
  "[0:a]atrim=6.75:7.93,asetpts=PTS-STARTPTS[a];[0:a]atrim=8.27:9.3,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1" q.wav
wseg h3 2.6 q.wav                  # 你还在做证券律师吗？
seg h3 0 1.7                       # ……是啊。
seg x3p 0.8 6.4                    # pickup: 那我需要你。不是前未婚夫，是律师。
seg h3 5.4 10.08                   # 你一点都没变。连声招呼都不好好打。
seg a1 0 10.08                     # ending hook: Arif walks into the rain
black 3.0 "$(end_card t1.txt e2.txt)"
finish
# then: ./mix.sh cut.mov score.mp3 5.3 ep6-zh.mp4 -2     (title card starts at 5.3 s)
