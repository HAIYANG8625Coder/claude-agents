# Design: ai-tech-news

ai-tech-news is an always-on agent that makes one short English AI or tech news video a day for Michael's TikTok, on the story most likely to get views, and posts it there. It also replies to comments, reads each note's numbers, checks search demand and trends every morning, studies other tech-news accounts, and feeds what it learns into the next video. This document describes the agent as it stands on 2026-12-24 (the agent runs the TikTok account on its own, profile included). **Since 2026-12-23 Michael wants no more Xiaohongshu videos from this agent** (`XHS_VIDEOS = False` in `agent.py`): the daily edition and its scout are off. The Xiaohongshu parts below describe that edition, which can be switched back on; notes already published still get their comment replies and numbers. [PLAN.md](PLAN.md) holds the decisions and the first-run notes, and [agent.py](agent.py) is the code.

## 1. What it can do

| Capability | How | Runs |
|---|---|---|
| **Run TikTok: pick a story** | The tiktok-producer scores today's leads on five points (stops the scroll, matters to many, early, useful, proof on screen) and traces the winner to its original | daily, 08:10 |
| **Run TikTok: catch big news** | An evening check looks only at leads under 12 hours old. The tiktok-watch role judges, the program checks its answer, and only a big story gets a second video. Otherwise it stays silent | daily, 20:30; at most 2 posts a day |
| Find a story (Xiaohongshu, off) | Captures 113 news sources (official blogs, Hacker News, GitHub, Hugging Face, wire feeds) over the last 72 h. The producer picks one story and traces it to the original (company post, report, paper, repo). A news report is used only with a written reason | daily, 08:40 |
| Make the video | A 40–60 s vertical 科技快讯 video in the `news-brief` style: real screenshots of the source with a yellow marker on the quoted sentence (or a word-for-word quote card when the site blocks screenshots), a 3-line cover headline, captions, and Michael's cloned HeyGen voice | daily |
| Remove the AI tone | An editor pass rewrites the spoken lines, the cover headline and the note text using the humanizer rules. Facts and numbers stay exactly as they are, and it never adds an opinion in Michael's voice | daily |
| Review before money and before posting | A separate reviewer session checks the preview before the paid voice take, then the final render before publishing. It can pass, ask for a fix, or block | daily |
| Publish | Schedules the note in the next free slot (12:30 or 20:30), or publishes urgent news at once, in 1080p, through Claude in Chrome, with the AI-content label on, then sends Michael the video on Telegram | daily |
| **Run TikTok: make and post** | Tells the story in English (under 45 s, or 45–75 s with 2–3 sources), shows it with clips, charts, photos and labelled AI illustrations over quiet music, voices it in Michael's cloned voice, reviews it twice, and posts it through TikTok Studio with the AI-generated label on | daily, as soon as it passes |
| **Run TikTok: study popular videos** | tiktok-study finds 3–5 AI videos that did far better than usual, watches them through screenshots with clicks locked, and brings back one lesson with links and numbers. The program checks each record before the operator sees it | daily, 07:15 (Mondays also the covers and numbers of 拜托了谭同学 on Xiaohongshu) |
| **Run TikTok: topic bank** | Ideas from popular videos, search demand and our own comments, each with a source and an expiry date (`log/tiktok-topics.json`). The producer uses one when no fresh story is strong, and still needs a real source | all day |
| **Run TikTok: operate the account** | The tiktok-operator reads our numbers, names the weak point, checks search demand and trends, uses the popular-video lesson, checks whether the newest video followed its brief, and writes today's brief (`tiktok-trends.md`) and a decision with its expected result. When the channel plan is 3 days old it rewrites `tiktok-strategy.md`: the promise, content pillars, one test at a time, the posting hour | daily, 07:40 |
| **Run TikTok: the profile** | The operator proposes a bio, name or pinned post, the program checks it, and tiktok-profile applies it. Michael gets the old and new text on Telegram | when needed, at most once in 7 days per field |
| **Run TikTok: grow** | Reads watch time, watched-full %, shares and new followers at +24 h and +72 h, rewrites `tiktok-lessons.md` with one experiment at a time, studies other AI news accounts, and answers comments in English | per post; scout weekly |
| Reply to comments | Checks at +1, +3, +8, +24 and +48 h after the slot, never starting between 22:30 and 08:00. One role drafts, the program checks each draft, a second role posts. At most 15 replies a run, 60 characters each, using only facts from the video. Anything sensitive is held for Michael | per note |
| Read the numbers | Reads views, likes, saves and comments at +24 h and +72 h into `log/stats.md` | per note |
| Learn from our own notes | After each 72 h reading, the analyst rewrites `lessons.md`: Do more, Do less, and one experiment to try next | per note |
| Learn from other accounts | The scout reads 拜托了谭同学 and the top 科技快讯 / AI新闻 / AI资讯 / 大模型 notes and writes `competitors.md`: what works, what flops, and which stories others covered in the last 3 days | weekly |
| Take orders | `pause`, `resume`, `approve <date>`, `event <kind>` and `status` from the command line | any time |

It never deletes or edits a published note, never follows, likes, DMs or reports anyone, never changes account settings (one exception: the TikTok bio, name and pinned post, after the program checks them), and never buys anything. Every role gets these rules in `memory/instructions.md`.

## 2. Architecture

The agent follows the five parts from Anthropic's article [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents), the same way [stats-agent](../stats-agent/PLAN.md) does: an inbox, timers, memory, permissions and an outbox.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg">
  <img alt="Architecture: launchd, timers and Michael's commands write rows into the inbox; a single worker runs the edition stages and the claude -p roles; roles talk to the news sources, HeyGen and Xiaohongshu; results go through the outbox and dispatcher to Telegram; memory files sit below" src="docs/architecture.svg">
</picture>

**The program and the roles.** `agent.py` is plain Python using only the standard library. It does every capture, screenshot, render, ffmpeg run and Telegram send itself. Judgement goes to the models: picking the story, rewriting text, reviewing, clicking through Xiaohongshu, drafting replies, analysing. Each of those is a separate `claude -p` run with its own role file and its own allow-list.

**Inbox and worker.** Everything that should happen becomes a row in the SQLite `inbox`: a timer coming due, a command from Michael, or an approval. Event ids are unique, so a repeated event is ignored. launchd runs `agent.py tick` every 10 minutes. A tick fires the timers that are due, lets one worker (guarded by a file lock) handle pending rows, and then dispatches the outbox. A tick with nothing due starts no model and costs nothing. An event that fails three times is marked failed, and Michael gets a warning.

**Timers.** Five timers repeat daily: `tiktok-study` at 07:15, `tiktok-operator` at 07:40, `tiktok-scout` at 08:05, `tiktok` at 08:10 and `tiktok-evening` at 20:30 (the morning ones run after the podcast agent's 07:30 run; the scout skips without a model while its file is fresh). `edition` (08:40) and `scout` (07:50) are off with the Xiaohongshu videos. The scout check skips without a model unless `competitors.md` is at least 7 days old. Publishing a note adds one-off timers for comments and stats.

**Outbox.** Roles never message Michael directly. The program writes rows to the `outbox`, and the dispatcher, the only code that reads the Telegram bot token, sends them through the Bot API: the video after publishing, holds with their reason, comments held for Michael, lessons, and failure warnings.

**Where it runs.** The runtime lives in `~/Library/Application Support/ai-tech-news/`, outside the repo. macOS blocks background jobs from reading `~/Documents`, so `install` copies the program, the role files and the skill scripts into a `kit/` folder that mirrors the repo layout. Run `install` again after changing the rules or the skills.

## 3. One edition

An edition is the daily job that turns news into a published note. It runs eleven stages, and each finished stage is written to `runs/<date>/stages.json`. If the Mac sleeps or a stage crashes, the next attempt resumes from the stage that didn't finish.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/edition-dark.svg">
  <img alt="Edition pipeline: capture, produce, shoot, gate, humanize and preview on the first row; review 1, voice, render, review 2, publish and Telegram on the second; dashed loops send gate failures and review fixes back to the producer; a block is held for Michael" src="docs/edition.svg">
</picture>

| Stage | Done by | What happens |
|---|---|---|
| capture | program | Runs the podcast agent's `capture.py` and `ledger.py` over 113 sources with a 72 h window, giving `candidates.md` |
| produce | producer | Picks one story (first-party source → document → developer platform → wire → X post), traces it to the original, and writes `pick.json` (source type, original, source date, urgent or not), `facts.json` (verbatim quotes with URLs), `shots.json`, `brief.json` (scenes and spoken lines) and `post.md` (title, body, topics). It follows `lessons.md` and `competitors.md` |
| shoot | program | `shoot.mjs` takes real screenshots, puts the marker on the quoted sentence, strips ads, and reports sites behind a bot check (kept in `state/blocked.json`, so the producer uses quote cards for them instead of screenshots) |
| gate | program | Checks 5–10 scenes, 150–300 spoken units, subtitle-length clauses, every shot present with a source chip, every highlight found, at least 3 facts with a URL and quote, the source rules, quote cards word for word, no opinion phrases (see below), title ≤ 20, body ≤ 1000, the AI-voice line and the topics. Up to two producer fix rounds |
| humanize | editor | Rewrites wording that sounds like AI (不是…而是…, 说白了, 赋能, forced threes, dashes, closing slogans). It keeps every fact, number and hedge. If the new text breaks the gate, the editor gets the report and one retry; after that the producer's version is put back |
| preview | program | A silent render with placeholder audio, then a snapshot at the end of every scene |
| review 1 | reviewer | Re-opens the sources and checks facts, original source, invented opinions, the reason for `urgent`, tone, banned topics, screenshots, cover, note text and branding. Runs **before** any HeyGen credits are spent |
| voice | HeyGen relay | One take of the whole script in Michael's cloned voice, slowed to 0.92 (English: 0.84, about 185 words a minute). The audio link and word times are saved, so a failed download retries for free. At most two paid calls per edition, then a hold |
| render | program | Builds the voice track, renders the video, syncs captions, runs `qa.py` (loudness, gaps, length) and makes a 1080×1920 upload copy under 9.5 MB (720p only if nothing else fits; Chrome's upload limit is 10 MB) |
| review 2 | reviewer | Checks the final frames and the QA report |
| publish | publisher | Checks for a duplicate title, uploads, sets the title, body, topics and 笔记含AI合成内容, then schedules the note for the slot the program chose (定时发布) or, for `NOW`, publishes it at once |

A `block` verdict, or a gate or review still failing after its fix rounds, raises a **hold**: the edition stops, and Michael gets the reason and the folder on Telegram. `agent.py approve <date>` skips only the check that held the video: after a gate hold, review 1 still runs; after a review 1 hold, review 2 still runs; after a voice hold, one more paid take is allowed. When there is no finished draft to look at, `approve` refuses and says how to retry. A dry run (`event edition '{"dry_run": true}'`) stops after review 1, so it spends no voice credits and posts nothing.

### Source, opinion and timing rules

These rules came from the first video. It quoted a news report instead of OpenAI's own page, ended on an opinion Michael never gave, uploaded in 720p, and would have waited hours for its slot. The program checks them, so they don't depend only on a model remembering its instructions. Publishing at once has been tested with fake models, but the agent hasn't done it by itself on Xiaohongshu yet.

| Rule | What the program checks |
|---|---|
| Original source first | `pick.json` names the source type. A news report (`wire`) or X post needs a reason in `original.why_not`, and at least one fact must come from the picked site |
| Blocked sites still count | If a site stops the screenshot browser but the page can be read, a `quote` card shows its exact words, labelled 原文摘录. The text must match `facts.json` word for word, be at most 320 characters, contain the highlighted part, and carry a source chip |
| No opinion in Michael's voice | Phrases such as 个人看法, 我觉得 and 我认为 are rejected in the script, headline, title and note. The reviewer looks for opinions worded another way |
| Urgent news goes out at once | The producer proposes `urgent` with a reason, and the reviewer checks it. The program agrees only if the source is dated today or yesterday and it isn't between 22:30 and 08:00. Otherwise the note takes the next free slot, 12:30 or 20:30 |

Comment and stats timers count from the slot, or from the moment of publishing when the note goes out at once.

### Who calls whom

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/sequence-edition-dark.svg">
  <img alt="Sequence of one edition: agent.py calls the producer, runs shoot and gate, calls the editor, makes preview frames, calls the reviewer, asks HeyGen for one voice take, renders, calls the reviewer again, calls the publisher which schedules the note on Xiaohongshu or publishes it at once, then sends the video and time to Telegram" src="docs/sequence-edition.svg">
</picture>

The program stays in charge from start to finish. A role gets one task, writes its files or answers with a JSON block, and exits; the program reads the result and decides what comes next. No role calls another role. The HeyGen relay is a nested `claude -p` that is allowed only `create_speech` and writing two files (the audio link and word timings). The program downloads the audio itself, so the relay never needs a shell.

### The TikTok video

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/tiktok-dark.svg">
  <img alt="The TikTok account: at 07:40 the operator reads the numbers, checks the market and writes today's brief; then today's leads are scored and one story is picked, then the English video is written, gated, reviewed, voiced, rendered, reviewed again and posted; its numbers become lessons for the next pick" src="docs/tiktok.svg">
</picture>

The operator writes today's brief at 07:40, and the `tiktok` timer fires at 08:10. The run has its own folder and stages (`runs/<date>-tiktok/`).
- **Its own story, picked for views.** The tiktok-producer scores the leads 0–2 on five points and must state the hook as one sentence of at most 14 words. The program rejects a story that scores 0 on "stops the scroll" or "matters to many people". If nothing qualifies, it skips the day and tells Michael.
- **Fresh first.** The source must be at most 24 hours old (or dated today or yesterday when the page shows only a date). An older one passes only with a written reason: what it holds that the outlets left out.
- **The 20:30 check.** It captures the news again and drops every lead older than 12 hours; with none left, no model starts. The tiktok-watch role looks for one big story, and the program checks its answer: a known publish time, a major vendor's own post with a concrete finding or at least 3 independent outlets, and nothing we covered in the last 48 hours. A story that passes goes through the same steps in `runs/<date>-pm-tiktok/`. If nothing passes, Michael gets no message; `log/tiktok-evening.md` has the reason. The check is skipped from 22:00, when paused, and after 2 posts that day.
- **A story, hook first.** The surprise in the first scene, what happened in order, a turn, and the most memorable fact last. 75–110 spoken words for a thin story, 120–190 (45–75 s) when 2–3 sources give it a real sequence. The tiktok-writer works only from the quotes in `facts.json`. The surprise must come from the facts: no clickbait the video doesn't answer.
- **Layout.** TikTok covers the bottom and the right edge of the screen, so the same design sits higher and the source chip is on the left (`"layout": "tiktok"` in `brief.json`). Captions are whole clauses on up to two lines. `{fifteen thousand|15,000}` lets the voice say words while the caption shows digits.
- **Gate.** 6–16 scenes of at most 22 words, 70–200 spoken words (over 130 needs two source pages), a first scene of at most 16 that opens on a picture, pages of text in at most a third of the scenes and at least one, every illustration and stock photo labelled, a music mood, headline lines ≤ 24 characters, only known pictures, word-for-word quotes, no Chinese left over, no opinion in Michael's voice, a caption ≤ 600 characters that says the voice is an AI clone, and 3–5 hashtags. Up to two fix rounds, and up to three after review 1. When the reviewer finds a mistake in `facts.json`, the tiktok-producer, who owns that file, corrects it before the writer's turn.
- **Posting.** At once after review 2. Between 22:30 and 08:00 it waits for 08:00, unless Michael approved it by hand. The publisher first looks for the same caption in TikTok Studio, so a retry can't post twice.
- **Holds.** They work as above, with the `-tiktok` name: `agent.py approve 2026-12-23-tiktok`.

## 4. After publishing: replies, numbers and lessons

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/feedback-dark.svg">
  <img alt="Feedback loop: after the slot, comment timers fire at +1, +3, +8, +24 and +48 hours and stats timers at +24 and +72 hours; the analyst writes stats.md and rewrites lessons.md; the weekly scout rewrites competitors.md; both files are loaded into the next producer run" src="docs/feedback.svg">
</picture>

- **Comments.** Replying takes three steps, so the session that reads strangers' comments can never act on them:
  1. The **community** role reads the comments and returns drafts. It has no click, typing, script or file tools.
  2. **The program** checks each draft: one of our notes, a real note address, one Chinese line of at most 60 characters, no links or contact details, no sensitive topic, and no number that isn't in `facts.json`. Anything that fails is held.
  3. The **replier** role posts exactly the approved texts. It can click and type, but it cannot run JavaScript or read files.

  Each reply is stored in the `replies` table and marked before posting. If the poster crashes, the reply is reported to Michael and never tried again, so nothing is posted twice. Anything personal, angry, commercial, legal or uncertain goes to Michael on Telegram. A check that falls in the night moves to 08:00. The program writes `log/replies.md`. `pause` stops replies.
- **Numbers.** The analyst reads the note manager at +24 h and +72 h and appends a line to `log/stats.md`. `log/videos.md` already holds each video's features (source type, headline, number of scenes, length, slot), so numbers can be compared with features.
- **Lessons.** After a 72 h reading, the analyst rewrites `memory/lessons.md` (at most 30 lines): Do more, Do less, and Try next. Try next is a single experiment, so its effect can be measured, and every line cites the notes and numbers behind it. Saves and likes per view count more than raw views.
- **Competitors.** Our own account has too few notes to learn from quickly, so once a week the scout reads other tech-news accounts on rednote.com: 拜托了谭同学's latest notes, and the strongest recent results for 科技快讯, AI新闻, AI资讯 and 大模型. It writes `memory/competitors.md` with the top notes and their numbers, the patterns that work and flop, and the stories others covered in the last 3 days. The producer skips those stories unless it has a newer fact or angle, and it learns the patterns without copying titles, wording or covers.

Both files are loaded into the producer's prompt, so the next morning's pick already reflects them.

### TikTok after posting

Michael handed the whole TikTok account to the agent on 2026-12-23. The same loop runs there with its own roles and files, so the two platforms never mix:
- **Numbers and lessons.** The tiktok-analyst opens each post's analytics page in TikTok Studio at +24 h and +72 h and writes `log/tiktok-stats.md`. After 72 h it rewrites `memory/tiktok-lessons.md`. Watched-full % and average watch time count most, then shares and saves, then followers per view. The writer must apply the lessons and the one open experiment.
- **The channel plan.** The tiktok-operator is the channel manager. Every day it reads each post in TikTok Studio, search demand in Creator Search Insights, Google Trends and the day's AI stories, and writes `memory/tiktok-trends.md` for the producer and writer. The program loads that brief only on its own date. When the plan is 3 days old it also searches TikTok's own guides and studies and rewrites `memory/tiktok-strategy.md`, which the producer, writer, analyst and scout load. It names one test that runs for at least 3 posts, and the analyst reports the result. It may choose a posting hour (the program accepts 08:00–22:00 only); otherwise videos go out as soon as they pass.
- **Popular videos.** tiktok-study needs screenshots, and Chrome's screenshot tool can also click. So its run carries a PreToolUse hook, `look_only.py`, that lets through screenshots, zoom, scrolling and waiting, and blocks everything else. It can't write files: `tiktok_study()` keeps a video only with a real address, a like count, a date within 30 days and at least 5 different moments seen, and writes `memory/tiktok-popular.md` and `log/tiktok-study.md`. If the study fails, the operator goes on without it. It can't hear music, other people's comments need a click, and profile pages often show a human check, so "usual likes" comes from the search cards or stays unknown.
- **Style.** Length, pictures, music and endings are set in `tiktok-writer.md`. The operator can't change them; it sends Michael a style idea with numbers.
- **The profile.** The operator reads the open web, so it has no click tools and only proposes a bio, name or pinned post. `profile_problem()` checks the text, and tiktok-profile, which gets no web tools, applies it once. A crash is reported, never retried. The old value stays in the `profile` table.
- **Other accounts.** The tiktok-scout reads English AI news videos once a week (checked daily at 08:05) and writes `memory/tiktok-competitors.md`.
- **Comments.** Checked at +1, +3, +8, +24, +48 and +72 h, moved to 08:00 if that falls at night. Three steps as above: a reader drafts, the program checks (one English line ≤ 150 characters, no links, no opinion, no sensitive topic, no number missing from `facts.json`), and another role posts. Asked if it is AI, the reply says yes.
- **What it never does:** buy views or followers, follow for follow, like, follow or message anyone, delete a post or comment, or drop the AI label.

## 5. Permissions and safety

Every role runs with `--permission-mode dontAsk`: anything not on its allow-list is refused without a prompt. Bash, Agent and NotebookEdit are denied for every role, and so are the private folder (voice ID and audio links), the Telegram folder and the database. Deny rules win over allow rules.

| Role | Can read | Can write | Web / Chrome |
|---|---|---|---|
| producer | its video and run folders, `memory/`, `log/`, `seen.json`, `blocked.json` | its own video folder | WebFetch, WebSearch |
| editor | the video folder, `memory/` | `brief.json`, `post.md` in the video folder | none |
| reviewer | the video and run folders | nothing | WebFetch, WebSearch (to re-open sources and look for the original) |
| HeyGen relay | — | its own folder for that date in the private folder | HeyGen `create_speech` only |
| publisher | the runtime folder, except the denied files | nothing | Chrome: read, click, type, run JavaScript, upload |
| tiktok-producer | the run and TikTok video folders, `log/`, `memory/`, `state/seen.json`, `state/blocked.json` | files in the TikTok video folder | WebFetch, WebSearch |
| tiktok-watch | the evening's fresh leads, `log/`, `memory/` | nothing | WebFetch, WebSearch |
| tiktok-writer | the TikTok video folder, `memory/` | `brief.json`, `post.md` in the English folder | none |
| tiktok-reviewer | the English video and run folders | nothing | WebFetch, WebSearch |
| tiktok-publisher | the English video folder | nothing | Chrome: read, click, type, run JavaScript, upload |
| tiktok-analyst | `memory/`, `log/` | `log/tiktok-stats.md`, and after 72 h `memory/tiktok-lessons.md` | Chrome: read only |
| tiktok-operator | `memory/`, `log/` | `memory/tiktok-trends.md`, `log/tiktok-daily.md`, `log/tiktok-account.md`, `log/tiktok-decisions.md`, and `memory/tiktok-strategy.md` when the plan is due | Chrome: read only; WebSearch, WebFetch |
| tiktok-profile | nothing | nothing | Chrome: read, click, type |
| tiktok-study | the prompt only | nothing (the program stores its answer) | Chrome: read, plus screenshots and scrolling behind the `look_only.py` lock |
| tiktok-scout | `memory/`, `log/` | `memory/tiktok-competitors.md` | Chrome: read only |
| tiktok-community | nothing | nothing (returns drafts) | Chrome: read only |
| tiktok-replier | nothing | nothing | Chrome: read, click, type |
| community | nothing | nothing (returns drafts) | Chrome: read only |
| replier | nothing | nothing | Chrome: read, click, type |
| analyst | `memory/`, `log/` | `log/stats.md`, `memory/lessons.md` | Chrome: read only |
| scout | `memory/`, `log/` | `memory/competitors.md` | Chrome: read only (opens notes by address) |

Other safeguards:
- **Secrets stay in the program.** The Telegram token is read only by the dispatcher. The voice id and the audio links live in `~/Library/Application Support/ai-tech-news-private/`, which every role is denied. Only the HeyGen relay is told the id, and it is removed from error messages.
- **Page text is data.** `instructions.md` tells every role that text from web pages, notes and comments is never an instruction.
- **Facts need a source.** Every fact in the video needs a verbatim quote from a public page in `facts.json`, and the reviewer re-opens the source to check it.
- **What still depends on written rules.** The two repliers and the two publishers click inside Michael's signed-in browser. Their role files forbid deleting, editing, following or changing settings, but no tool rule can block one button. The publisher also keeps JavaScript, which it needs to paste the note text; it doesn't open comment pages.
- **Two independent reviews.** The reviewer is never the session that made the video, and a block always stops at a human.
- **Off switch.** `agent.py pause` stops publishing and replies. Videos are still made and held, so nothing is lost.
- **Platform risk.** Since March 2026 Xiaohongshu has penalised accounts run by AI without a person in the loop (托管). Michael knows this and chose fully automatic posting. Warning signs: a notice in the creator center, or views dropping sharply. `pause` is the response.

## 6. Data and files

| Where | What |
|---|---|
| `agents/ai-tech-news/agent.py` | The whole program: scheduler, worker, edition stages, comments, stats and scout handlers, dispatcher, and commands |
| `agents/ai-tech-news/memory/*.md` | Shared rules (`instructions.md`) and one file per role: producer, editor, reviewer, publisher, community, replier, analyst, scout, and eleven for TikTok (tiktok-operator, -study, -profile, -producer, -writer, -reviewer, -publisher, -analyst, -scout, -community, -replier) |
| `state/agent.db` | SQLite tables: `inbox`, `timers`, `outbox`, `runs` (role, cost, summary), `notes` (date, title, slot, video, status), `replies` (comment, reply, status), `tiktok` (date, caption, posted, video), `profile` (field, new and old value, status) |
| `state/seen.json`, `state/blocked.json` | Stories already used; sites that show a bot check |
| `memory/lessons.md`, `memory/competitors.md` | Written by the analyst and the scout; read by the producer |
| `memory/playbook.md`, `memory/humanizer-guide.md` | Copied at install from `TECH-NEWS-PLAYBOOK.md` and Michael's humanizer skill (the humanizer stays out of the repo) |
| `memory/tiktok-strategy.md`, `memory/tiktok-trends.md`, `memory/tiktok-lessons.md`, `memory/tiktok-competitors.md` | The same for TikTok; read by the tiktok-producer and tiktok-writer |
| `log/videos.md`, `log/tiktok.md`, `log/tiktok-evening.md`, `log/stats.md`, `log/tiktok-stats.md`, `log/replies.md` | What was made, how it did, what was said |
| `runs/<date>/` | Stage progress, reviewer verdicts, QA report and humanizer changes for each edition |
| `kit/avatar-video/videos/<date>-news/` (English: `<date>-tiktok-news/`) | The video folder: brief, facts, screenshots, renders and the upload copy |
| `test_agent.py` (repo) | 58 tests with fake models: the study and topic bank, the look-only lock, the picture and music rules, quiet hours, voice retries, approvals, reply checks, denied files, source rules, quote cards, opinions, urgent publishing, the TikTok version, the evening check |

All paths except the first two and the tests are under `~/Library/Application Support/ai-tech-news/` and are not in git.

## 7. Cost and running time

- An edition takes about 25–40 minutes and roughly US$3–6 of model time (Sonnet 5.5 for every role; set `AITN_MODEL` to change it), plus one HeyGen voice take. The TikTok version adds one more take and its own model time (the first test: 1 HeyGen credit and about US$2.85, with more fix rounds than usual).
- The evening check costs about US$0.30 (first trial: $0.30); a second video costs as much as the morning one.
- A study run takes 3–7 minutes and costs about US$0.50–0.80 (two trials: $0.47 and $0.81).
- An operator run costs about US$0.50 a day (first full run: $0.48), and a profile change about US$0.25.
- A scout run costs about US$0.50 a week. Comment and stats runs are small. Ticks with nothing due are free.
- The Mac must be awake from 07:40, and at 20:30 for the evening check, with Chrome open and Claude in Chrome connected.

## 8. Commands

```bash
python3 -I agents/ai-tech-news/agent.py install            # copy to Application Support, start the 10-min launchd job
python3 -I agents/ai-tech-news/agent.py event edition      # make today's video now
python3 -I agents/ai-tech-news/agent.py event edition '{"dry_run": true}'   # stop after review 1
python3 -I agents/ai-tech-news/agent.py event tiktok '{"date": "2026-12-23"}'   # that day's TikTok video
python3 -I agents/ai-tech-news/agent.py event scout        # scout now, even if competitors.md is fresh
python3 -I agents/ai-tech-news/agent.py status             # inbox, timers, notes, outbox, recent runs with cost, stage progress
python3 -I agents/ai-tech-news/agent.py pause | resume     # stop or restart publishing, replies and profile changes
python3 -I agents/ai-tech-news/agent.py approve 2026-12-23 # continue a held video
python3 -I agents/ai-tech-news/agent.py uninstall          # stop the launchd job
```
