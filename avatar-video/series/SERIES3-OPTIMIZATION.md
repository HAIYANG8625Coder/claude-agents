# What series 1 and 2 taught us, and the draft rules for series 3

Status: data report. The plan is now `SERIES3-PLAN.md`; it replaces the rules, pilot targets and direction below. Numbers read by hand on 2026-12-24 from Xiaohongshu 笔记数据 and YouTube Studio (YouTube lifetime data ends 22 Dec). Series 2 ep 13 went out on 23 Dec and is left out of the Xiaohongshu figures.

## Results

| Xiaohongshu | Series 1 (13 eps) | Series 2 (intro + ep 1-12) | Singapore job and salary videos (8) |
|---|---|---|---|
| Impressions, median per video | 1,606 | 484 | 2,622 |
| Views, total | 6,040 | 1,589 | 5,791 |
| Views, median per video | 344 | 133 | 516 |
| Cover click rate, median | 4.2% | 2.6% | 12.1% |
| Saves, total | 209 | 43 | 97 |
| New followers, total | 67 (31 from ep 1) | 10 | 37 |

| YouTube | Series 1 (13 eps) | Series 2 (intro + ep 1-13) |
|---|---|---|
| Views, total | 187 | 153 |
| Views, median per video | 13 | 5 |
| Thumbnail impressions | 6,200 | 4,124 |
| Thumbnail click rate | 1.1% | 0.9% |
| New subscribers | 7 (4 from ep 1) | 3 |

### Opening seconds on Xiaohongshu (only these notes were opened)

| Note | Still watching at 5 s | Left within 2 s |
|---|---|---|
| Series 1 ep 1 循环 | 34.4% | 48.3% |
| Series 1 ep 12 测试 | 28.3% | 51.5% |
| Series 2 ep 1 多用户隔离 | 33.3% | 38.7% |
| Series 2 ep 4 沙盒 | 26.8% | 47.0% |
| Series 2 ep 8 成本控制 | 20.3% | 57.9% |
| Series 2 ep 12 部署 | 23.5% | 44.7% |
| 算法工程师月薪 (9:16, 112 s) | 62% | 29.8% |

Views from the swipe-through video feed (视频推荐): series 1 ep 1 93.3%, series 2 ep 4 87.7%, series 2 ep 1 71.5%.

## Causes

Measured:
1. The opening loses people. Most views come from the swipe feed, and 66-80% are gone by 5 s.
2. Xiaohongshu crops our 16:9 covers to about 4:3 on the profile grid, cutting off the first characters of the headline (失败处理 shows as 败处理). Checked on the profile page on 24 Dec.
3. Series 2 got about a third of series 1's impressions per episode. The account is not the cause: the salary videos did well in the same weeks.
4. On YouTube, long episodes lose people early: series 2 ep 3 (19:40) and ep 6 (13:32) kept 4.2%; series 1 eps 1, 2, 3 and 5 (6-8 min) kept 43-47%.
5. The YouTube search terms shown were mostly product names (skydive 原理, astra). No agent-series term appeared.

Likely, not proven:
- The enterprise topics (tenant isolation, audit logs) interest fewer people than "how does Claude Code work".
- Later episodes lean on earlier ones ("前十一集……"), so a new viewer has no way in.
- The dark cover may be weaker than the cream one. Topic changed at the same time, so this can't be separated.

Limits: YouTube samples are tiny (often under 20 views). The salary videos differ in topic, length and format at once.

## Rules for series 3

1. **Two cuts per episode.** Xiaohongshu: 9:16, 60-120 s, one question, one real result. YouTube: 16:9, the full lesson, every concept explained. The "no time limit" rule stays for the full lesson.
2. **Result in the first 2 seconds.** Frame 0 shows the outcome (a real terminal, a before/after, one big number). No "这是第 X 集" and no "今天回答三个问题" in the first 10 s.
3. **Every episode stands alone.** No "接上一集" opening. The series name goes at the end and in the pinned comment.
4. **Title = something people know + the topic noun + the gain.** The topic noun rule stays. Example: `Claude Code为什么记得住？记忆` rather than `第9集：记忆`.
5. **Covers built for the crop.** Xiaohongshu: a separate 3:4 cover, headline of 8 characters or fewer, no pills. A 16:9 cover keeps all text inside the middle 75% of the width.
6. **Start from use, not architecture.** Pick topics viewers can use the same day.
7. **Pilot before committing.** Make 3 episodes, read the numbers after 72 h, then decide on the rest.

## Pilot targets (Xiaohongshu, 72 h)

| Measure | Now (series 2) | Go on | Change the format |
|---|---|---|---|
| Still watching at 5 s | 20-33% | 45% or more | under 35% |
| Cover click rate | 2.6% | 6% or more | under 4% |
| Impressions | 484 | 1,500 or more | under 800 |

The targets are our own judgement, set between series 2 and the salary videos.

## Series 3 direction (proposal)

`Claude Code 拆开看`: each episode takes one thing people already use and shows how it works with a small real build. It reuses the tested code from series 1.

Pilot episodes:
1. 记忆: why it remembers your project, and why it forgets
2. 上下文: why it gets worse in long chats, and what to do
3. skill: the same job with and without a skill, measured
