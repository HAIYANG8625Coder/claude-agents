# Tech news window playbook (style preset L, 科技快讯)

Studied 2026-12-22: 拜托了谭同学 on Xiaohongshu (rednote ID 2130575385, 13.8K followers, 165.6K likes and saves; tagline "看懂世界正在发生的变化 / 把复杂科技说人话"). I stepped through two videos frame by frame: "小米推出开源桌面AI硬件：哈基米" (30 s, 352 likes) and "太讽刺了！AI全吃下，普通人学习无门" (81 s, 3.5K likes, the account's best). I also read the titles of the last ~30 notes. Use this playbook with the `news-brief` skill for one news story or one short tech analysis.

## The format: one frame that never moves
Every video uses the same 9:16 frame from the first frame to the last. **The frame is also the cover**, so frame 0 is the thumbnail.
- Near-black background. A huge faded watermark of the brand letters runs down the right edge.
- Top left: a small brand tag (a blue bar, then the account name).
- **The headline, 3 lines, fixed for the whole video:** two white lines, `topic: hook` ("真是太讽刺了：/ 全球最大的影子图书馆"), then one **blue line** with the news itself ("安娜档案馆被迫关门"). In the Xiaomi video the blue lines were the product name, in English and then Chinese.
- **One browser-style window** in the middle (a title bar with the brand in monospace and three coloured buttons) that holds the evidence. **Only the window's content changes**, about every 3–6 s, on each new sentence.
- **A subtitle band** under the window: one short clause at a time, white and bold, between big blue “ ” quote marks, so every line reads like a quote.
- No face. Quiet music in the story's mood, under the voice (Michael, 2026-12-24). The voice is calm and reads the script as a news report.

## What goes in the window (evidence, in this order of preference)
1. **The primary source as a real screenshot**: the official blog or product page, the court filing, the paper, the GitHub README, the news article. The key sentence is **painted in yellow marker** and the shot scrolls slowly so the marked line is on screen as the voice says it.
2. **A community voice**: a Hacker News, Reddit or X comment with the moving sentence highlighted. In the library video this was the emotional turn: a parent reading *The Boxcar Children* to his son.
3. **Real footage or photos of the thing**: the product on a desk, the data centre from the air, the person who said it.
4. A screen recording of the product UI (the Xiaomi video showed its widget centre and settings dialog).
The same picture never stays more than ~6 s.

## Where the information comes from (10 videos checked, 2026-12-22)
Every story is 1–5 days old and starts from **one primary English-language source**, which the script names out loud with a date ("12月17日，开发者 Thijs 宣布…", "据路透社独家报道…"). Then 1–3 more sources back it up. What I found, by video:

| Video | Starting source | Backing sources on screen |
|---|---|---|
| 安娜档案馆关门 (3.5K likes) | TorrentFreak news article | Anthropic court filing (PDF, highlighted), Hacker News comment, Anthropic homepage, drone footage |
| 小米 HachimoDock | Xiaomi launch event (WTCC) | product video, the project's open-source page, its app UI |
| 萨克斯"效忠达里奥" | David Sacks's X post | Anthropic's official blog post, a Polymarket tweet, a quote card over a press photo |
| DeepMind 论文 vs 末日论 | a DeepMind researcher's paper (PDF, highlighted) | stock footage of robots and code |
| Elad Gil 2027 预测 (236 likes) | an investor's long essay | the essay's own charts, replies from 李飞飞 and Musk, a Claude app screen recording, stock classroom footage |
| DeepSeek 写作 Skill (268) | a file in DeepSeek's GitHub repo, spotted by a netizen | a **live demo**: the prompt typed into DeepSeek's chat app |
| 12GB 显卡跑千问 | a community developer's Hugging Face model page | GPU product B-roll |
| GPT 复原爱泼斯坦碎纸 (173) | the developer's X post and the project website | US Department of Justice press release, the site's document viewer |
| 9 家 AI 公司被起诉 | AP and Axios reports | the complaint/news text (highlighted), data-centre drone footage |
| 英伟达暂停对华供货 | Reuters exclusive (two people familiar) | an earlier Reuters report, **a self-made bar chart card** (600万 vs 300万) with a source line, factory B-roll |

**The source types, in the order they use them most:**
1. **Official posts**: company blogs (Anthropic, AI labs), government press releases (DOJ), launch events.
2. **Wire and tech press**: Reuters exclusives, AP, Axios, TorrentFreak. Always said as "据X报道" when the company hasn't confirmed it.
3. **Primary documents**: court filings and complaints, research papers (arXiv PDF), with the key sentence highlighted.
4. **Developer platforms**: GitHub repos and files, Hugging Face model pages, project websites. These give the "you can try it" stories, which get the most saves (DeepSeek Skill 268, game collection 190).
5. **X/Twitter posts by known people**: Musk, investors (Elad Gil, David Sacks), developers. They show the post itself as a screenshot.
6. **Community reaction**: Hacker News comments, replies under X posts, Polymarket. Used for the emotional or "everyone's talking" beat.
7. **Filler B-roll** when nothing real fits: product renders, data-centre drone shots, stock footage (robots, code, classrooms), and press photos.

**Habits worth copying:**
- The script says who said it and when, and repeats the hedges: "据知情人士透露", "目前仍处于申请阶段，法院尚未作出裁定", "为什么暂停、暂停多久，都还不清楚".
- Numbers come straight from the source and are restated plainly (89.3% → 1.6% → 0.3%; 600万张 vs 300万张).
- When the numbers make a comparison, they build **their own simple chart card** (dark, two bars, a source line under it), not a screenshot.
- They prefer sources Chinese media hasn't covered yet: English filings, GitHub, Hugging Face, X. The video is the Chinese translation plus one line of opinion at the end.
- How-to stories end with something the viewer can do: a prompt to copy, a model to download.

## Titles (the cover headline and the note title)
- `Company/person + verb + surprising object`: "Claude砸1亿美元，雇人类科学家帮AI做实验", "GPT6.3 Astra把182份爱泼斯坦碎文件复原了".
- A number that makes it concrete: "12GB的消费级显卡，能跑350亿参数千问模型", "只用16GB的U盘…".
- A clash or irony: "谷歌新论文，直接打脸达里奥的AI末日论", "太讽刺了！AI全吃下，普通人学习无门". The ironic ones get the most likes (3.5K against a usual 2–300).
- Big names do the work: 马斯克, OpenAI, Anthropic, DeepSeek, 英伟达, 小米.
- The cover's white lines are `X：` plus a hook, and the blue line is the plain news. The note title is a shorter version of the same thing.

## Script structure
**News brief (25–40 s, most videos):** what happened (who, where, when) → what it is in one plain sentence → 2–3 concrete features or facts, each with its own picture → one line on why it matters. The note text is the script, nearly word for word, plus hashtags.

**Analysis or opinion (60–90 s, the hits):**
1. **A sarcastic or ironic hook**: "恭喜硅谷，赶在人类的图书馆被查封之前，把书下完了。"
2. **The event in facts**: date, who announced it, what happened.
3. **The background**: what the thing is, with one plain explanation.
4. **The link to the bigger story, with documents**: the court filing, with its numbers ("至少500万份", "至少200万份").
5. **A punchline that turns the numbers around**: "当年下载盗版书的计量单位是百万，今天…计费单位是 Token。"
6. **A human story** from a real person (a forum comment), read close to word for word.
7. **The meaning**, one sentence: "这就是影子图书馆存在的意义。"
8. **A closing contrast** that leaves the viewer feeling something, not a call to like or follow.
The opinion is clearly the author's; every fact has a source on screen.

## Voice
- Short spoken sentences, news register, a little dry irony. Terms get a plain explanation the first time.
- Numbers said as words. English product names kept in English.
- No "大家好", no "点赞关注". It starts on the hook and ends on the last line.

## Our rules on top (what we don't copy)
- Our own brand everywhere: `Michael · AI 快讯`, window title `MICHAEL.AI` (or the series name), our own watermark letters. Never their name, "TAN.TECH", or their exact layout colours as a copy of their brand. We use the frame idea, not their identity.
- Screenshots are **real and unedited**. The marker only goes on words that are really on the page. A source chip on every screenshot. No faked headlines or tweets, no logo used as our own.
- Public pages only, captured in a clean headless browser (no logins). Check every shot for private names or emails.
- Facts are checked against the source before the voice is recorded. If something is only reported, the script says "据报道", and if it is unconfirmed it says so.
- The note says the voice is an AI clone and sets 笔记含AI合成内容.

## Lessons from using it
(none yet)
