# Series 3 improvement plan

Status: v2, 2026-12-24. Reviewed by a separate agent and corrected (changes in section 11). Michael said "looks good" on 24 Dec; section 5b (delivery) was added after the review and has not been reviewed. Own numbers: `SERIES3-OPTIMIZATION.md`. Older channel research: `../brand/AI-EXPLAINER-RESEARCH.md`.

## 1. The answer in short

One beginner lesson, series 1 ep 1 循环, won followers well. The later and enterprise lessons did not. Series 3 tests whether more beginner lessons, packaged like the hot ones, can repeat it.

| Followers per 100 views (Xiaohongshu) | |
|---|---|
| Series 1 ep 1 循环 | 1.9 |
| Series 1, other 12 episodes | 0.8 |
| Series 2 | 0.6 |
| Singapore job and salary videos (8) | 0.6 |

Order of work: first the opening 10 seconds, then topic and title, then the cover. In the three notes checked, 72-93% of views came from the swipe feed, where people see the video before the cover.

## 2. What the hot channels do

Likes and views read on the pages on 24 Dec 2026. Search shows winners only, so these are patterns to test, not proof.

| Channel | Evidence | What to take |
|---|---|---|
| 川页Chauny (XHS) | 6 notes, 4.4K followers. "15 分钟学会 Claudecode，小白专用": 14:37, 16:9 video, 3:4 cover, 2,696 likes, 3,300 saves. "DeepSeek harness 保姆级教程": 11.9K likes | Hand-drawn figure on cream paper, no face in the covers or the opening we saw, "新手小白专用" tag, time promise |
| 秋芝2046 (XHS) | "手把手彻底学会Agent Skills！【小白教程】" 24.1K likes; a second skill tutorial 7,436 | skill is a proven topic; "小白教程" in the title |
| 马克的技术工作坊 (YouTube) | 154K subscribers, 40 videos. "从 LLM 到 Agent Skill" 1M; "从零打造一个简化版的 Claude Code" 416K (28:07) | Standalone videos, mostly 10-60 min. Text-only thumbnails, chapters. Opens with terms people have heard and asks if they can define them |
| 马丁没有早晨 (XHS) | 8K followers. "11分钟用Claude Code搭你的首个AI Agent" 1,061 likes, 1,742 saves; most recent notes under 30 likes | Chapter bar, numbered chapter list in the note, a closing question, replies to comments. Don't copy the source: the videos we saw are other people's, translated |
| oil-oil (YouTube) | 1.99K subscribers. Numbered series episodes 87-833 views; a standalone guide to the new tool Orca 35K | A new tool, early, as one full guide. The series episodes are only days old, so part of the gap is age |
| Big English courses (YouTube) | Metics Media 4.4M (1:00:49), Nick Saraev 3.2M (4 h), Tech With Tim 2.1M (35:49) | One complete beginner course in one video |

Two corrections to our first report:
- "Xiaohongshu needs 60-120 s" was too strong. 11-15 minute 16:9 tutorials do well there. We test both lengths.
- "Claude Code 拆开看" (how it works inside) is weaker than making something. The how-it-works part stays, inside a build.

Most top Chinese videos in the older research show a face. Ours will not; 川页Chauny suggests that can work, but it is a choice.

## 3. Positioning

- Series name: **Claude Code 小白教程**
- For: people who have heard of Claude Code or Agent and have not made anything yet
- Promise: every video ends with one thing that works
- Our difference: real runs, real errors, real cost, code to download

## 4. The three pilot topics

Each topic gets a full lesson (16:9, about 15 min) and a short (9:16, 60-90 s) cut from the same result.

| | Full lesson | Short | What works at the end |
|---|---|---|---|
| 1 | `15分钟学会Claude Code小白版` | `Claude Code装好后，先做什么` | A messy Downloads folder goes in, sorted folders and a list of what moved come out. Shown on a copy |
| 2 | Excel: five messy sales tables (title not final) | The same result, 60-90 s | Five tables go in; one page with charts and a summary table come out, with the doubtful order listed for a person to decide |
| 3 (proposed) | Slides: the same data becomes a short deck | Before and after | A deck you can present, every number traceable to topic 2's table |

**The series: 6 lessons (approved by Michael 24 Dec), each a full lesson and a short**

| | Lesson | What the viewer has at the end |
|---|---|---|
| 1 | Install and work safely | A sorted folder |
| 2 | Messy Excel files to a report page | A page to show the boss |
| 3 | The same data to slides | A short deck |
| | **Check: read the numbers after lesson 3 and use the rule in section 7** | |
| 4 | A small web tool for your own job | A working page |
| 5 | Turn the Excel job into a skill | Next week, one sentence does it |
| 6 | One full work project | Data, report, slides and a skill together |

Only lessons 1 to 3 are committed. Invoices and the mini Claude Code are extras if viewers ask.

**Changed on 24 Dec:** Michael found topic 1 not practical enough for daily work and approved the Excel report as the next lesson. `手搓迷你Claude Code` and the skill lesson moved to "Later" in section 4b. Topic 1 stays as the "install and work safely" lesson.

- All titles are 17-20 characters by our checker. Use "15分钟" only if the finished video is about 15 minutes.
- Topic 1 needs a new demo. It covers the official install and what it costs in one chapter, no workarounds.

**What the pilot can tell us:** whether the new package beats series 2. It cannot tell which single change did it, because topic, look, opening and length change together.

## 4b. Practical topics: what popular videos teach (checked 24 Dec 2026)

Likes and views read by hand from one page of results per search. Search favours winners, old posts had more time, and the big ones often show a face. So this ranks demand; it does not predict our numbers.

| Work task | Best Xiaohongshu results (likes) | YouTube | Read |
|---|---|---|---|
| Make a web page or small tool | codex 小白制作网页三步走 63.3K (79.1K saves); Claude 交互网页 916 | PAPAYA, build your own app 391K; Claude Code 保姆级 592K | Highest single result, uneven |
| Slides (PPT) | 用Skill做PPT 8,045 (12.9K saves); HTML slides 3,186; 官方PPT教程 2,963; 1,847; 1,077 | A chapter in nearly every beginner guide | Most consistent: 5 results over 1,000 |
| Charts and data | 一句话做出顶级审美图表 14.1K (28.6K saves); 60秒数据分析代理 1,039; Claude in Excel 965 | One-prompt dashboard 1M, 550K, 339K; Claude for Excel 331K | Strong when the result looks good |
| Merge Excel files | 重复工作串成AI工作流 957; most under 140 | Power Query 982K | Useful, weak as a headline |
| Invoices and expenses | 报销skill 332; 301; 235 | not searched | Medium |
| Meeting notes | 从录音到纪要 458; 262 (Apple Watch recorder 1,347 is a gadget video) | not searched | Medium to weak |
| Weekly report (周报) | 数据周报做成Skill 344; the other 20 under 440, most under 20 | not searched | Weak word. Several notes warn that AI invents things in reports |

What the big beginner guides cover (chapter lists of 5 Chinese videos, 148K-499K views): install and permissions, a work folder, documents, tables and slides, skills, schedules, connecting other apps, controlling the browser. They show many features for 1-2 minutes each. **Our gap:** one real job from start to finish, with traps in the data, a check of the result, and what to do when the AI is unsure.

**What we take**
1. Lead with the good-looking result (chart page, slides), not with "周报" or "合并".
2. Show the check. A page that looks good with a wrong total is the mistake people fear.
3. One job per lesson, files to download, prompts in the pinned comment.

**Later, in this order:** a web page or small tool for your own job; turn the Excel job into a skill (one sentence next week); invoices; `手搓迷你Claude Code` for viewers who want to go deeper.

## 5. How each video is built

**Full lesson**

| Time | What happens |
|---|---|
| 0-3 s | The finished thing running, and one line: what you will have at the end |
| 3-10 s | The problem in the viewer's words |
| 10-25 s | The steps on screen; the chapter bar appears |
| Middle | Build it. Each new term gets one plain sentence and one example. Something visibly works about every 90 s |
| Last 30 s | Recap card to save, one question, the next lesson and its day |

**Short**

| Time | What happens |
|---|---|
| 0-2 s | The result, or the two results side by side |
| 2-8 s | Why it is surprising |
| 8-60 s | Three steps, one picture each |
| Last 8 s | The one thing to remember; "完整教程在主页" |

Example opening, topic 2 short: 画面是一个报错的测试，三秒后变绿。「这个 bug 不是我修的，是我自己写的 Agent 修的，一共 205 行代码。」

Not allowed in the first 10 seconds: 这是第X集, 上一集, 今天回答三个问题, a logo animation.

**Cover:** drawn separately at 3:4. Product name, headline of 8 characters or fewer, a time or result, a "小白专用" tag, one hand-drawn figure, cream background. YouTube gets its own 16:9 thumbnail.

**Note text:** keyword in line 1, numbered chapters, terms explained, one question. Pinned comment: code link and next lesson.

**Reason to follow:** a 合集 named `Claude Code 小白教程`, a one-line promise in the bio, and series 1 ep 1 pinned until topic 1 is out.

## 5b. How we teach on screen

Studied frame by frame on 24 Dec: 马克 "从零打造一个简化版的 Claude Code" (28:07, eight sampled moments plus the whole sequence-diagram chapter) and 川页Chauny "15 分钟学会 Claudecode" (14:37, nine sampled moments). Compared with frames every 24 s from our series 1 ep 1 and series 2 ep 8.

**What they do**

| Technique | Where we saw it |
|---|---|
| Introduce the characters first, then let them talk. 马克 names 用户 and Agent, splits Agent into 模型, 工具, 主程序, and only then draws the lanes | 马克 18:59-19:33 |
| One spoken action = one new arrow. Earlier arrows stay, so the picture is the memory | 马克 19:33-20:17 |
| The loop box is drawn after the viewer has seen one full round | 马克 about 19:55 |
| One example runs through (写一个贪吃蛇): concept, flowchart, real run, sequence diagram | 马克, whole video |
| Diagram, real document, real terminal and real code take turns | 马克 5:00, 7:00, 12:40, 17:00 |
| A course map with "你在这里", and a level card (第 2 关) between parts | 川页 opening, 1:29 |
| Each term becomes a character: Claude Code + DeepSeek = one robot. The same drawings come back later | 川页 1:10-1:25, 14:12 |
| Real screen recording inside the drawn frame, with a yellow note saying what to look at | 川页 4:29, 9:22, 11:39 |

**What ours did.** We already add things as the voice speaks, and series 1 ep 1 had a sequence chart. The gaps:
1. The picture is small. The sequence chart used a bit over half the width, with tiny labels. Many series 2 ep 8 frames are one or two text cards on an empty screen.
2. Things fade in; nothing travels. The viewer can't see who sends what to whom.
3. Every slide starts a new picture, so nothing builds up.
4. Results are typed as text cards more often than shown as a run.

**Rules for series 3**
1. One main picture per chapter, filling at least 80% of the width. It grows; it is not replaced.
2. Write the script as pairs: one clause, one movement. A clause with no movement is cut or gets one.
3. Movement means something: an arrow draws from sender to receiver, a dot carries the message, the receiver lights up.
4. Introduce who is in the picture before anything moves.
5. Show one full round slowly, then repeat it fast with a round counter.
6. Same colour and same drawing for the same thing in every video: 我 blue, 主程序 orange, 模型 purple, 工具 green.
7. Order for each concept: everyday picture, diagram, real run, one-line rule.
8. No more than two text-only cards in a row.
9. Labels at least 38 px on a 1920 px frame (34 px for code), so they can be read on a phone.

**Which picture for which idea**

| Idea | Picture |
|---|---|
| Who talks to whom, in what order | Moving sequence diagram |
| A decision or a loop | Flowchart with a dot running through it |
| Something fills up (context, cost) | A container filling while the voice counts |
| With and without | Two runs side by side, same clock |
| Code | The real file, one highlighted block, the matching diagram part lit |
| How to do it | Real screen recording with a note on it |

**Pilot use:** topic 1, course map plus screen recording; topic 2, five tables growing into one page, plus the real run. The sequence diagram and side-by-side runs wait for the later topics.

**Sample:** `../videos/2026-12-24-seq-sample/renders/seq-sample.mp4` (53 s). The steps are the real `ep02` run. The voice is a free Mac voice, only for timing.

## 6. Calendar

Xiaohongshu at 20:30 every time. The full lesson goes first, so the short never points to a missing video. Each video also goes on YouTube the same day, the short as a Short.

| Script and cards approved | Full lesson | Short |
|---|---|---|
| Topic 1: Thu 24 Dec (done early) | Thu 24 Dec 20:30, scheduled | Thu 24 Dec 21:30, scheduled |
| Topic 2: Thu 7 Jan | Tue 12 Jan | Thu 14 Jan |
| Topic 3: Thu 14 Jan | Tue 19 Jan | Thu 21 Jan |

- Topic 1 was moved up to 24 Dec at Michael's request, lesson and short on the same evening.
- Sun 27 Dec: read topic 1's 72 h numbers. The topic 2 and 3 dates are the old plan and can move earlier; Michael picks them after that.
- How each video is made now lives in the `tutorial` skill.
- Mon 25 Jan: read the numbers and decide.

## 7. Numbers that decide

**Main measure: new followers from the 6 Xiaohongshu videos, each read at 72 h.** Six videos at series 2's rate would bring about 5, at series 1's rate without ep 1 about 17. The thresholds are our judgement.

| Total new followers | Decision |
|---|---|
| 18 or more | Make 6 more |
| 8-17 | One more topic with the weakest part fixed, then decide |
| Under 8 | Stop, go back to topic choice |

These two show what to fix; they do not decide go or stop:

| Measure | Series 2 (lifetime) | Target | If missed |
|---|---|---|---|
| Still watching at 5 s | 20-33% | short 45%, full 35% | Rewrite the opening |
| Cover click rate | 2.6% | 6% | Redo cover and title |

Length: pick one only if it wins on followers in all 3 topics. Otherwise keep both. YouTube is read on the same day but does not decide; our samples there are too small.

## 8. After the pilot, not during it

1. **Series 1 as one YouTube course.** The 13 episodes total 98 minutes. Cut each opening and ending, add chapters and a new first 30 seconds. Some lines that mention other episodes need a new voice.
2. **A bridge note for the job audience:** skills Singapore asks of AI engineers, from our December data. The counts must be redone for engineer roles first.

## 9. Who does what

- Claude: demos, scripts, cards, covers, voice, render, note text, reading the numbers.
- Michael: approves the first 10 seconds as its own item, then script and cards, then each post. Answers comments on the first day.
- Michael uploads the full lessons by hand. The browser tool takes 10 MB per file, which would make a 15-minute video blurry.
- Voice credits: 553 left on 22 Dec. Series 2 ep 13 used 25 for 12 minutes, so the pilot fits.

## 10. Decisions for Michael

Recommended answer: yes to all.

1. Pilot titles without `第N集`. The 合集 carries the series name instead.
2. Our own 3:4 covers instead of 智能推荐封面, the default since 17 Nov.
3. Cream hand-drawn look instead of the dark series 2 look.
4. About 15 minutes per full lesson. Every concept is still explained; bigger topics are split instead of shortened. This narrows the "no time limit" rule.
5. Topic 1 builds the Downloads folder sorter.
6. No written repo article for pilot lessons, only the code.

## 11. What the review changed

| Draft | Now |
|---|---|
| Title said 89 lines make a Claude Code | False: that file can only list a folder. The version that fixes files is 205 lines |
| Titles of 21-23 characters by our checker | All 20 or fewer |
| Go/stop rules had gaps and left out followers | Followers decide; every result has a next step |
| "Our lessons already win followers" | Only ep 1 clearly did |
| Two shorts came before their full lesson | Full lesson always first |
| No plan for large files | Michael uploads full lessons by hand |
| Course and job note inside the pilot | Moved after it |
| Topic 1 was "a small tool" | A named tool with input and output |
