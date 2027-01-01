# Design: ai-tech-news

ai-tech-news is an always-on agent that runs a TikTok account, and can post the same video on YouTube Shorts and X. It was made for Michael's account; since 2026-12-31 its platforms, topic, notifications and how much it does alone are settings (section 2). The rest of this document describes it with Michael's settings, and says where a setting changes something. Every day it makes one short English news video (for Michael: AI and tech) on the story most likely to get views, posts it, answers comments and reads the numbers. It also watches popular videos, checks search demand and trends, keeps the channel plan and the profile, and feeds what it learns into the next video. This document describes the agent as it stands on 2026-12-31. Its former Xiaohongshu side was removed on 2026-12-24 (it is still in git, before that date). To build an agent like this for your own work, start with [BUILD-YOUR-OWN.md](../BUILD-YOUR-OWN.md). [PLAN.md](PLAN.md) holds the decisions, and [agent.py](agent.py) is the code.

## 1. What it can do

| Capability | How | Runs |
|---|---|---|
| **Pick a story** | The tiktok-producer takes the leads from the topic's news sources (`ai-tech` has 113: official blogs, Hacker News, GitHub, Hugging Face, wire feeds), scores them on five points (stops the scroll, matters to many, early, useful, proof on screen) and traces the winner to its original | daily, 08:10 |
| **Catch big news** | An evening check looks only at leads under 12 hours old. The tiktok-watch role judges, the program checks its answer, and only a big story gets a second video. Otherwise it stays silent | daily, 20:30; at most 2 posts a day |
| **Make and post** | Tells the story in English (under 45 s, or 45–75 s with 2–3 sources), shows it with clips, charts, photos and labelled AI illustrations over quiet music, voices it in Michael's cloned voice, reviews it twice, and posts it on each platform that is on, with an AI label | daily, as soon as it passes |
| **Study popular videos** | tiktok-study finds 3–5 videos on the topic that did far better than usual, watches them through screenshots with clicks locked, and brings back one lesson with links and numbers. The program checks each record before the operator sees it | daily, 07:15 |
| **Topic bank** | Ideas from popular videos, search demand and our own comments, each with a source and an expiry date (`log/tiktok-topics.json`). On a day without a strong fresh story the producer makes an explainer from one, and still needs a real source | all day |
| **Operate the account** | The tiktok-operator reads our numbers, names the weak point, checks search demand and trends, uses the popular-video lesson, checks whether the newest video followed its brief, and writes today's brief (`tiktok-trends.md`) and a decision with its expected result. When the channel plan is 3 days old it rewrites `tiktok-strategy.md`: the promise, content pillars, one test at a time, the posting hour | daily, 07:40 |
| **Keep the profile** | The operator proposes a bio, name or pinned post, the program checks it, and tiktok-profile applies it. Michael gets a message with the old and new text | when needed, at most once in 7 days per field |
| **Learn** | Reads watch time, watched-full %, shares and new followers at +24 h and +72 h, rewrites `tiktok-lessons.md` with one experiment at a time, and studies similar accounts | per post; scout weekly |
| **Answer comments** | Checks at +1, +3, +8, +24, +48 and +72 h, never starting between 22:30 and 08:00. One role drafts, the program checks each draft, a second role posts, or waits for an OK when comments are on `ask`. TikTok only. At most 15 replies a run, one English line each, using only facts from the video. Anything sensitive is held for Michael | per post |
| **Review** | A separate session checks the preview before the paid voice take, then the final render before posting. It can pass, ask for a fix, or block | every video |
| **Follow settings** | `setup` asks, `settings` checks: platforms, topic, notifications, `auto` / `ask` / `off`, extras, times, name | any time; used from the next 10-minute check |
| Take orders | `pause`, `resume`, `approve <date>`, `skip <date>`, `event <kind>` and `status` from the command line; approve, skip or change a held video, or talk to the agent, from Telegram | any time, answered in about a minute |

It never deletes or edits a published post, never follows, likes, DMs or reports anyone, never changes account settings (one exception: the TikTok bio, name and pinned post, after the program checks them), and never buys anything. Every role gets these rules in `memory/instructions.md`.

## 2. Settings: what each owner chooses

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/settings-dark.svg">
  <img alt="settings.json, written by agent.py setup, chooses the topic, the platforms, how much the agent does alone, how it reports, and extras, times and name. Real sources, two reviews, the AI label, the never list and the OK for a platform's first video stay the same for everyone" src="docs/settings.svg">
</picture>

Since 2026-12-31 the choices are in one file, `~/Library/Application Support/ai-tech-news/settings.json`. `agent.py setup` asks for them, and `agent.py settings` shows and checks them. A running agent uses a change from its next 10-minute check, without a new install.

| Setting | Choices | Michael's |
|---|---|---|
| `platforms` | `tiktok`, `youtube`, `x`, each `auto`, `ask` or `off` | TikTok `auto`, the others `off` |
| `comments` (TikTok) | `auto`, `ask` (one OK for all waiting answers), `off` | `auto` |
| `notify` | `telegram`, `slack`, `discord`, `log` | `telegram` |
| `topic` | a folder in `topics/`: `ai-tech`, `space-science` or your own | `ai-tech` |
| `extras` | `evening_check`, `operator`, `study`, `scout`: `true` or `false` | all on |
| `times` | the daily times, on this computer's clock | 07:15, 07:40, 08:05, 08:10, 20:30 |
| `owner` | `name`, `brand` (tag in the video), `window` | Michael |

- **Several platforms, one video.** The writer adds a YouTube title and description and a short X text, and the gate and reviewer check them. Each platform is then posted and saved on its own (`publish_all`). One that fails is tried again alone, so the others never post twice.
- **`ask`** holds the finished video until you approve it. The first video on any platform waits too, even with `auto`.
- **TikTok is the full platform.** Comments, numbers, profile, operator, study and scout read TikTok only, and stop when it is off. YouTube and X only get the post.
- **Telegram is the full channel,** with buttons, changes and live chat. Slack and Discord get messages through a webhook (`agent.py connect slack`), and `log` writes `log/messages.md`. There you decide with `agent.py approve <date>` or `skip <date>`, and each hold shows the exact command.
- **A topic folder** has `topic.json` (words for the roles, and `avoid`: topics it also never touches), `sources.json` and `interests.json`. To make your own, copy `topics/space-science`, change the three files, run `install`, then choose it in `setup`. Ideas in the topic bank stay with their topic.
- **Words in role files.** `{{owner}}`, `{{brand}}`, `{{news}}` and the like are filled in when a role starts. What only one owner's roles must know goes in `memory/owner-notes.md` in the runtime folder, which is not in git.
- **A mistake in the file** never stops the agent. It keeps the last good settings and tells you once what is wrong.
- **Not a setting:** the hard limits in `memory/instructions.md`, the sources and quotes, both reviews, and the AI label.

**A new platform** needs an entry in `parts/platforms.py`, a `memory/<name>-publisher.md` role and a test. **A new one-way channel** needs an entry and a branch in `parts/channels.py`. Event, table and file names still start with `tiktok`, so running agents keep their data.

## 3. Architecture

The agent follows the five parts from Anthropic's article [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents), the same way [stats-agent](../stats-agent/PLAN.md) does: an inbox, timers, memory, permissions and an outbox.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg">
  <img alt="Architecture: launchd, timers and Michael's commands write rows into the inbox, and so does an always-on listener that reads Michael's answers from Telegram and chats with him through the read-only tiktok-chat role; a single worker runs the video stages and the claude -p roles; settings.json decides the platforms, topic, channel and times; the program and the roles talk to the topic's news sources, HeyGen, and TikTok, YouTube or X; results go through the outbox and dispatcher to Telegram, Slack, Discord or a log file; memory files sit below" src="docs/architecture.svg">
</picture>

**The program and the roles.** `agent.py` is plain Python using only the standard library. It does every capture, screenshot, render, ffmpeg run and message itself. Four small modules in `parts/` hold what can be swapped: `settings.py`, `platforms.py`, `channels.py` and `topics.py`. Judgement goes to the models: picking the story, rewriting text, reviewing, clicking through the posting sites, drafting replies, analysing. Each of those is a separate `claude -p` run with its own role file and its own allow-list.

**Inbox and worker.** Everything that should happen becomes a row in the SQLite `inbox`: a timer coming due, a command from Michael, or an approval. Event ids are unique, so a repeated event is ignored. launchd runs `agent.py tick` every 10 minutes. A tick fires the timers that are due, lets one worker (guarded by a file lock) handle pending rows, and then dispatches the outbox. A tick with nothing due starts no model and costs nothing. An event that fails three times is marked failed, and Michael gets a warning.

**Settings.** Every start of the program reads `settings.json`, checks it and brings the daily timers in line. A changed time counts from its next turn, and a timer that was off never catches up. The listener runs all the time, so it stops when the file changes and launchd starts it again.

**Timers.** Up to five timers repeat daily (Michael's times): `tiktok-study` at 07:15, `tiktok-operator` at 07:40, `tiktok-scout` at 08:05, `tiktok` at 08:10 and `tiktok-evening` at 20:30 (the morning ones run after the podcast agent's 07:30 run; the scout skips without a model while its file is fresh). Posting a video adds one-off timers for comments and numbers. A timer left over from an older version is switched off when the program starts.

**Outbox.** Roles never message Michael directly. The program writes rows to the `outbox`, and the dispatcher sends them to the chosen channel: the video after posting, holds with their reason, comments held for Michael, lessons, and failure warnings. Telegram goes through the Bot API. Slack and Discord get a webhook call, where a stranger's comment can't ping anyone. Slack can't take the video, so the message gives its path. A message that can't be sent stays in the outbox and is tried again.

**Answers from Telegram.** This part and the next need `notify: telegram`; on the other channels Michael decides in the Terminal. With a bot of its own (`connect telegram`), the agent sends a hold with the finished video or a silent draft and two buttons: Approve (Try again when there is no draft) and Skip. A second launchd job (`agent.py listen`, always on; only a chat starts a model) keeps a request to Telegram open, so a tap is checked and confirmed within seconds. It then starts the worker; if that is busy, the work waits for the first tick after the running job. The listener also sends waiting messages while a video is being made; a file lock keeps the two jobs from sending one twice. A typed reply to a hold is asked about first ("Use this as a change?"). A confirmed change goes to the writer, then through the gate and both reviews again; if the spoken text changed after the voice take, that is a second paid take. Each hold message belongs to one hold: a tap on an old message changes nothing. The first bot can't be used for this, because a bot token has only one reader and Michael's Telegram sessions use it. If the second bot refuses a message, the first one sends it without buttons.

**Talking to the agent.** Anything else Michael types, or a reply to any message that isn't a hold, goes to `operator_notes` with the message it answers. The listener then runs `tiktok-chat` in a thread of its own, outside the worker and its lock, so there is an answer in about a minute even while a video is made. Telegram shows "typing..." until then. The role gets the new messages, the talk before, the holds, the next runs and the last jobs; it can read `log/`, `memory/` and TikTok Studio, and can change or start nothing. Messages typed during an answer are next; one chat runs at a time. The next operator run gets each message with its answer and acts on it. After 3 failed tries Michael is told and the operator answers. Being offline costs no try. Roles can't read the database, so only these two see his messages.

**Michael's own posts.** He also posts on this account. A post that is in Studio but not in `log/tiktok.md` is his: the operator logs it with `[Michael]`, keeps it out of the agent's averages and learns from it when it does better.

**Where it runs.** The runtime lives in `~/Library/Application Support/ai-tech-news/`, outside the repo. macOS blocks background jobs from reading `~/Documents`, so `install` copies the program, `parts/`, `topics/`, the role files and the skill scripts into a `kit/` folder that mirrors the repo layout. Run `install` again after changing the code, the rules, a topic folder or the skills. A change in `settings.json` needs no install.

## 4. One video, start to finish

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/tiktok-dark.svg">
  <img alt="The TikTok account: at 07:15 the study watches 3-5 popular videos and brings one lesson; at 07:40 the operator reads our numbers, checks the market and writes today's brief; then one story is picked from fresh news or the topic bank, then the English video is written, gated, reviewed, voiced, rendered, reviewed again and posted; its numbers become lessons for the next pick" src="docs/tiktok.svg">
</picture>

The study watches popular videos at 07:15, the operator writes today's brief at 07:40, and the `tiktok` timer fires at 08:10. Each video has its own folder, and every finished stage is written to `runs/<date>-tiktok/stages.json`. If the Mac sleeps or a stage crashes, the next attempt resumes from the stage that didn't finish.

| Stage | Done by | What happens |
|---|---|---|
| capture | program | Runs the podcast agent's `capture.py` and `ledger.py` over the topic's sources (113 for `ai-tech`) with a 72 h window, giving `runs/<date>/ledger/candidates.md` |
| pick | tiktok-producer, then program | One story: `pick.json`, `facts.json` (verbatim quotes with URLs, 2–3 pages), `shots.json`, `clips.json`. The program takes the screenshots with `shoot.mjs` (marker on the quoted sentence, ads stripped), cuts the clips and checks the source rules. Up to two fix rounds |
| write | tiktok-writer, then program | `brief.json` (scenes and spoken lines), `pictures.json`, `post.md` (caption and hashtags, plus a YouTube and an X text when those are on), then the gate and the pictures: free photos and up to 6 HeyGen illustrations. Up to two fix rounds |
| review 1 | tiktok-reviewer | Sees a silent render, re-opens the sources, and checks facts, English, opinions, banned topics, pictures and hook. Runs **before** the voice take is paid. Each issue is a real fault or a suggestion: suggestions get one fix round and never hold a video. Scene count and length are the program's, not the reviewer's. A fault only in `pick.json`, the producer's private note, never counts |
| voice | HeyGen relay | One take in Michael's cloned voice, slowed to 0.84 (about 185 words a minute). The audio link and word times are saved, so a failed download retries for free. At most two paid calls per video, then a hold |
| render | program | Builds the voice track, mixes in music and sound effects, renders, syncs captions, runs `qa.py` (loudness, gaps, length) and makes a 1080×1920 upload copy under 9.5 MB (720p only if nothing else fits) |
| review 2 | tiktok-reviewer | Checks the final frames and the QA report |
| publish | program, then one publisher role per platform | For each platform that is on and has no post of this video yet: `auto` posts at once, `ask` waits for an OK. `tiktok-publisher` uses TikTok Studio, `youtube-publisher` YouTube Studio, `x-publisher` X. Each checks for a duplicate, uploads, enters the text, sets the site's AI label and posts. The result is saved before the next platform starts |

**When one platform fails,** the others still go out, and the event tries only the missing one again, up to three times. If another platform is waiting for an OK, there is one hold for both, and the OK tries the failed one too. The first post of a video writes its entry in `log/tiktok.md`; the next ones add a line.

**Offline.** Without a connection the worker waits for the next tick, and a try that breaks because the network went away doesn't count toward the three. A capture that brings back no news at all is a failure, never a finished stage.

A `block`, or a gate failure or real fault left after the fix rounds, raises a **hold**: the video stops, and Michael gets the reason (on Telegram with buttons and a video when the agent's own bot is connected; elsewhere with the exact command). `agent.py approve <date>` skips only the check that held it: after a gate hold, review 1 still runs; after a review 1 hold, review 2 still runs; after a voice hold, one more paid take is allowed. An OK for a preview is not an OK to post: a platform on `ask` still waits for the finished video. When there is no finished draft to look at, `approve` refuses and says how to retry. A dry run (`event tiktok '{"dry_run": true}'`) stops after review 1: no voice credits, no post.

**Who calls whom.** The program stays in charge from start to finish. A role gets one task, writes its files or answers with a JSON block, and exits; the program reads the result and decides what comes next. No role calls another role. The HeyGen relays are nested `claude -p` runs that may only call one HeyGen tool and save its answer; the program downloads the audio and pictures itself, so they never need a shell.

### Rules for every video

- **Original source first.** `pick.json` names the source type. A news report (`wire`) or X post needs a reason in `original.why_not`, and at least one fact must come from the picked site. If a site stops the screenshot browser but the page can be read, a `quote` card shows its exact words.
- **Picked for views.** The tiktok-producer scores the leads 0–2 on five points and must state the hook as one sentence of at most 14 words. The program rejects a story that scores 0 on "stops the scroll" or "matters to many people". If no news qualifies, it makes an explainer from the topic bank; if that fails too, the day goes on hold and Michael can choose Try again or Skip.
- **Fresh first.** The source must be at most 24 hours old (or dated today or yesterday when the page shows only a date). An older one passes only with a written reason: what it holds that the outlets left out.
- **The topic bank.** When no fresh lead scores at least 7 of 10, the program asks the producer a second time, now for an explainer from an idea in `log/tiktok-topics.json` (Michael, 2026-12-27). An idea is a direction, not a fact: it needs a real source, at most a year old, and passes the same reviews. The gate rejects words that make it sound like news, and the caption must name the source's month and year. The morning run only.
- **The 20:30 check.** It captures the news again and drops every lead older than 12 hours; with none left, no model starts. The tiktok-watch role looks for one big story, and the program checks its answer: a known publish time, a major vendor's own post with a concrete finding or at least 3 independent outlets, and nothing we covered in the last 48 hours. A story that passes goes through the same steps in `runs/<date>-pm-tiktok/`. If nothing passes, Michael gets no message; `log/tiktok-evening.md` has the reason. The check is skipped from 22:00, when paused, and after 2 posts that day.
- **A story, hook first.** The surprise in the first scene, what happened in order, a turn, and the most memorable fact last. 75–110 spoken words for a thin story, 120–190 (45–75 s) when 2–3 sources give it a real sequence. The tiktok-writer works only from the quotes in `facts.json`. The surprise must come from the facts: no clickbait the video doesn't answer.
- **Layout.** TikTok covers the bottom and the right edge of the screen, so the same design sits higher and the source chip is on the left (`"layout": "tiktok"` in `brief.json`). Captions are whole clauses on up to two lines. `{fifteen thousand|15,000}` lets the voice say words while the caption shows digits.
- **Gate.** 6–16 scenes of at most 22 words, 70–200 spoken words (over 130 needs two source pages), a first scene of at most 16 that opens on a picture, pages of text in at most a third of the scenes and at least one, every illustration and stock photo labelled, a music mood, headline lines ≤ 24 characters, only known pictures, word-for-word quotes, no Chinese left over, no opinion in Michael's voice, a caption ≤ 600 characters that says the voice is an AI clone, and 3–5 hashtags. The YouTube text needs a title of 10–90 characters, a description and `#Shorts`; the X text has at most 270 characters; both say the voice is an AI clone and have no links. Up to two fix rounds, and up to three after review 1. Each fault goes to the owner of the file. The tiktok-producer corrects `facts.json` and `shots.json` before the writer's turn, in separate runs that can each edit only that one file.
- **A screenshot fault** (marker or crop). The producer changes the entry in `shots.json`, and the program checks the change: no entry added or removed, and a new address only if `facts.json` quotes that page. It then retakes only the changed shots in a side folder. A new picture replaces the old one only when the page loaded and every phrase is marked inside the crop; otherwise the old picture and its old entry stay, and the writer is told to prove the line another way, for example with a quote card. When the screenshots were the only fault, the writer isn't called. Before 2027-01-01 such a fault went to the writer, who may not edit `shots.json`; it stopped, and that day's video was held twice.
- **Posting.** At once after review 2. Between 22:30 and 08:00 it waits for 08:00, unless Michael approved it by hand. The first video on a platform always waits for an OK. Each publisher first looks for the same text on its site, so a retry can't post twice.

## 5. After posting: replies, numbers and lessons

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/feedback-dark.svg">
  <img alt="Feedback loop: after posting, comment timers fire at +1, +3, +8, +24, +48 and +72 hours and stats timers at +24 and +72 hours; the analyst writes tiktok-stats.md and rewrites tiktok-lessons.md; the weekly scout rewrites tiktok-competitors.md; both files are loaded into the next producer and writer runs" src="docs/feedback.svg">
</picture>

- **Comments.** Replying takes three steps, so the session that reads strangers' comments can never act on them:
  1. **tiktok-community** reads the comments and returns drafts. It has no click, typing, script or file tools.
  2. **The program** checks each draft: one of our posts, a real post address, one English line of at most 150 characters, no links or contact details, no opinion, no sensitive topic, and no number that isn't in `facts.json`. Anything that fails is held.
  3. **tiktok-replier** posts exactly the approved texts. It can click and type, but it can't run JavaScript or read files.

  With `comments: ask`, checked answers wait after step 2, and one message asks for an OK to post them all. With `off`, comments aren't read.

  Each reply is stored in the `replies` table and marked before posting. If the poster crashes, the reply is reported to Michael and never tried again, so nothing is posted twice. A check that falls in the night moves to 08:00. Asked if it is AI, the reply says yes.
- **Numbers and lessons.** The tiktok-analyst opens each post's analytics page in TikTok Studio, by the link saved in the `tiktok` table (Studio's list loads only the newest 6 posts), at +24 h and +72 h and writes `log/tiktok-stats.md`. After 72 h it rewrites `memory/tiktok-lessons.md`. Watched-full % and average watch time count most, then shares and saves, then followers per view. The writer must apply the lessons and the one open experiment.
- **The channel plan.** The tiktok-operator is the channel manager. Every day it reads each post in TikTok Studio, the newest popular-video study (at most 3 days old), search demand in Creator Search Insights, Google Trends and the day's AI stories, and writes `memory/tiktok-trends.md` for the producer and writer. It must use the study's lesson or say why not, and it compares the newest video with the brief it was made from (kept in `log/tiktok-briefs/`). The program loads a brief only on its own date. When the plan is 3 days old it also searches TikTok's own guides and studies and rewrites `memory/tiktok-strategy.md`, which the producer, writer, analyst and scout load. It names one test that runs for at least 3 posts, and the analyst reports the result. It may choose a posting hour (the program accepts 08:00–22:00 only); otherwise videos go out as soon as they pass.
- **Popular videos.** tiktok-study needs screenshots, and Chrome's screenshot tool can also click. So its run carries a PreToolUse hook, `look_only.py`, that lets through screenshots, zoom, scrolling and waiting, and blocks everything else. It can't write files: `tiktok_study()` keeps a video only with a real address, a like count, a date within 30 days and at least 5 different moments seen, and writes `memory/tiktok-popular.md` and `log/tiktok-study.md`. If the study fails, the operator goes on without it. It can't hear music, other people's comments need a click, and profile pages often show a human check, so "usual likes" comes from the search cards or stays unknown.
- **Ideas for the topic bank.** The study, the operator (search demand) and the comment reader each propose ideas. The program drops duplicates, opinions, sensitive topics and Chinese text, sets an expiry date of at most 30 days, and keeps at most 30 open. It marks an idea as used once its video is posted.
- **Style.** Length, pictures, music and endings are set in `tiktok-writer.md`. The operator can't change them; it sends Michael a style idea with numbers.
- **The profile.** The operator reads the open web, so it has no click tools and only proposes a bio, name or pinned post. `profile_problem()` checks the text, and tiktok-profile, which gets no web tools, applies it once. A crash is reported, never retried. The old value stays in the `profile` table.
- **Other accounts.** The tiktok-scout reads English AI news videos once a week (checked daily at 08:05) and writes `memory/tiktok-competitors.md`.
- **What it never does:** buy views or followers, follow for follow, like, follow or message anyone, delete a post or comment, or drop the AI label.

## 6. Permissions and safety

Every role runs with `--permission-mode dontAsk`: anything not on its allow-list is refused without a prompt. Bash, Agent and NotebookEdit are denied for every role, and so are the private folder (voice ID and audio links), the Telegram folder and the database. Deny rules win over allow rules.

| Role | Can read | Can write | Web / Chrome |
|---|---|---|---|
| HeyGen relays | — | the folder for that video's take or pictures | HeyGen `create_speech` or `create_image` only |
| tiktok-producer | the run and video folders, `log/`, `memory/`, `wiki/`, `state/seen.json`, `state/blocked.json` | files in the video folder | WebFetch, WebSearch |
| tiktok-watch | the evening's fresh leads, `log/`, `memory/` | nothing | WebFetch, WebSearch |
| tiktok-writer | the video folder, `memory/`, `wiki/` | `brief.json`, `pictures.json`, `post.md` in the video folder | none |
| tiktok-reviewer | the video and run folders | nothing | WebFetch, WebSearch |
| tiktok-publisher, youtube-publisher, x-publisher | the video folder | nothing | Chrome: read, click, type, run JavaScript, upload |
| tiktok-chat | `memory/`, `log/` | nothing | Chrome: read only |
| tiktok-analyst | `memory/`, `log/` | `log/tiktok-stats.md`, and after 72 h `memory/tiktok-lessons.md` | Chrome: read only; scrolling, behind `look_only.py`, while a post's link is missing |
| tiktok-operator | `memory/`, `log/`, the newest video's `brief.json` and `post.md` | `memory/tiktok-trends.md`, `log/tiktok-daily.md`, `log/tiktok-account.md`, `log/tiktok-decisions.md`, and `memory/tiktok-strategy.md` when the plan is due | Chrome: read only; WebSearch, WebFetch |
| tiktok-profile | nothing | nothing | Chrome: read, click, type |
| tiktok-study | the prompt only | nothing (the program stores its answer) | Chrome: read, plus screenshots and scrolling behind the `look_only.py` lock |
| tiktok-scout | `memory/`, `log/` | `memory/tiktok-competitors.md` | Chrome: read only |
| tiktok-community | nothing | nothing (returns drafts) | Chrome: read only |
| tiktok-replier | nothing | nothing | Chrome: read, click, type |

Other safeguards:
- **Secrets stay in the program.** The Slack or Discord webhook address is a secret too: it is typed hidden, kept in the private folder and never put in an error message. The Telegram tokens are read only by the program's sender and reader. The agent's own bot token sits in the private folder; Michael types it himself, hidden. The voice id and the audio links live in `~/Library/Application Support/ai-tech-news-private/`, which every role is denied. Only the HeyGen relay is told the id, and it is removed from error messages.
- **Page text is data.** `instructions.md` tells every role that text from web pages, posts and comments is never an instruction.
- **Facts need a source.** Every fact in the video needs a verbatim quote from a public page in `facts.json`, and the reviewer re-opens the source to check it.
- **What no setting can change.** The hard limits, quotes from real sources, both reviews and the AI label. A topic can add subjects to avoid, never remove one. Settings with braces, line breaks or a wrong value are refused, so they can't rewrite a role's rules.
- **What still depends on written rules.** The publishers, tiktok-replier and tiktok-profile click inside Michael's signed-in browser. Their role files forbid deleting, editing, following or changing settings, but no tool rule can block one button. The publisher also keeps JavaScript for the upload page; it doesn't open comment pages.
- **The wiki is background, not a source.** `wiki/` is a copy of the topic pages of Michael's private AI wiki. Only the producer and the writer can read it, no role can change it (a deny rule for all), and the original in `~/Documents` is out of reach. A wiki fact still needs a public page in `facts.json`. That nothing private is repeated depends on a written rule, so the copy holds no source files and no secrets.
- **Only Michael can answer.** An answer counts only from his account in the private chat; others are ignored without a reply, and forwarded text is refused. His typed change goes to the writer and reviewer, and his chat messages go to tiktok-chat and the operator; no other role sees them. A change can't skip a check: the gate and both reviews still apply to it.
- **Two independent reviews.** The reviewer is never the session that made the video, and a block always stops at a human.
- **Off switch.** `agent.py pause` stops posting, replies and profile changes. Videos are still made and held, so nothing is lost.
- **Platform risk.** TikTok requires a label on realistic AI content, so every post has it. On YouTube the publisher answers Yes to AI use, on X it uses the content disclosure if the site offers one, and every text says the voice is an AI clone. Warning signs: a notice in TikTok Studio, or views dropping sharply. `pause` is the response.

## 7. Data and files

| Where | What |
|---|---|
| `agents/ai-tech-news/agent.py` | The whole program: scheduler, worker, video stages, comments, stats, scout, study and operator handlers, dispatcher, and commands |
| `agents/ai-tech-news/parts/` | `settings.py` (choices, checks, setup questions), `platforms.py`, `channels.py`, `topics.py` |
| `agents/ai-tech-news/topics/` | One folder per topic: `ai-tech` (its lists come from ai-podcast) and `space-science` |
| `agents/ai-tech-news/look_only.py` | The lock for tiktok-study: blocks every click and key press in Chrome |
| `agents/ai-tech-news/memory/*.md` | Shared rules (`instructions.md`) and one file for each of the fifteen roles: tiktok-chat, -study, -operator, -producer, -writer, -reviewer, -watch, -publisher, -analyst, -community, -replier, -scout, -profile, and youtube-publisher, x-publisher |
| `state/agent.db` | SQLite tables: `inbox`, `timers`, `outbox`, `runs` (role, cost, summary), `replies` (comment, reply, status), `tiktok` (date, caption, posted, video, link), `posts` (the same for YouTube and X, with the platform), `profile` (field, new and old value, status), `operator_notes` (what Michael typed, what it answers, the reply, when the operator took it up) |
| `../ai-tech-news-private/telegram.json`, `slack.json`, `discord.json`; `state/telegram-offset` | The token of the agent's own bot, the webhook addresses (0600, denied to every role); the last Telegram message it read |
| `runs/<date>-tiktok/asked.json` | The changes Michael asked for on Telegram, for the writer and the reviewer |
| `state/seen.json`, `state/blocked.json` | Stories the capture should skip; sites that show a bot check |
| `wiki/` | Optional: index, concept and entity pages, copied by the wiki's own script after each wiki commit and at install. Never in this repo |
| `memory/humanizer-guide.md` | Copied at install from Michael's humanizer skill (it stays out of the repo); read by the writer |
| `memory/tiktok-strategy.md`, `memory/tiktok-trends.md`, `memory/tiktok-lessons.md`, `memory/tiktok-competitors.md` | The channel plan, today's brief, what our numbers taught us, and what works for others; read by the producer and writer |
| `memory/tiktok-popular.md`, `log/tiktok-study.md` | The newest popular-video study, and all of them; written by the program, read by the operator |
| `log/tiktok-topics.json`, `log/tiktok-briefs/` | The topic bank (idea, source, dates, status); each day's brief |
| `log/tiktok.md`, `log/tiktok-evening.md`, `log/tiktok-stats.md`, `log/replies.md` | What was made, how it did, what was said |
| `runs/<date>/`, `runs/<date>-tiktok/` | The day's news capture; the video's stage progress, reviewer verdicts and QA report |
| `kit/avatar-video/videos/<date>-tiktok-news/` | The video folder: brief, facts, screenshots, clips, pictures, renders and the upload copy |
| `settings.json` | What the owner chose (section 2); `state/settings-good.json` is the last good copy |
| `memory/owner-notes.md` | Optional: what every role should know about this owner |
| `log/messages.md` | The messages, when `notify` is `log` |
| `test_agent.py` (repo) | 111 tests with fake models: the video run, the gate, pictures and music, the study and topic bank, the look-only lock, quiet hours, voice retries, approvals, answers from Telegram, the chat, reply checks, denied files, source rules, the operator, the profile, the evening check, settings and their mistakes, several platforms, comments on ask, Slack and Discord |

All paths except those that start with `agents/` and the tests are under `~/Library/Application Support/ai-tech-news/` and are not in git.

## 8. Cost and running time

- A video takes about 25–40 minutes and a few US dollars of model time (first test: about US$2.85, with more fix rounds than usual; Sonnet 5.5 for every role, set `AITN_MODEL` to change it), plus one HeyGen voice take and 1 credit per illustration.
- Texts for YouTube and X are part of the writer's normal run (adding them to a finished video cost $0.28). A post there adds one publisher run; its cost isn't measured yet.
- The evening check costs about US$0.30 (first trial: $0.30); a second video costs as much as the morning one.
- A study run takes 3–7 minutes and costs about US$0.50–0.80 (two trials: $0.47 and $0.81).
- An operator run costs about US$0.50 a day (first full run: $0.48), and a profile change about US$0.25.
- A scout run costs about US$0.50 a week. Comment and stats runs are small. Ticks with nothing due are free.
- The Mac must be awake from 07:15, and at 20:30 for the evening check, with Chrome open and Claude in Chrome connected.

## 9. Commands

```bash
python3 -I agents/ai-tech-news/agent.py setup                # choose or change the settings
python3 -I agents/ai-tech-news/agent.py settings             # show and check them
python3 -I agents/ai-tech-news/agent.py connect telegram     # or slack, discord (asks for the secret, hidden)
python3 -I agents/ai-tech-news/agent.py try youtube          # is the site signed in? only looks
python3 -I agents/ai-tech-news/agent.py skip 2026-12-23      # don't post a held video
python3 -I agents/ai-tech-news/agent.py install            # copy to Application Support, start the two launchd jobs (10-min worker, Telegram listener)
python3 -I agents/ai-tech-news/agent.py event tiktok       # make today's video now
python3 -I agents/ai-tech-news/agent.py event tiktok '{"dry_run": true}'   # stop after review 1
python3 -I agents/ai-tech-news/agent.py event tiktok-study # also: tiktok-operator, tiktok-scout, tiktok-comments, tiktok-stats
python3 -I agents/ai-tech-news/agent.py status             # inbox, timers, posts, outbox, recent runs with cost, stage progress
python3 -I agents/ai-tech-news/agent.py pause | resume     # stop or restart posting, replies and profile changes
python3 -I agents/ai-tech-news/agent.py approve 2026-12-23 # continue a held video
python3 -I agents/ai-tech-news/agent.py approve comments   # or skip comments: the answers that wait for an OK
python3 -I agents/ai-tech-news/agent.py uninstall          # stop both launchd jobs
```
