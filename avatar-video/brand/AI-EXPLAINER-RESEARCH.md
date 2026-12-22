# How popular AI explainer videos are made (research, 2026-12-10)

For the 看懂AI beginner series. Read on Xiaohongshu (rednote web search, logged in) and YouTube search sorted by views, 10 Dec 2026.

## Xiaohongshu: top AI-concept videos
| Note | Author | Likes / saves | Format |
|---|---|---|---|
| 第二集：今天讲Agent是什么 | 青松讲AI | 57.2K / 61K, 9,940 comments | 16:9, 2:31, fast-cut stock footage + big yellow captions; series hook on the cover "如果你能坚持每晚睡前看一集"; comments inflated by a "私信留11" course lead magnet (don't copy) |
| 20分钟全面拆解到底什么是 AI 智能体 | Gilbert | 33.2K | host on camera + screen |
| 一句话讲清楚AI的五大名词 | 麦麦学AI | 26.2K / 21.2K saves | 9:16, **13 s**, host at home, one line per term + an icon card; many copycats use the same title |
| 斯坦福2小时拆解LLM底层 | AI前沿课代表 | 21.5K | long lecture repost |
| 3分钟带你搞懂 Agent、Skill、MCP 等AI概念 | 王百能 | 11.5K | 4:3, 3:36; **one story ties 9 terms: "新员工 Claude Code 的一天"**; cream dotted paper, flat cartoon office (robot employee at a desk), host face in a picture-in-picture window, chapter bar "01 LLM · 大脑", keyword caption; analogies: context = 办公桌, MCP = USB-C, skill = 岗位手册; note text lists all 9 terms (save bait) and ends "还有哪个名词没听懂？评论区告诉我，下期讲它" |
| LLM到Agent Skill，一期视频打通底层逻辑 | 马克的技术工作坊 | 10.6K | long, chapters |
| 混子哥边画边讲：人工智能和Token | 混知 | 7.2K | hand-drawn comic |
| Image notes "AI的七层关系" etc. | various | 2–7K | relationship maps |

Most AI-concept notes are static "一张图" images with tens to hundreds of likes.

## YouTube: most-viewed explainers
- CGP Grey, How Machines Learn: 12M, 8:55, stick-figure robots in a story (builder bot, teacher bot), narrator only.
- 3Blue1Brown, Transformers (11M, 27 min) and Large Language Models explained briefly (8.9M, 8 min): dark background, smooth animation of words and next-word probability bars.
- Andrej Karpathy, Deep Dive into LLMs (11M, 3.5 h), Intro to LLMs (4.4M): a trusted expert talking.
- Jeff Su, AI Agents Clearly Explained: 5.9M, 10 min, host + simple graphics.
- Chinese: 小Lin说 一口气搞清楚ChatGPT (2.1M, host + graphics, casual), 漫士沉思录 (1.1M, 90 min deep), 马克的技术工作坊 AI 核心概念大串联 (1M, 32 min, chapters).

## What the winners share
1. A person people trust is on screen (face, or a PIP window) in nearly every top Chinese video; pure animation wins only for established channels (3B1B, CGP Grey).
2. One story or world connects the concepts (the new employee's day, builder/teacher bots, 大串联). "How they relate" beats one isolated term.
3. Warm, light, cartoon look for beginners; dark tech look is 3B1B's math audience.
4. Everyday analogies for each term (desk, USB-C, handbook).
5. Two lengths win: very short and saveable (13 s), or deep (20 min+). The middle works with a series promise ("每晚一集", "第N集").
6. Save bait in the note text (the full cheat sheet) and a "下期讲什么" comment prompt.

## Animated explainers and their sound (second pass, 2026-12-10 evening)
Loudness measured in the browser (Web Audio, 50 ms RMS, dBFS): p50 ≈ the voice, p5/p20 ≈ what plays in the pauses (the music bed).

| Note | Likes | Format | Pauses (p5 / p20) | Voice (p50) | Music |
|---|---|---|---|---|---|
| 悟空起航了 恭喜你，发明了龙骨水车！ | 100K+ | 9:16, 1:33, 3D animation, second-person hook | -32 / -30 | -21 | steady bed ~10 dB under the voice |
| 宇宙事务局 如果摩擦力消失24小时 (series 物理定律请假一天) | 3,158 | 16:9, 2:18, flat cartoon; each physics law is an employee of 宇宙物理公司; AI voice; ends "下一位员工… 下一集：重力请假一天" | -40…-54 / -36 | -20 | light bed ~15 dB under |
| 浙大猫学长 3分钟讲透：扩散模型 | 11.3K | 3:4, 3:46, dark 3Blue1Brown-style maths animation | -55…-61 / -35…-46 | -22…-29 | almost none; top comment (98 likes, reply 144): reads like a literature review, too hard for ordinary people |
| 混子哥边画边讲：人工智能 & Token | 7.2K (5G/AI one 14.2K) | 9:16, 5:47, real whiteboard drawing by hand | -73…-86 / -42…-49 | -27…-35 | none, voice only |
| ours: 多模态 (posted) | – | 16:9 | -41 / -30 | -21 | bed ~9 dB under, in the same range as the 100K hit |
| ours: 看懂AI ep1 office preview (music only) | – | 9:16 | silent 94–139 s | – | bug: the first track (101 s) runs out and nothing plays for ~40 s |

Takeaways: a steady, quiet bed (10–15 dB under the voice, never gaps) or no music at all; one track, not three; voice and picture carry the video. The "company employee" world (宇宙事务局) confirms the new-employee idea for 看懂AI.
