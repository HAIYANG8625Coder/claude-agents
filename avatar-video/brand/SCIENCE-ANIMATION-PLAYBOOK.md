# Animated science explainers (科普动画, "Vibe知识大赏" style)

Learned on 2026-12-06 from the Xiaohongshu creator 许先森Ai. We studied two of his hits frame by frame, plus his own 6 min 24 s "how I make these" video. We copy the method, never his topics, scripts, covers or music.

## The account (as seen on 2026-12-06)
- 3,991 followers and 94.7K likes and saves. His first notes date from about 18 Oct 2026. His bio: an AI founder, a one-person company whose staff are all AI.
- His how-to video claims nearly 10 million views and about 30K new followers across all platforms in 8 days. On Xiaohongshu, a single note carries most of it.

| Note | Length | Likes | Saves | Comments |
|---|---|---|---|---|
| 0.07秒跨越太平洋 (photo Shanghai → LA through undersea fibre) | 2:14 | 59.3K | 11.5K | 3,087 |
| 二维码会被用完吗？ | 2:40 | 7,762 | 1,772 | 204 |
| 勾股定理 | – | 3,525 | – | – |
| 你睡着以后大脑在干什么？ | – | 1,771 | – | – |
| GPS 定位原理 | – | 500 | – | – |
| 短视频成瘾机制 (Skinner's pigeon) | – | 392 | – | – |
| 一条微信消息怎么传到对方手机 | – | 155 | – | – |
| 你问 AI 一个问题，它是怎么回答你的 | – | 32 | – | – |
| AI 是怎么画出一张图的 | – | 19 | – | – |
| His own "how I make these" video | 6:24 | 33 | – | – |

**The lesson in the table:** everyday-wonder topics won by 10–1000×. His AI topics and his method video flopped, even with the same style and the same account. The style does not make a note go viral; the topic does.

## What the videos are
- **16:9, 1280×720, 2–3 min.** Dark space or navy background, glowing gold and orange light, a 3D-looking globe, light particles.
- **No voice-over and no face.** The hit notes are music plus on-screen text. A trending, fast, high-pitched track carries the pace. Commenters say it is "we never"; several call it overused, and many ask what it is.
- **Made with code, not editing.** Claude Code with Opus 5.5 writes React scene code (`const Scene = ({ f }) => …`, Remotion-like), with Codex as the alternative. In China, DeepSeek Harness, WorkBuddy or Trae.
- **One subtitle line at a time**, centred low, white, with one keyword in orange (光缆, 放大器, 变亮, 杂质).
- **Cover:** an AI-generated cinematic photo-like image, a two-line title (line 1 white, line 2 yellow, e.g. `0.07秒 / 跨越太平洋`), one small subtitle. The same template on every note, so the grid looks like one series.
- **Series tag:** #Vibe知识大赏 on every note, plus #科普 #涨知识 and 2–3 topic tags.

## Anatomy of the 59.3K hit (光纤, 2:14)
1. 0 s: the globe, Shanghai and LA lit up. Text: "你在上海，给洛杉矶的朋友发了一张照片".
2. 6 s: the number, big and gold: **0.07 秒**, `上海 → 洛杉矶 · 一万多公里`.
3. 12 s: the device that holds the whole video: "我们把这 0.07 秒放慢 2000 倍".
4. 20–80 s: the camera follows one photo ("跟上它！") down into the sea, into the cable ("每一根，都和头发丝一样细"), into the fibre (total internal reflection, light bouncing), colours as separate lanes (WDM), an amplifier every few dozen km where the light "重新变亮".
5. 95 s: the history turn. 高锟 finds the problem was impurities (a glass bar that goes dark after 20 m).
6. 105 s: "终于，到了洛杉矶". The signal reaches a phone.
7. 115 s: the number returns as the recap: `全程用时 0.07 秒`.
8. 124–134 s: zoom out to the globe covered in cables: "如果把它们接成一根——", then "正因为被困住，光才把整个…" (an emotional callback to total internal reflection).

Every sentence has its own moving picture: the picture acts out the sentence.

## His own rules (from his how-to video)
**1. Topic (选题)**
- Open with **"你"** and a **counter-intuitive question** (你在上海发了一张照片，洛杉矶的朋友 0.07 秒就收到了，它是怎么过去的？).
- What works best: 科普, psychology, Nobel-prize discoveries.
- **Keep the causal chain short.** His finance topics (狙击泰铢, 通货膨胀) flopped: 起因 → 政策 → 资本 → 市场 → 汇率 → 危机 → 结局 is too many links, and viewers leave halfway.

**2. Opening (开头)**
- **The first 1 second must hold the viewer.**
- No slow fade in from black (黑屏慢慢亮). Frame 1 is the full picture.
- The first sentence is the counter-intuitive question.

**3. Picture (画面), "the most important one"**
- **一句字幕 = 一个画面变化.** Every subtitle line changes the picture; the picture moves with the words.
- He gives notes like "第 8 秒太暗了" and the AI fixes that scene.
- One style, reused for every topic (光纤, 二维码, 短视频成瘾, 思想解放).

**4 steps to make one**
1. Prepare the AI (Claude Code + Opus 5.5 is his pick).
2. Write a prompt document in two parts: a **general prompt** reused for every video (subtitle size, colours, how long each line stays, how the picture moves) and **this video's content**.
3. **Make a sample first** (先出一个样片), then the full video. A full one takes about 30 min of AI time, and a sample stops the look from drifting.
4. Add music. A popular track works; other tracks are fine too.

Ending of his how-to: "不爆，是常态；爆了，是惊喜".

## What the comments show
- **Wonder** drives the shares ("至今都还觉得手机这个东西很神奇", "没有相关知识看什么都觉得是魔法").
- **Nitpicks drive the comment count.** The top comment (403 likes) says 0.07 s is impossible end to end, and others cite 250–300 ms real China–US latency. The video counts only the light's travel time. That argument helped reach, but it is an accuracy risk we don't take: our numbers must be right and say what they cover.
- Viewers ask "which AI made this?" and "what's the BGM?", which are free follow-up topics.

## What we take for our videos
1. **Topic first.** Pick questions anyone has about something they touch every day. Our "how I built X" topics are the kind that flopped for him (33 likes on his own method video). Keep build stories, but give each one an everyday-question hook, and test a pure 科普 series.
2. **One object on one journey** (a photo, a message, a payment), with a **slowed-down clock** and the **same number at the start and at the end**.
3. **One line, one moving picture.** Our product-intro cards pop chips onto a still card. Move toward scenes where the picture acts out the sentence (a line drawing itself, a packet travelling, a number counting up).
4. **At most 3–4 links in the causal chain.** Cut the rest or make it a second video.
5. **Frame 0 = the full picture plus the question.** We already do this with `pop0`. Never fade in from black.
6. **A fixed cover template and a series tag** on every note of a series, so the profile grid reads as one show.
7. **Sample before full render.** This matches our placeholder preview; keep doing it.
8. **Voice is optional for this format.** His hits had none. Michael's cloned voice is part of his brand, so A/B test: one video with the voice, one with music and text only.
9. **Numbers must be exact and scoped** ("光在光缆里跑的时间约 0.07 秒", not "照片 0.07 秒收到").

## Second pass: music, beats and storytelling (2026-12-06, after our 微波炉 v1)
Michael felt our v1 was weaker than the fibre video in three ways: the music's rhythm, the beats, and how the theory is told. Measured on both videos:

**Music**
| | His fibre video | Our 微波炉 v1 |
|---|---|---|
| Tempo | about 111 BPM, a steady pulse | about 61 BPM (half-time feel) |
| Shape over time | lighter intro (0–15 s) → fuller during the journey (20–50 s) → quieter for the history turn (80–95 s) → back up for the finale (95–130 s) → fade | one 65 s catalog clip looped, so it restarts at 65 s with no build or ending |
| Big hits | clustered on visual events: diving into the sea (~19 s), "跟上它！" (~41 s), the amplifier lighting up (~83 s), the 0.07 s reveal (~117 s) | effects placed at scene starts only |

**Storytelling: he tells a chase, we gave a lecture**
- He follows one character (the photo, then the light) and uses action verbs: 钻进了海底, 光撞上玻璃墙——, 跟上它！
- Every step is a **problem, then the fix**, with "可…" to create the tension: "可光跑着跑着，会越来越暗" → an amplifier every few dozen km → why it went dark (impurities) → 高锟.
- Analogies sized to the body: 只有水管那么粗, 和头发丝一样细, 每种颜色是一条独立的车道, 1 是一闪、0 是一灭.
- Cliffhanger subtitles ending in "——" carry the viewer into the next shot.
- Devices: "倒回去" (rewind), "放慢 2000 倍" (slow motion), "跟上它！" (the camera chases).
- The ending is emotional, not a quiz: "正因为被困住，光才把…" turns the physics into a line about people.
- Our v1 made side trips ("那碗呢？", "微波为什么跑不出来？") that break the one journey, stated facts ("它带着一个电场，方向不停地来回翻转"), had no "可…" tension and no analogies, and ended on a question card.

**Picture rhythm**
- His camera travels through one continuous world (globe → sea → cable → fibre → amplifier → phone → globe), so a "scene change" is a camera move, not a cut to a new card. Ours cuts between separate set pieces.

**Rules for the next video**
1. Pick a ~100–120 BPM track that is at least as long as the video and has an intro, a lift, a breakdown and an ending (or stitch these sections); never loop a short clip.
2. Snap scene starts and big pops to the beat grid; put one strong hit on each of the 3–5 biggest reveals.
3. Make the music dip under the history turn and lift into the finale.
4. Write the script as one character's journey: each step is a problem ("可…"), then the fix, with one body-sized analogy and "——" cliffhangers.
5. Cut side trips, or turn them into an obstacle on the journey.
6. End on an emotional callback that ties back to the opening image; put the question for comments in the note text.
