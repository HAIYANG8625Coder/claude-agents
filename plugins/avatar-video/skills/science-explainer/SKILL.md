---
name: science-explainer
description: Make a ~2 min 16:9 animated science explainer (科普动画) that answers one everyday "how does it work?" question (微波炉为什么能热饭, 二维码会被用完吗, GPS 怎么知道你在哪) in Michael's cloned voice. Dark space, gold light, one object followed on one journey, every subtitle moving the picture, music that ducks under the voice. The whole picture is HTML/SVG animation written as code and rendered with HyperFrames, after 许先森Ai's "Vibe知识大赏" videos. Use when Michael asks for a 科普动画 / 科普视频 / 日常原理 / daily concept or science explainer, "how does X work" video, "like 许先森 / Vibe知识大赏 / the microwave video", or names an everyday thing and wants it explained in a video, even if he doesn't name this skill.
---

# Science explainer (科普动画, style preset K)

What this makes: a 16:9 video of about 2 minutes. One everyday question, one object on one journey, Michael's cloned voice, one moving picture per subtitle, stitched music that swells in the pauses, and a few bass hits on the reveals. Nothing is filmed or AI-drawn: every picture is HTML, CSS and SVG animated with GSAP, rendered by HyperFrames.

- **Why it looks and sounds this way:** `avatar-video/brand/SCIENCE-ANIMATION-PLAYBOOK.md` (what made 许先森's fibre video get 59.3K likes, and what our silent v1 got wrong). Read it before the script.
- **Worked example:** `avatar-video/videos/2026-12-06-microwave-v2/` (微波炉, 1:58, published on Xiaohongshu 2026-12-07). Copy its scene ideas freely: zoom into a grain, molecules as compasses, field arrows that flip, a number that counts up, a door mesh, a history card, a steaming bowl.
- **Build details, kit and pitfalls:** `references/build.md`.

Paths: `$K` = `.claude/skills/science-explainer/scripts`, `$S` = `.claude/skills/voice-video/scripts` (shared voice, sync, mix and QA tools). Run from the repo root, with Node on the PATH: `export PATH="$HOME/.local/node/bin:$PATH"`.

## 0. Check the setup (stop and say what's missing)
- `AVATAR-MICHAEL.md` at the repo root has `voice_id` and `pace` (0.92). Never copy the id into a tracked file.
- `avatar-video/node_modules` exists (HyperFrames, ffmpeg). If not: `npm install` in `avatar-video/`.
- The HeyGen MCP is connected (its `create_speech` and `search_audio_sounds` tools are listed). If not, fall back to `zsh $S/heygen_take.sh` for the voice, which uses the CLI's own sign-in.

## 1. Pick the topic
- **An everyday thing with a surprising mechanism** that anyone has touched today: 微波炉, 二维码, GPS, 光纤, 电梯, 冰箱, 降噪耳机, 指纹解锁. Topics with a long chain of causes (economics, finance) lose viewers halfway. AI topics did badly for the creator we learned from (19–155 likes against 59.3K), so for AI, lead with the everyday question, not the technology.
- If Michael gives no topic, offer 3 with a one-line hook each and wait for his pick.
- Check `avatar-video/videos.md` so a topic isn't repeated.
- Start the folder: `python3 -I $K/new_video.py <slug>`.

## 2. Research (RESEARCH.md)
- AI topic only: read the AI wiki first and follow `avatar-video/brand/AI-WIKI.md`.
- Every number, date and name in the script goes into `RESEARCH.md` with its scope and a source link (web search). Write each claim so it is exactly true ("电场每秒翻转约 49 亿次", not "水分子每秒转 49 亿次").
- When sources disagree (the chocolate bar: 1945 or 1946?), the script says less ("二战刚结束") and gives a year only for what is certain (the 1945 patent filing).

## 3. Write the script as a chase (anim.json)
Target 450–550 Chinese characters (about 1:45 of voice at pace 0.92, about 2:00 with pauses), 10–13 scenes. The rules that turned the flat v1 into v2:
1. **Hook in the first second:** "你" + a question against expectation, and the same question on frame 0 as big text (`.pop0`), which is the cover.
2. **One character on one journey:** "我们倒回去，跟上它——", then follow the wave (or the photo, the signal) from start to finish. No side trips: a side question becomes an obstacle on the journey ("它想从门上逃出去——").
3. **Every step is an obstacle, then the fix**, opened with "可…" ("可它们挤得太紧了").
4. **One analogy carried through**, sized to the body (水分子像小小的指南针; 它的一步有十二厘米长).
5. **"——" at the end of a line** pulls the viewer into the next shot.
6. **A slow-down or zoom device** ("放大一千万倍", "放慢 2000 倍") and **the same number at the start and the end** (两分钟 → 两分钟里将近六万亿次).
7. **A short history turn** (who found it, the year, sourced): the music goes calm here.
8. **An emotional last line** that returns to the first image. The question for comments goes in the note text, not on a card.
Format: `【keyword】` shows gold, `〔1945|一九四五〕` shows digits while the voice reads the words, and digits elsewhere are written as the voice should say them (四十九亿, 十二厘米).

## 4. Scenes and beats (scenes.html, beats.js)
- One scene per anim.json scene, its content inside `<div class="cam">` (`"fly": true` flies the camera from scene to scene).
- **Every subtitle starts something moving:** a path draws (`draw`), a number counts (`count`), the camera zooms (`cam`), molecules wobble or flip (`spin`, `tl.to(... yoyo)`), a tag pops (`pop`). Time beats on words with `W("phrase")`, and snap the big ones to the music with `B(W(...))`.
- Fill the frame: the main object takes 60–70% of the width. Keep text off the bottom 180 px (the subtitle band).
- Give every element an id with its scene's prefix (`h0…`, `z3…`): the build stops on duplicate ids.
- Kit classes and helpers: `references/build.md`.

## 5. Preview for approval (script + cards before the voice)
1. **Music:** search the HeyGen catalog (`search_audio_sounds`) for three no-vocal tracks: driving, ~100 BPM, for the journey; calm for the history; building for the finale. Download them at once to `assets/music/` (the links expire) and list them in anim.json `"music"`, each starting at a scene. Put `"hits"` on the 4–5 biggest reveals and `"hold"` seconds on scenes whose picture needs time (the zoom, the big number, the ending: 0.3–2.5 s).
2. Build with a placeholder voice and look at every scene:
   ```bash
   V=avatar-video/videos/<folder>
   python3 -I $K/science_anim.py $V --placeholder
   python3 -I $S/product_intro_mix.py $V
   python3 -I $K/science_anim.py $V --placeholder
   python3 -I $S/sync.py $V --dir .voice-fake --push
   cd $V && npx hyperframes check && npx hyperframes snapshot --at <start+0.4, middle, end-0.4 of every scene>; cd -
   ```
   Read the contact sheets, fix overlaps, empty stages and anything that moves wrong, then check again (2–3 rounds).
3. Render the preview (`npx hyperframes render`), rename it `renders/<slug>-preview-no-voice.mp4`, and send it to Michael with the script table (`SCRIPT.md`). **Wait for his OK.**

## 6. Voice, final build, render
1. **One take** of the whole script: HeyGen `create_speech` (or `create_speech_without_player`) with Michael's `voice_id`, `language: zh`, `withTimestamps: true`, no model (the server picks the free one). Join the scenes' spoken text without spaces. Save the response's `original_words` as `$V/.voice-heygen-full/words.json` and download `audio_url` to `full.raw`. Free model, one call: say before calling it.
2. Pace and timing:
   ```bash
   python3 -I $S/slow_take.py $V 0.92
   python3 -I $S/build_vo.py $V --dir .voice-heygen-full-0.92
   python3 -I $K/science_anim.py $V          # inserts the holds (keeps the original as assets/vo.unheld.wav)
   python3 -I $S/product_intro_mix.py $V     # music at 0.32, ducked under every word, effects and hits
   python3 -I $K/science_anim.py $V
   python3 -I $S/sync.py $V --push
   cd $V && npx hyperframes check && npx hyperframes render; cd -
   python3 -I $S/qa.py $V
   ```
3. Check: the length matches, peak ≤ −1 dB, no gaps, no black frames. Music in the pauses should sit about 6–9 dB under the voice, and the hits no more than about 5 dB over it (measure as in `references/build.md`). Snapshot the frames you changed.
4. Send the MP4 and say what to listen for. Log the version in `avatar-video/videos.md` (`· 16:9 ·`, preset K, length, render path).

## 7. Hand over to Xiaohongshu
After Michael's yes, use the `xhs-post` skill (video note). Make a 720p upload copy under 10 MB: `ffmpeg -i <render> -vf scale=1280:720 -c:v libx264 -crf 30 -preset slow -c:a aac -b:a 96k -movflags +faststart <slug>-xhs.mp4`. The note gets the facts in short sections, a line saying the animation is AI-written code and the voice an AI clone, a real question for the comments, and topics such as #科普 #涨知识 plus the object's own tag. Set 笔记含AI合成内容.
