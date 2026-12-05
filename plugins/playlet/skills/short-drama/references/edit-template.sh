#!/bin/bash
# Edit list template for one episode. Copy to the episode folder in the Buzzy sandbox
# next to build-lib.sh and the clips (<name>.mp4), fill in the times, then run it.
# Times are seconds inside each clip; take them from review.sh word timestamps.
source ./build-lib.sh

# On-screen text (series language)
printf '剧名' > t1.txt                  # series title
printf '第N集 · 标题' > t2.txt          # episode title
printf '下一集 · 下集标题' > e2.txt     # end card
printf '时间 · 地点' > l1.txt           # label for the first location
printf '发信人' > b1.txt; printf '消息第一行' > b2.txt; printf '消息第二行' > b3.txt

# 1. Cold open: the sharpest 2-4 seconds of the episode, then the title
seg h2 0.6 3.9                          # B: sharpest line
seg x3 0.0 1.5                          # A: answer
black 0.5
black 2.4 "$(title_card t1.txt t2.txt)"

# 2. Establishing shots, with a label on the first 3 s of a new location
seg k1 0 12 "$(lab l1.txt)"
seg k2 0 8 "$(bubble b1.txt b2.txt b3.txt 4.2 7.6)"   # phone message shown 4.2-7.6 s

# 3. Dialogue as shot/reverse-shot, cuts every 2-5 s
seg x1 0 1.6                            # A: line
seg h1 0 2.3                            # B: line
seg x1 2.0 3.6                          # A listening (covers B's long pause)
seg h1 4.8 10.4                         # B: next lines
jseg h2 4.4 6.4 x2 7.5 9.5              # B's face over A's pause inside a monologue (J-cut)

# 4. A line with a stumble removed, over the listener's shot
ffmpeg -y -loglevel error -i x3.mp4 -filter_complex \
  "[0:a]atrim=6.75:7.93,asetpts=PTS-STARTPTS[a];[0:a]atrim=8.27:9.3,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1" q.wav
wseg h3 2.6 q.wav

# 5. Pickup clip for one re-done line
seg x3p 0.8 6.4

# 6. Cliffhanger, then the end card
seg a1 0 10
black 3.0 "$(end_card t1.txt e2.txt)"
finish
# then: ./mix.sh cut.mov score.mp3 <seconds where the title card starts> epN.mp4 -2
