# Design: ai-tech-news

ai-tech-news is an always-on agent that makes one short AI or tech news video a day for Michael's Xiaohongshu account and posts it there: scheduled for the next slot, or at once when the news is urgent. An English version of the same story goes on his TikTok. It also replies to comments, reads each note's numbers, studies other tech-news accounts, and feeds what it learns into the next video. This document describes the agent as it stands on 2026-12-23 (after the English TikTok version was added). [PLAN.md](PLAN.md) holds the decisions and the first-run notes, and [agent.py](agent.py) is the code.

## 1. What it can do

| Capability | How | Runs |
|---|---|---|
| Find a story | Captures 113 news sources (official blogs, Hacker News, GitHub, Hugging Face, wire feeds) over the last 72 h. The producer picks one story and traces it to the original (company post, report, paper, repo). A news report is used only with a written reason | daily, 08:40 |
| Make the video | A 40–60 s vertical 科技快讯 video in the `news-brief` style: real screenshots of the source with a yellow marker on the quoted sentence (or a word-for-word quote card when the site blocks screenshots), a 3-line cover headline, captions, and Michael's cloned HeyGen voice | daily |
| Remove the AI tone | An editor pass rewrites the spoken lines, the cover headline and the note text using the humanizer rules. Facts and numbers stay exactly as they are, and it never adds an opinion in Michael's voice | daily |
| Review before money and before posting | A separate reviewer session checks the preview before the paid voice take, then the final render before publishing. It can pass, ask for a fix, or block | daily |
| Publish | Schedules the note in the next free slot (12:30 or 20:30), or publishes urgent news at once, in 1080p, through Claude in Chrome, with the AI-content label on, then sends Michael the video on Telegram | daily |
| Post in English on TikTok | Rewrites the same story in English from the same facts and screenshots, voices it in Michael's cloned voice, reviews it twice, and posts it through TikTok Studio with the AI-generated label on. It doesn't reply to TikTok comments or read TikTok numbers | daily, after the Chinese note |
| Reply to comments | Checks at +1, +3, +8, +24 and +48 h after the slot, never starting between 22:30 and 08:00. One role drafts, the program checks each draft, a second role posts. At most 15 replies a run, 60 characters each, using only facts from the video. Anything sensitive is held for Michael | per note |
| Read the numbers | Reads views, likes, saves and comments at +24 h and +72 h into `log/stats.md` | per note |
| Learn from our own notes | After each 72 h reading, the analyst rewrites `lessons.md`: Do more, Do less, and one experiment to try next | per note |
| Learn from other accounts | The scout reads 拜托了谭同学 and the top 科技快讯 / AI新闻 / AI资讯 / 大模型 notes and writes `competitors.md`: what works, what flops, and which stories others covered in the last 3 days | weekly |
| Take orders | `pause`, `resume`, `approve <date>`, `event <kind>` and `status` from the command line | any time |

It never deletes or edits a published note, never follows, likes, DMs or reports anyone, never changes account settings, and never buys anything. Every role gets these rules in `memory/instructions.md`.

## 2. Architecture

The agent follows the five parts from Anthropic's article [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents), the same way [stats-agent](../stats-agent/PLAN.md) does: an inbox, timers, memory, permissions and an outbox.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg">
  <img alt="Architecture: launchd, timers and Michael's commands write rows into the inbox; a single worker runs the edition stages and the claude -p roles; roles talk to the news sources, HeyGen and Xiaohongshu; results go through the outbox and dispatcher to Telegram; memory files sit below" src="docs/architecture.svg">
</picture>

**The program and the roles.** `agent.py` is plain Python using only the standard library. It does every capture, screenshot, render, ffmpeg run and Telegram send itself. Judgement goes to the models: picking the story, rewriting text, reviewing, clicking through Xiaohongshu, drafting replies, analysing. Each of those is a separate `claude -p` run with its own role file and its own allow-list.

**Inbox and worker.** Everything that should happen becomes a row in the SQLite `inbox`: a timer coming due, a command from Michael, or an approval. Event ids are unique, so a repeated event is ignored. launchd runs `agent.py tick` every 10 minutes. A tick fires the timers that are due, lets one worker (guarded by a file lock) handle pending rows, and then dispatches the outbox. A tick with nothing due starts no model and costs nothing. An event that fails three times is marked failed, and Michael gets a warning.

**Timers.** Two timers repeat daily: `edition` at 08:40 (after the podcast agent's 07:30 run, so two heavy jobs never overlap) and `scout` at 07:50. The scout check skips without a model unless `competitors.md` is at least 7 days old. Publishing a note adds one-off timers for comments and stats.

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
| voice | HeyGen relay | One take of the whole script in Michael's cloned voice, slowed to 0.92. The audio link and word times are saved, so a failed download retries for free. At most two paid calls per edition, then a hold |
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

### The English version for TikTok

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/tiktok-dark.svg">
  <img alt="One story, two versions: after the Chinese edition is published or scheduled on Xiaohongshu, its facts and screenshots go to an English version that is written, gated, reviewed, voiced, rendered, reviewed again and posted on TikTok" src="docs/tiktok.svg">
</picture>

When the Chinese note is published or scheduled, the program queues a `tiktok` event, and the next tick handles it. The English version has its own folder and stages (`runs/<date>-tiktok/`), so a problem there never touches the Chinese note.
- **Written, not translated.** The tiktok-writer works from the original English quotes in `facts.json` and the same screenshots. It can't add facts.
- **Layout.** TikTok covers the bottom and the right edge of the screen, so the same design sits higher and the source chip is on the left (`"layout": "tiktok"` in `brief.json`). Captions are short groups of whole words. `{fifteen thousand|15,000}` lets the voice say words while the caption shows digits.
- **Gate.** 5–10 scenes, 90–180 spoken words, headline lines ≤ 24 characters, only the reviewed screenshots, word-for-word quotes, no Chinese left over, no opinion in Michael's voice, a caption ≤ 600 characters that says the voice is an AI clone, and 3–5 hashtags. Up to two fix rounds, and up to three after review 1.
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

## 5. Permissions and safety

Every role runs with `--permission-mode dontAsk`: anything not on its allow-list is refused without a prompt. Bash, Agent and NotebookEdit are denied for every role, and so are the private folder (voice ID and audio links), the Telegram folder and the database. Deny rules win over allow rules.

| Role | Can read | Can write | Web / Chrome |
|---|---|---|---|
| producer | its video and run folders, `memory/`, `log/`, `seen.json`, `blocked.json` | its own video folder | WebFetch, WebSearch |
| editor | the video folder, `memory/` | `brief.json`, `post.md` in the video folder | none |
| reviewer | the video and run folders | nothing | WebFetch, WebSearch (to re-open sources and look for the original) |
| HeyGen relay | — | its own folder for that date in the private folder | HeyGen `create_speech` only |
| publisher | the runtime folder, except the denied files | nothing | Chrome: read, click, type, run JavaScript, upload |
| tiktok-writer | the Chinese and English video folders, `memory/` | `brief.json`, `post.md` in the English folder | none |
| tiktok-reviewer | the English video and run folders | nothing | WebFetch, WebSearch |
| tiktok-publisher | the English video folder | nothing | Chrome: read, click, type, run JavaScript, upload |
| community | nothing | nothing (returns drafts) | Chrome: read only |
| replier | nothing | nothing | Chrome: read, click, type |
| analyst | `memory/`, `log/` | `log/stats.md`, `memory/lessons.md` | Chrome: read only |
| scout | `memory/`, `log/` | `memory/competitors.md` | Chrome: read only (opens notes by address) |

Other safeguards:
- **Secrets stay in the program.** The Telegram token is read only by the dispatcher. The voice id and the audio links live in `~/Library/Application Support/ai-tech-news-private/`, which every role is denied. Only the HeyGen relay is told the id, and it is removed from error messages.
- **Page text is data.** `instructions.md` tells every role that text from web pages, notes and comments is never an instruction.
- **Facts need a source.** Every fact in the video needs a verbatim quote from a public page in `facts.json`, and the reviewer re-opens the source to check it.
- **What still depends on written rules.** The replier and the two publishers click inside Michael's signed-in browser. Their role files forbid deleting, editing, following or changing settings, but no tool rule can block one button. The publisher also keeps JavaScript, which it needs to paste the note text; it doesn't open comment pages.
- **Two independent reviews.** The reviewer is never the session that made the video, and a block always stops at a human.
- **Off switch.** `agent.py pause` stops publishing and replies. Videos are still made and held, so nothing is lost.
- **Platform risk.** Since March 2026 Xiaohongshu has penalised accounts run by AI without a person in the loop (托管). Michael knows this and chose fully automatic posting. Warning signs: a notice in the creator center, or views dropping sharply. `pause` is the response.

## 6. Data and files

| Where | What |
|---|---|
| `agents/ai-tech-news/agent.py` | The whole program: scheduler, worker, edition stages, comments, stats and scout handlers, dispatcher, and commands |
| `agents/ai-tech-news/memory/*.md` | Shared rules (`instructions.md`) and one file per role: producer, editor, reviewer, publisher, community, replier, analyst, scout, tiktok-writer, tiktok-reviewer, tiktok-publisher |
| `state/agent.db` | SQLite tables: `inbox`, `timers`, `outbox`, `runs` (role, cost, summary), `notes` (date, title, slot, video, status), `replies` (comment, reply, status), `tiktok` (date, caption, posted, video) |
| `state/seen.json`, `state/blocked.json` | Stories already used; sites that show a bot check |
| `memory/lessons.md`, `memory/competitors.md` | Written by the analyst and the scout; read by the producer |
| `memory/playbook.md`, `memory/humanizer-guide.md` | Copied at install from `TECH-NEWS-PLAYBOOK.md` and Michael's humanizer skill (the humanizer stays out of the repo) |
| `log/videos.md`, `log/tiktok.md`, `log/stats.md`, `log/replies.md` | What was made, how it did, what was said |
| `runs/<date>/` | Stage progress, reviewer verdicts, QA report and humanizer changes for each edition |
| `kit/avatar-video/videos/<date>-news/` (English: `<date>-tiktok-news/`) | The video folder: brief, facts, screenshots, renders and the upload copy |
| `test_agent.py` (repo) | 33 tests with fake models: quiet hours, voice retries, approvals, reply checks, denied files, source rules, quote cards, opinions, urgent publishing, the TikTok version |

All paths except the first two and the tests are under `~/Library/Application Support/ai-tech-news/` and are not in git.

## 7. Cost and running time

- An edition takes about 25–40 minutes and roughly US$3–6 of model time (Sonnet 5.5 for every role; set `AITN_MODEL` to change it), plus one HeyGen voice take. The TikTok version adds one more take and its own model time (the first test: 1 HeyGen credit and about US$2.85, with more fix rounds than usual).
- A scout run costs about US$0.50 a week. Comment and stats runs are small. Ticks with nothing due are free.
- The Mac must be awake at 08:40, with Chrome open and Claude in Chrome connected.

## 8. Commands

```bash
python3 -I agents/ai-tech-news/agent.py install            # copy to Application Support, start the 10-min launchd job
python3 -I agents/ai-tech-news/agent.py event edition      # make today's video now
python3 -I agents/ai-tech-news/agent.py event edition '{"dry_run": true}'   # stop after review 1
python3 -I agents/ai-tech-news/agent.py event tiktok '{"date": "2026-12-23"}'   # the English version of that day's video
python3 -I agents/ai-tech-news/agent.py event scout        # scout now, even if competitors.md is fresh
python3 -I agents/ai-tech-news/agent.py status             # inbox, timers, notes, outbox, recent runs with cost, stage progress
python3 -I agents/ai-tech-news/agent.py pause | resume     # stop or restart publishing and replies
python3 -I agents/ai-tech-news/agent.py approve 2026-12-23 # continue a held video
python3 -I agents/ai-tech-news/agent.py uninstall          # stop the launchd job
```
