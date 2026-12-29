---
name: tutorial
description: Make a beginner tutorial (小白教程) in Michael's cloned voice where the viewer ends with one thing that works - a 16:9 full lesson plus a 9:16 short cut from the same real demo, with a course map, hand-drawn cream cards or the lively bun style (包子风格: drawn bun and computer characters, zooms, metaphors, music), real screen recordings, separate Xiaohongshu and YouTube covers, and scheduled posts. Use for the Claude Code 小白教程 series (series 3), its next topic or episode, "make a tutorial / 教程 / 手把手 / 保姆级 / X分钟学会 video", a how-to lesson about a tool, "like the split-bill / bun video", or a short cut from a lesson. Not for explaining one article or paper (article-explainer), a product intro (voice-video) or everyday science (science-explainer).
---

# Tutorial (小白教程, style preset M)

What this makes: one lesson as two videos, a full lesson (16:9) and a short (9:16, 60-90 s), built on one real demo. It started as series 3 topic 1 (2026-12-24). Series plan, calendar and go/stop numbers: `avatar-video/series/SERIES3-PLAN.md`. Why these rules: `avatar-video/series/SERIES3-OPTIMIZATION.md`.

Rules marked **[testing]** come from other channels and from series 1 and 2 data. No series 3 number has confirmed them yet. When 72 h numbers are read, update the table in step 9: keep, change or delete each one.

Folders: `$T` = `avatar-video/template-tutorial`, `$A` = `.claude/skills/article-explainer/scripts`, `$V` = `.claude/skills/voice-video/scripts`. Run from the repo root with Node on the PATH: `export PATH="$HOME/.local/node/bin:$PATH"`. Voice setup: `voice-video` step 0.

**Two looks.** Ask nothing if the choice is clear; otherwise recommend one and say why.
- **Cream cards** (preset M, the rest of this file): long lessons with chapters, code and screen recordings, and their 9:16 shorts.
- **Bun style** (preset N, 包子风格): a lively lesson of 1-4 minutes, vertical 9:16 first (Michael's choice for phones), 16:9 from the same voice, with drawn characters, zooms, metaphors and music by section (opening tune chosen for the content, not the same one every time). **Read `references/bun-style.md`**; it replaces steps 3-7 below.

Flow: **topic → real demo → first 10 seconds (approve) → script + cards (approve) → voice → app recording (if any) → render (approve) → covers + post texts (approve) → schedule → comments → numbers.** The full lesson goes first, then the short through the same steps. Never make the voice before script and cards are approved. Never post without his yes on the exact video, texts, platforms and time. After each approval go on to the next step without asking again.

## 1. Topic
- One lesson = one thing the viewer has working at the end. Say it in one sentence; if you can't, the topic is too big: split it.
- **Title [testing]:** what they will be able to do + a time + who it is for (`15分钟学会Claude Code小白版`). No `第N集`; the series name goes in the 合集 or playlist. At most 20 characters on Xiaohongshu. A time in the title is the time to do it, not the video's length; it must be true.
- **AI topic: read the AI wiki first** and follow `avatar-video/brand/AI-WIKI.md`. It also says what to add after the video.
- Prices, versions and menu names: look them up on the official page on the day and put the date on the card.

## 2. Real demo, before any script
- Build it in `avatar-video/series/<series>/<topic>/` with invented files, on a **copy**, and keep an untouched original. Save the prompts, every run's output and a `verify.py` that checks the result.
- Every number in the video comes from a saved run. Compute it in code; never retype it from memory.
- Never put real names, ID numbers, keys or company files in a demo. Scan before use.
- If the result differs between runs, say so in the video and the post text.

## 3. First 10 seconds (Michael approves this alone)
**[testing]** 0-3 s: the finished result, moving. 3-10 s: the viewer's own problem, then the promise. Not allowed here: `这是第X集`, `上一集`, a list of questions, a logo. Build it with the `tidy` or `openclip` opening, or a custom one through `PICS`, then send a picture strip (`npx hyperframes snapshot --at 0,0.9,1.3,3` in `seg/ch0`) or a small preview (`PREVIEW=1 bash render.sh`) and wait.

## 4. Script + cards
```bash
F=avatar-video/videos/<YYYY-MM-DD>-<slug>; cp -R avatar-video/template-tutorial $F     # do the same again for the short
# write $F/content.py, then:
python3 $F/build.py script && python3 -I $A/preview_timing.py $F && python3 $F/build.py
CHECK=1 bash $F/render.sh; bash $F/shots.sh                                            # -> review/cards-N.jpg
```
`content.py` holds every word and picture; its header explains the format. Picture types:
- **Openings (first card only):** `tidy` (files fly into folders, counts come from the list), `openclip` (a real recording of the finished thing). `hook` is plain text: only when nothing can move.
- **Everywhere:** `map chat cards vs rows files term code tree flow seq clip html end`; `loop` in 16:9 only.
- **`code`:** each line lights up during its clause, with the result beside it (under it in 9:16). At most 10 lines, 47 letters wide (38 in 9:16). Show code and output from a saved run and name the run in the source line.
- **Marks** on any card, to keep one picture through a longer explanation: `hl` (yellow), `ring` (red frame), `focus` (the rest fades). One mark per clause; `focus` for the main point, `ring` for "look here", `hl` for the thing to remember.

For a picture that isn't there, use `html`, or add a function through `PICS`. Don't edit `build.py` for one video. The chapter bar fits at most 8 chapters in 16:9 and 4 in 9:16.

**Plan the pictures before the cards [testing]** (from 光郡; the table of seven purposes is in `avatar-video/brand/VIBE-MOTION-PLAYBOOK.md`):
- In the script, put a bracket under each line: what the viewer should understand or feel, then what is on screen: `（要相信：真实录屏，放大到按钮）`. Choose the card from that, not from the words in the sentence.
- Change the kind of shot between cards: recording, diagram, prompt, drawn metaphor. This is between ideas; within one idea the picture still grows (rule 3).
- Prompt on screen: show all of it, highlight only the 2-3 lines that matter (`hl`).
- New effect: show a reference and say what moves, or use its exact name. Own or licensed pictures and music only.

**How to teach**
1. Beginner words. The first time a term appears: one plain sentence and one everyday comparison, before it is used.
2. One spoken clause = one caption = one movement. A clause with nothing to move gets cut or gets a picture.
3. The picture grows; don't replace it every sentence. Say who is in it before anything moves.
4. For each idea: everyday picture, diagram, real run, one-line rule.
5. Same colours always: 我 blue, the program orange, 模型 purple, 工具 green.
6. At most two text-only cards in a row. Something visibly works about every 90 seconds.
7. Teach the safe habit too: work on a copy, preview first, check the result, know how to undo.
8. End: a recap, one question, the next lesson. **No date for the next lesson** (topic 1 had to be re-rendered when the date moved).

**Length:** as long as the topic needs; don't cut explanations to hit a time (Michael's rule). Topic 1 was 8:33. A bigger topic becomes two lessons.
**The short:** result in the first 2 s, three steps, one thing to remember, `完整教程在主页`. It must make sense alone.
**For the ear:** numbers as Chinese words; `行代码` is read `航代码` (`SAY_AS`); never read file names aloud; keep token, skill and Agent in English.

Run the `video-reviewer` agent on `script.json`. Then **look at every card yourself**: overlaps, cut words, empty cards, wrong clause. Send `SCRIPT.md` and the `cards-N.jpg` in one message, say nothing is recorded yet, and wait.

## 5. Voice (only after that yes; uses HeyGen credits, say so first)
```bash
python3 -I $A/takes.py split $F
zsh $V/heygen_take.sh $F/parts/ch0            # then ch1, ch2 ... one at a time
python3 -I $A/takes.py merge $F && python3 -I $V/slow_take.py $F 0.92
python3 -I $V/build_vo.py $F --dir .voice-heygen-full-0.92 && python3 $F/build.py
```
A short is one take: `heygen_take.sh $F`, no split or merge. `build.py` stops if the voice and the script differ. You cannot listen: say which words he should check.

## 6. App recording (optional; Michael records)
Claude can't control the Claude app and must not approve its permission prompts. Write `RECORDING.md`: what to open, the exact messages to send, how long to wait, "one take, mistakes are fine". Topic 1's is the model: `avatar-video/series/claude-code-beginner/topic1/RECORDING.md`.
- The raw file shows session names. Keep it out of the repo and never share it.
- Cut with ffmpeg into `clips/<name>.mp4` (30 fps, no sound, `-g 15`), cropped to the part that matters. Pad the end (`tpad=stop_mode=clone:stop_duration=20`) so the clip lasts as long as its card.
- Look at frames of every clip for names, email, other sessions and notifications.
- If the voice describes another run, label the clip `真实录制（另一次运行）· 有剪辑和加速`.

## 7. Render and check
```bash
bash $F/render.sh                              # everything; or: bash render.sh seg/ch3 to redo one chapter
python3 -I $V/qa.py $F
```
Look at `renders/qa.png` and at frames where clips start and end. Fix every check error first. Send the MP4 with SendUserFile, name what to listen for, and wait for his yes.
- **Notes with a time [testing]:** ask for changes as `time · where · what to change`, and whole-video notes apart. Read them back as a list before re-rendering, and change only those.

## 8. Covers, texts, schedule
- **Covers [testing]:** edit `cover/xhs.html` (3:4) and `cover/yt.html` (16:9), then `bash $F/covers.sh`. Big short headline, the product name, one drawing, a `新手小白专用` tag. Xiaohongshu crops a 16:9 cover at the sides, so it always gets its own 3:4 file. Look at both PNGs.
- **Texts:** `x-assistant/xhs-<slug>-post.md` and `yt-<slug>-post.md`. Prompts to copy go in the pinned comments, in order. State: example files, one real run, results differ, AI-cloned voice. Run `humanizer`, then `check.py` for YouTube.
- **Order [testing]:** full lesson first, the short about an hour later on the same evening, on both sites. The short's YouTube description links the lesson (Studio shows the link as soon as the upload starts).
- Give a date only with its reason, and offer the earliest one. Michael asked twice why he had to wait; the dates were only a planning choice.
- Post with `xhs-post` and `youtube-post`, uploaded covers, AI label on, times read back. The lesson is usually over 10 MB: he picks the original file on both upload pages.
- After each post goes live he messages you: check it is public (open it from 笔记管理), then add the comments. The website can only delete a comment, not pin it (checked 2026-12-24): he pins it in the phone app.
- Log in `x-assistant/posts.md` and `avatar-video/videos.md`; "scheduled" until it is live. Then offer to add new sources to the AI wiki.

## 9. Learn from the numbers
At 72 h read, for each Xiaohongshu note: new followers (the number that decides), views, still watching at 5 s, cover click rate, saves. YouTube: views and average view duration. Put them here and in the series plan:

| Rule being tested | Compare with | Topic 1 (posted 24 Dec 2026) | Decision |
|---|---|---|---|
| Result in the first seconds | series 2: 20-33% still watching at 5 s | read 27 Dec | |
| Own covers | series 2: 2.6% cover clicks | read 27 Dec | |
| Beginner topic, no episode number | 0.6 followers per 100 views | read 27 Dec | |
| Lesson + short, one hour apart | no earlier number | read 27 Dec | |
| Bun style (first video approved 28 Dec 2026, not posted yet) | cream lessons 1 and 2: still watching at 5 s, followers | 72 h after posting | |

Topic, look, opening and length changed together, so a better number shows the package works, not which part did it. When Michael corrects something, fix this file, not only the chat. After each video list his changes and sort them: lasting habit (add it here) or only this video (leave it out).
