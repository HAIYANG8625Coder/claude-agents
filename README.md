# claude-agents

My agents and skills for [Claude Code](https://claude.com/claude-code), built while learning to design and control AI agents in public.

## Repository layout

The repo follows Claude Code's own plugin layout, so each group of skills and subagents is a plugin, and the repo is a plugin marketplace.

```
claude-agents/
├─ .claude-plugin/marketplace.json   the marketplace: lists every plugin below
├─ plugins/                          one folder per plugin (skills + subagents that work together)
│  ├─ x-assistant/                   .claude-plugin/plugin.json, skills/, agents/
│  ├─ avatar-video/
│  ├─ outlook-email/
│  ├─ diagrams/                    chart-draw: clean SVG diagrams for docs
│  ├─ playlet/                       short-drama: AI vertical short dramas, series plan → posted episodes
│  └─ app-builder/                   mobile-app: idea → H5 prototype review → iOS + Android app;
│                                    personal-site: profiles → self-intro site → GitHub Pages;
│                                    christmas-tree: settings → code Christmas tree page → shared link
├─ agents/                           always-on agents: programs that run on their own schedule
│  ├─ BUILD-YOUR-OWN.md              guide: how these agents are designed, and how to build your own (+ docs/ charts)
│  ├─ stats-agent/                   PLAN.md, agent.py, memory/instructions.md
│  ├─ ai-podcast/                    PLAN.md, podcast.py, capture.py, ledger.py, tts.py, sources.json, memory/
│  ├─ sg-podcast/                    the same agent for Singapore news (own sources, rules and 07:30 timer)
│  └─ ai-tech-news/                  PLAN.md, DESIGN.md (+ docs/ charts), agent.py, parts/ (settings, platforms, channels, topics), topics/, memory/ (shared rules + the roles), test_agent.py, look_only.py
├─ .claude/skills/, .claude/agents/  links into plugins/ (so this folder loads them with plain names),
│                                    plus HeyGen's third-party skills pinned in skills-lock.json
├─ x-assistant/                      data for x-assistant: playbook, posts log, cards
├─ avatar-video/                     data for avatar-video: brand, playbooks, video templates (9:16, 16:9, science, tutorial, bun), tools
└─ playlet/                          data for playlet: series bibles, storyboards, episode assets (media git-ignored)
```

**Adding something new**
- A new skill or subagent: put it in `plugins/<plugin>/skills/<name>/SKILL.md` or `plugins/<plugin>/agents/<name>.md`, then link it into `.claude/skills/` or `.claude/agents/` (`ln -s ../../plugins/<plugin>/skills/<name> .claude/skills/<name>`).
- A new plugin: `plugins/<name>/.claude-plugin/plugin.json` (at least `name`), add it to `.claude-plugin/marketplace.json`, and check it with `claude plugin validate .`.
- A new always-on agent: `agents/<name>/` with a `PLAN.md`, its program, and its `memory/`. Its state lives outside the repo.

**Install the plugins somewhere else** (another project, another machine):
```
claude plugin marketplace add HAIYANG8625Coder/claude-agents
claude plugin install x-assistant@claude-agents
```
Installed this way the commands are namespaced (`/x-assistant:x-post`). Some skills still expect this repo's data folders (`x-assistant/`, `avatar-video/`) in the working directory.

## Rules for this repo

Every new feature follows how Claude Code itself organizes skills, subagents and plugins ([plugins](https://code.claude.com/docs/en/plugins), [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)). When Claude Code changes its conventions, update the layout and this section first, then the features.

1. **Every skill and subagent belongs to a plugin.** Its source lives in `plugins/<plugin>/skills/<name>/SKILL.md` or `plugins/<plugin>/agents/<name>.md`, never directly in `.claude/`.
2. **`.claude/skills/` and `.claude/agents/` only hold links** into `plugins/` (so this folder loads them with plain names), plus third-party skills installed by a tool and pinned in `skills-lock.json`. Don't edit third-party skills; update them with their installer.
3. **Group by job.** Skills and subagents that work together go in the same plugin. Start a new plugin only for a new area of work, not for each skill.
4. **Every plugin has a manifest** at `plugins/<name>/.claude-plugin/plugin.json` (`name` matches the folder, plus `version` and `description`) and an entry in `.claude-plugin/marketplace.json`. Bump `version` when a plugin's behaviour changes.
5. **Plugin files stay inside the plugin.** Use the default folders (`skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `bin/`, `scripts/`). Scripts refer to their own files relative to the skill (or `${CLAUDE_PLUGIN_ROOT}` in hooks and MCP config), never with `..` out of the plugin.
6. **Data is not code.** Logs, playbooks, brand files and templates a skill reads or writes live in a top-level data folder named after the plugin (`x-assistant/`, `avatar-video/`). Personal data (voice, ids, recordings, renders) is git-ignored.
7. **Always-on agents go in `agents/<name>/`** with a `PLAN.md` (goal, the five parts, decisions), the program, and `memory/instructions.md`. Their runtime state lives outside the repo (see [agents/README.md](agents/README.md)).
8. **Check before every commit:** `claude plugin validate .` passes, a fresh session lists the new skill or subagent, and no secret or personal file is staged.
9. **Document it here.** A new plugin or agent gets a section in this README (what it does, its commands, its paths), and the layout tree above stays current.

## X assistant (plugin `x-assistant`)

A small multi-agent setup that drafts, reviews, illustrates and publishes posts on X, Xiaohongshu, YouTube and WeChat Channels (视频号) — with a human approval step before anything goes public.

```
/x-research  →  studies popular posts in my niches, updates the playbook
/x-post      →  x-drafter writes 3 drafts → x-reviewer checks them → I pick → posts via Chrome
/x-image     →  on-brand post image from HTML templates, rendered with headless Chrome
/xhs-post    →  Chinese image-and-text note on Xiaohongshu (rednote) with 3:4 swipe cards
/youtube-post →  title, description, tags for a finished video → I approve → uploads in YouTube Studio
/wechat-channels-post →  short title, description, cover for a finished video → I approve → uploads in 视频号助手
/comment-reply →  reads new comments on TikTok, Xiaohongshu, 视频号 and YouTube → drafts short factual replies → I approve → sends one at a time, reads back
```

| Path | What it is |
|---|---|
| `plugins/x-assistant/agents/x-drafter.md` | Writes 3 different drafts using my voice + the playbook |
| `plugins/x-assistant/agents/x-reviewer.md` | Independent review: typos, tone, invented facts, risk, hook strength |
| `plugins/x-assistant/skills/x-post/` | The full flow: draft → review → approve → post → log |
| `plugins/x-assistant/skills/x-research/` | Read-only research of popular posts → `playbook.md` |
| `plugins/x-assistant/skills/x-image/` | 5 templates (hook, list, code, compare, stat), shared `brand.css`, `render.sh` |
| `plugins/x-assistant/skills/xhs-post/` | Xiaohongshu flow + 4 card templates (cover, overview, step, pitfalls) |
| `plugins/x-assistant/skills/youtube-post/` | YouTube upload flow (long videos and Shorts) + `scripts/check.py` for title, description, tag and chapter limits |
| `plugins/x-assistant/skills/wechat-channels-post/` | 视频号 (WeChat Channels) upload flow + `scripts/check.py` for the short-title, symbol, description and hashtag limits |
| `plugins/x-assistant/skills/comment-reply/` | Comment replies: what to answer and what to leave alone, how each platform works, `scripts/check.py` (length limits, double replies) and the 视频号 page helper |
| `x-assistant/playbook.md` | What works on X, learned from real posts |
| `x-assistant/posts.md` | Everything posted so far (agents use it to avoid repeats) |
| `x-assistant/voice.example.md` | Template for your own `voice.md` (mine is kept private) |

## Use it yourself

1. Clone this repo and open the folder in Claude Code.
2. `cp x-assistant/voice.example.md x-assistant/voice.md` and describe yourself.
3. Install the [Claude in Chrome](https://chromewebstore.google.com/detail/fcoeoabgfenejglbffodgkkbkcdhcgfn) extension and sign in to X in Chrome.
4. Run `/x-research`, then `/x-post <topic>`.

`/x-image` needs Google Chrome on macOS (it renders with headless Chrome).

**Xiaohongshu (`/xhs-post`):** connect Claude in Chrome to Claude Code (`claude --chrome` or `/chrome`), log in at xiaohongshu.com in that Chrome profile, and open creator.xiaohongshu.com once to finish its first-time prompts. Then change the card footer in `plugins/x-assistant/skills/xhs-post/templates/` to your own name. The full checklist is in the skill's "Before first use" section.

**YouTube (`/youtube-post <video>`):** the same Chrome profile, signed in to YouTube, with studio.youtube.com opening your channel dashboard. It is a separate skill from the video makers and the other post skills, so one video can go to each platform with its own approval.

**WeChat Channels (`/wechat-channels-post <video>`):** the same Chrome profile, with channels.weixin.qq.com logged in. The login is a QR code you scan with WeChat on your phone, so you do that step yourself each time it expires.

**Comments (`/comment-reply [platform]`):** the same Chrome profile, signed in to the platforms you use. It answers questions and corrections with checked facts, skips debates, and sends nothing until you approve the exact words. Sending has been tested on TikTok, Xiaohongshu and 视频号; on YouTube only reading.

## Build your own always-on agent

[agents/BUILD-YOUR-OWN.md](agents/BUILD-YOUR-OWN.md) is a guide for anyone who wants an agent for their own work: whether you need one, the five parts, how the agents here are built and why, what you need, six steps from a by-hand run to an agent that acts alone, safety rules, and the mistakes we made.

## Always-on stats agent (`agents/stats-agent`)

A small always-on agent built on the five parts from Anthropic's [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents). It mostly sleeps. It wakes up to read Xiaohongshu note stats, writes each note's 24-hour numbers to its own `stats.md` (which `/xhs-post` copies into `x-assistant/posts.md`), and messages me on Telegram only when there is something worth knowing.

| Part | Here |
|---|---|
| Inbox | SQLite `inbox` table. `agent.py event check` only adds a row; one worker (file lock) batches every pending event into one run, and events are deduped by id |
| Timers | Separate `timers` table: a daily digest at 21:15, plus a follow-up for each new note at publish time + 24 h. A scheduler turns due timers into inbox events |
| Memory | `memory/`: `instructions.md` (loaded every run), `notes.md` (what it learned), `reported.md` (what it already told me) |
| Permissions | `claude -p` with an allow-list: it can read the note list in Chrome and read or edit only its own folder. No Bash, no clicks, no publishing. The Telegram token never enters the run |
| Outbox | SQLite `outbox` table. The run returns a message or `null`, and a dispatcher sends it |

`python3 -I agents/stats-agent/agent.py install` copies the agent to `~/Library/Application Support/stats-agent/` and adds a launchd job that ticks every 10 minutes while the Mac is awake. A tick with nothing due starts no model and costs nothing. `status` shows its tables, and `event check` asks for the numbers now. It runs entirely outside `~/Documents`, so it needs no Full Disk Access and can't see your private folders. It needs Chrome open with Claude in Chrome connected.

## Always-on AI podcast (`agents/ai-podcast`)

A private 10–12 minute English AI news episode every morning, sent to Telegram with chapter times and English–Chinese notes. A rebuild of [ningcodes/CommuteAIBrief](https://github.com/ningcodes/CommuteAIBrief) (MIT) on the same five parts as the stats agent.

| Step | Here |
|---|---|
| Capture | `capture.py`: 113 sources (feeds, HN queries, blog listings, release feeds, follow-builders), one frozen 48 h window, a receipt per source. Standard library only; failures are reported, never worked around |
| Ledger | `ledger.py`: dedupe, heat, interest flags, the leads the editor must decide on |
| Collector | `claude -p` session 1: diagnoses failed sources; a new feed is kept only if the program can parse it |
| Editor | `claude -p` session 2 (never the collector's): decides every required lead, shortlists, reads the originals the program fetched, writes script + evidence + notes |
| Gate | quotes must be verbatim in the original, numbers must appear in an original, every decision has a reason; one fix round |
| Voice | `tts.py`: local Qwen3-TTS (MLX) with a fixed built-in speaker, per-chunk QA, AAC via `afconvert` |
| Deliver | Telegram audio + chapters/ledger + notes |

`python3 -I agents/ai-podcast/podcast.py install` copies it to `~/Library/Application Support/ai-podcast/` and adds a launchd job (edition at 08:00). `event edition` makes one now, `status` shows its tables. The voice needs a one-time Python 3.12 venv and a 2.9 GB model; see [agents/ai-podcast/PLAN.md](agents/ai-podcast/PLAN.md).

## Singapore briefing (`agents/sg-podcast`)

The AI podcast pipeline pointed at Singapore: 15 government newsrooms, local and finance media (CNA, The Straits Times, Business Times, The Edge, Mothership, 8world and more), entertainment (8 Days, ST Life), r/singapore and big local creators' YouTube channels, in a 72-hour window. Each episode focuses on immigration, the job market and finance (2 immigration & jobs, 2 finance), plus 1 entertainment story and 1 top news story. It keeps facts apart from opinion and takes no political side. It runs at 07:30 with its own runtime and timer and shares the local voice with `ai-podcast`. Details: [agents/sg-podcast/PLAN.md](agents/sg-podcast/PLAN.md).

## AI tech news videos (`agents/ai-tech-news`)

It runs my TikTok account: every morning at 08:10 it scores the leads for views, picks one story, makes a 30–75 s English video in my cloned voice (product clips, charts, photos and labelled AI illustrations over quiet music), has it reviewed twice and posts it with the AI label on. Stories come from the last 24 hours, and a check at 20:30 adds a second video only for big news under 12 hours old. It reads watch time and followers, turns them into lessons for the next video, studies other AI news accounts and answers comments. A study role watches 3–5 popular AI videos every morning at 07:15 (screenshots only, clicks locked) and brings back one lesson. An operator role runs the account every day at 07:40: it reads the numbers and that lesson, finds the weak point, checks search demand and trends, gives the day's direction, plans the channel every 3 days and keeps the bio, name and pinned post current.

Safeguards: a program gate checks sources, quotes, length, pictures and the AI label; a separate reviewer checks the video **before** the HeyGen voice take and again on the final render; one role reads comments and drafts replies, the program checks them, and another posts them (never at night, at most 15 a run, facts only). Anything risky is held for me on Telegram.

What it does is a choice: `python3 -I agents/ai-tech-news/agent.py setup` asks where to post (TikTok, YouTube Shorts, X), what it may do alone (`auto`, `ask`, `off`), how it reports (Telegram, Slack, Discord or a log file) and which topic it covers. The safety rules are not a setting.

A failed review holds the video. `pause` / `resume` stop and restart posting and replies; `approve <date>` continues a held video. On Telegram I can approve, skip or change a held video, and chat with the agent live: a read-only role answers in about a minute, and the operator follows my wishes from its next run. `python3 -I agents/ai-tech-news/agent.py install` copies it (with its own copy of the skill scripts and node_modules) to `~/Library/Application Support/ai-tech-news/`. Details: [agents/ai-tech-news/PLAN.md](agents/ai-tech-news/PLAN.md); how it works, with charts: [agents/ai-tech-news/DESIGN.md](agents/ai-tech-news/DESIGN.md).

## Avatar video (plugin `avatar-video`)

Videos where my AI twin (HeyGen avatar + my cloned voice) explains a topic, edited in code with [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML → MP4): short vertical clips (`avatar-video`; `voice-video` for my cloned voice over graphics, no face), 9:16 tech news briefs with real source screenshots (`news-brief`), long 16:9 deep-dives of one article or paper (`article-explainer`), ~2 min 16:9 animated science explainers of everyday things (`science-explainer`) 9:16 satellite-map introductions of a city or country and its companies, products and landmarks (`place-map`), and beginner tutorials, a full lesson plus a short from one real demo (`tutorial`).

```
/avatar-video <topic> [xhs|x] [NN s]
  video-scripter writes 2 spoken scripts → video-reviewer checks them → I pick
  → storyboard (I approve before any credits are spent) → voice in one take (I listen)
  → avatar lip-synced to that exact audio → captions, B-roll, cards in HyperFrames
  → preview (I approve) → render → hand off to /xhs-post or /x-post

/article-explainer <url or file>
  read one article or 1–3 papers → RESEARCH.md with every number's figure/table/page
  → chapter outline (I approve) → script, one item per slide (I approve)
  → voice, one take per chapter, joined → 16:9 slide deck (chapter bar, original next to a
  rebuilt Chinese diagram, source line on every slide, cover as frame 0) → render → note text → /xhs-post

/science-explainer <everyday thing>   (e.g. 微波炉为什么能热饭)
  pick an everyday question → RESEARCH.md with every number's source → script written as a chase
  (one object on one journey, "可…" obstacles, one analogy, emotional ending) → animated scenes in code
  + stitched music with hits → placeholder preview (I approve) → my voice in one take, pauses, ducked music
  → render → /xhs-post

/tutorial <what the viewer will be able to do>
  real demo on a copy, every run saved → first 10 seconds (I approve) → script + cards with estimated
  timing (I approve) → my voice, one take per chapter → optional app recording by me → render (I approve)
  → 3:4 and 16:9 covers + post texts (I approve) → full lesson, then the 9:16 short → /xhs-post, /youtube-post

/news-brief <news link or topic>
  primary source + facts → headline and script, one sentence per shot (I approve) → real screenshots
  with the key sentence in yellow marker (shoot.mjs) → fixed news frame, evidence window, quote subtitles
  → placeholder preview (I approve) → my voice in one take → render → /xhs-post

/place-map <city or country> [theme]   (e.g. 新加坡 本地品牌)
  8-14 companies, products or landmarks, each checked in a source → list and script (I approve)
  → satellite map from place.json, silent (I approve) → my voice in one take, map retimed to it (I approve)
  → covers → /xhs-post, /youtube-post
```

| Path | What it is |
|---|---|
| `plugins/avatar-video/skills/avatar-video/` | The full flow, with approval gates before every paid step |
| `plugins/avatar-video/agents/video-scripter.md`, `video-reviewer.md` | Script writer and independent script check |
| `plugins/avatar-video/skills/article-explainer/` | 4–8 min 16:9 deep-dive of one article or paper (style preset H), plus `scripts/takes.py` for one take per chapter |
| `avatar-video/template-explainer/` | The 16:9 starter project for article-explainer |
| `plugins/avatar-video/skills/voice-video/` | Cloned-voice videos over graphics; `scripts/whiteboard.py` builds the whiteboard hand-drawing style (preset I) from a `boards.json`, how-to in `references/whiteboard.md`; `scripts/product_intro.py` builds the product-intro style (preset J, after 小西设计所) from `intro.json` + `scenes.html` + `beats.js`, `scripts/product_intro_mix.py` mixes its music and sound effects, `scripts/record_page.mjs` records a real product page full screen for a scene's `"clip"`; how-to in `references/product-intro.md` |
| `plugins/avatar-video/skills/science-explainer/` | 16:9 animated science explainers (style preset K, after 许先森Ai's "Vibe知识大赏"): `scripts/science_anim.py` builds the video from `anim.json` + `scenes.html` + `beats.js` (fly-through camera, beat snapping, pauses after scenes), `scripts/new_video.py` starts a folder; uses voice-video's take, sync, mix and QA scripts |
| `avatar-video/template-science/` | The starter project for science-explainer |
| `plugins/avatar-video/skills/tutorial/` | Beginner tutorials (style presets M cream cards and N bun style): full lesson 16:9 + short 9:16, with a table of the rules still being tested; uses voice-video's and article-explainer's voice scripts |
| `avatar-video/template-tutorial/` | The starter project for tutorial: `content.py` (words and pictures) → `build.py` → `shots.sh`, `render.sh`, `covers.sh` |
| `avatar-video/template-bun/` | The starter project for tutorial's bun style (preset N): `content.py` (words + scenes) → `build.py`, timed from the voice, with the scene menu in `scenes.py` and the characters in `draw.py`; how-to in the skill's `references/bun-style.md` |
| `avatar-video/music-library/` | Background tunes for the bun style: eight MP3s that anyone may use and share, no HeyGen account needed; `tunes.json` says the mood, use, level and source of each |
| `plugins/avatar-video/skills/news-brief/` | 9:16 tech news videos (style preset L, after 拜托了谭同学): `scripts/shoot.mjs` screenshots public source pages with the key sentence in yellow marker (`shots.json`), `scripts/news_brief.py` builds the fixed news frame from `brief.json`; uses voice-video's take, sync, mix and QA scripts |
| `plugins/avatar-video/skills/place-map/` | 9:16 map introductions of a city or country (style preset O, after 万物图谱): `scripts/fetch_map.mjs` gets the border, coastline and satellite picture for any place, `scripts/build.py` builds the video from `place.json` (silent or timed to the voice), `mix.py` and `cover.py` make the sound and covers; borders, licences and logo rules in `references/sources.md` |
| `avatar-video/brand/place-map/example/` | place-map's worked example: Singapore episode 1's `place.json` |
| `avatar-video/brand/TECH-NEWS-PLAYBOOK.md`, `brand/news-brief/example/` | What the tech-news format is and why it works; a worked `brief.json` + `shots.json` |
| `avatar-video/brand/SCIENCE-ANIMATION-PLAYBOOK.md` | What makes these videos work, measured against our first try (music tempo and shape, beats, storytelling) |
| `avatar-video/brand/whiteboard/` | Preset I's AI-generated marker hand and an example `boards.json` |
| `avatar-video/brand/product-intro/muse/` | Preset J's worked example: the Meta Muse intro video's `intro.json`, `scenes.html` and `beats.js` |
| `avatar-video/brand/product-intro/personal-site/` | Preset J with the real product full screen: the personal-site tutorial's `intro.json` (with `"clip"`), `scenes.html`, `beats.js` and `record.json` |
| `avatar-video/brand/DESIGN.md` | Video look: colors, safe zones, captions, the 3 effects, style presets A–O |
| `avatar-video/brand/AI-WIKI.md` | How the video skills use Michael's private AI wiki: background before research, never the proof; skipped when the wiki isn't there |
| `avatar-video/brand/VIBE-MOTION-PLAYBOOK.md` | How 光郡 edits and teaches with AI, compared with our tutorial workflow (2026-12-27) |
| `avatar-video/brand/EXPLAINER-PLAYBOOK.md` | How the deep-dive format works (learned from a Xiaohongshu AI creator, 2026-11-15) |
| `avatar-video/videos.md` | Every video made (avoids repeats, notes what to improve) |
| `.claude/skills/hyperframes*`, `media-use`, `heygen-*` | Third-party skills from HeyGen, pinned in `skills-lock.json` |

Setup: Node.js 22+ (`npm install` in `avatar-video/` adds FFmpeg), a HeyGen plan, `npx hyperframes auth login`, and `/mcp` → heygen. Your `AVATAR-*.md`, recordings and renders are git-ignored.

## Diagrams (plugin `diagrams`)

`/chart-draw` draws architecture, workflow and timeline diagrams as hand-written SVG, in the style of the figures in Anthropic's [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents): beige panels, white boxes, one orange path with numbered steps, and real example rows. Light mode is the default, and each diagram also gets a dark twin that GitHub shows to dark-mode readers. A checker renders each SVG with headless Chrome. It flags overlapping labels, lines crossing text and anything outside the frame, and it saves a preview at GitHub's README width with Arial.

| Path | What it is |
|---|---|
| `plugins/diagrams/skills/chart-draw/SKILL.md` | The flow: facts → pick a template → draw → check → embed |
| `plugins/diagrams/skills/chart-draw/assets/` | 10 worked examples: overview, steps + table, timeline, sequence, state machine, decision tree, swimlane, folder tree, compare, layers |
| `plugins/diagrams/skills/chart-draw/references/catalog.md` | Which type answers which question, with a recipe for each |
| `plugins/diagrams/skills/chart-draw/scripts/svgkit.py` + `examples/` | A small Python kit that draws boxes, arrows, pills and tables in the house style; 7 of the examples are built with it |
| `plugins/diagrams/skills/chart-draw/references/style.md` | Colours, type sizes, arrow and label rules |
| `plugins/diagrams/skills/chart-draw/scripts/theme.py` | Makes the dark-mode twin (`<name>-dark.svg`) of a light diagram; embed both with `<picture>`, with light as the default |
| `plugins/diagrams/skills/chart-draw/scripts/check.py` | `python3 -I check.py *.svg --github`: PNG previews + layout check: overlaps, labels on lines, text or boxes spilling over edges (exit 1 on a problem) |

Worked example: the diagrams in [agents/stats-agent/PLAN.md](agents/stats-agent/PLAN.md).

## Short drama (plugin `playlet`)

`short-drama` makes AI vertical short dramas (短剧 / playlets), from a new series plan to posted episodes. It combines what worked in making 《凌晨三点的K线》 with methods from other short-drama skills and guides: OnlyShot's script → storyboard → frames → video → edit pipeline and failure list, storyboard-first and character-sheet approaches from drama-director-skill and ai-film-skills, and Chinese 黄金三秒 / hook writing. Images and clips come through the Buzzy MCP (gpt-image-2 and Seedance 2.0 by default); ffmpeg and faster-whisper run in Buzzy's sandbox.

```
new series   premise → characters → episode arcs (hook + cliffhanger each) → story bible → user approves
each episode storyboard (3 s cold open, a turn every 20–30 s, cliffhanger; one speaker per clip)
             → character sheets + location plates → one keyframe per set-up
             → clips (fast model; best model for hook and cliffhanger) + score
             → review every clip (contact sheet, whisper word timestamps) → fix only the bad seconds
             → edit in 2–5 s cuts with J-cuts → mix (−15 LUFS) → final check
"发到 TikTok" → copy under 10 MB → TikTok Studio in Chrome: caption, AI-generated label, post
```

| Path | What it is |
|---|---|
| `plugins/playlet/skills/short-drama/SKILL.md` | The whole method, series plan to posting |
| `plugins/playlet/skills/short-drama/references/story-bible-template.md` | Series plan: one line, characters, arc, episodes, plants and payoffs, voices, style |
| `plugins/playlet/skills/short-drama/references/storyboard-template.md` | Episode storyboard: clips to generate + edit order |
| `plugins/playlet/skills/short-drama/references/hooks-and-pacing.md` | First 3 seconds, turns, cliffhangers, length |
| `plugins/playlet/skills/short-drama/references/prompts.md` | Prompt shapes for sheets, locations, keyframes, dialogue, multi-shot and pickup clips, and the score |
| `plugins/playlet/skills/short-drama/references/failure-modes.md` | 20 known failures of AI video for drama, with prevention and fixes |
| `plugins/playlet/skills/short-drama/references/edit-template.sh` | Edit list template (cold open, title, labels, message bubble, shot/reverse-shot, J-cuts, end card) |
| `plugins/playlet/skills/short-drama/scripts/` | `review.sh` (contact sheet + transcript), `build-lib.sh` (seg/jseg/wseg/black, labels, cards, bubble), `mix.sh`, `tiktok-copy.sh` |
| `playlet/<series>/` | Data: story bible, storyboards, assets and cuts per episode (media is git-ignored) |

Setup: the Buzzy MCP (`/mcp`), and Claude in Chrome signed in to TikTok for posting.

## App builder (plugin `app-builder`)

`/mobile-app <idea>` turns one requirement into a real iOS + Android app, the way [狮熊账本 · Lion & Panda](https://github.com/HAIYANG8625Coder/lion-panda) was made. The key step is a review gate: the user clicks through an H5 (HTML) prototype and asks for changes until they approve it, and only then is the native app built, from the approved features only.

```
idea → plan (F1…Fn) → H5 prototype ⇄ user review → approved → Expo app → icon
     → test on iPhone simulator → test on Android emulator → own repo → App Store + Google Play prep → publish (user's accounts)
```

| Path | What it is |
|---|---|
| `plugins/app-builder/skills/mobile-app/SKILL.md` | The 9 stages and the gates that need the user (approval, licences, accounts, keys, submitting) |
| `…/references/prototype.md` | How to build the H5 prototype as an Artifact, check it, and run the review loop |
| `…/references/build.md` | Expo + TypeScript layout, offline SQLite, no mock data, React Compiler lint traps, icon generator |
| `…/references/test-ios.md`, `test-android.md` | Simulator and emulator setup, checklists, and the platform-only bugs seen so far |
| `…/references/release.md` | App Store and Google Play: listings, screenshots, signing, Data safety, enrolment problems, the 12-tester closed test |
| `…/assets/with-release-signing.js` | Expo config plugin: Android release builds signed with the user's own upload key from `~/.gradle/gradle.properties` |
| `…/scripts/compose-play.js` | Frames phone screenshots as 1080×1920 Google Play images with captions, and draws the feature graphic |

Needs Node, Xcode (iOS) and JDK 17 + the Android SDK (Android); the skill walks through installing them. Each app lives in its own repo, not in this one.

### Personal site

`/personal-site` builds a self-introduction website from someone's real public profiles, the way [haiyang8625coder.github.io](https://haiyang8625coder.github.io/) was made: facts from GitHub, X, YouTube and Xiaohongshu, a look taken from their own profile picture, real screenshots and real numbers, a private Artifact preview to review, then GitHub Pages at `<username>.github.io` and a link from their GitHub profile (both only after a yes).

```
collect facts → pick the look (from the avatar) → build → check (phone, dark, both languages)
             → Artifact preview ⇄ review → GitHub Pages → link profiles → memory
```

| Path | What it is |
|---|---|
| `plugins/app-builder/skills/personal-site/SKILL.md` | The 8 steps, where each fact comes from, and the gates (public repo, profile changes, no guessed facts) |
| `…/references/design.md` | The hero and section recipes that made the page feel alive, and the rules that keep it clean |
| `…/scripts/build.py` | One source page → an Artifact file with inlined images, or a GitHub Pages folder with `img/` and meta tags |
| `…/scripts/shoot.sh` | Screenshot a live site with headless Chrome as a small JPEG |
| `…/assets/example-src.html`, `example-site.json` | Michael's real page as the worked example |

### Christmas tree

`/christmas-tree` builds a Christmas tree whose branches are the page's own source code, like [this one](https://haiyang8625coder.github.io/christmas-tree/), and publishes it at a link friends can open. Friends `git commit -m` a wish, it hangs on the tree, and it travels inside the link they share next. They can also save it as a 3:4 picture or a 10-second 9:16 video with music. One HTML file, no server.

```
settings.json → build.py → check (phone, both languages, wishes) → GitHub Pages → share the link
```

| Path | What it is |
|---|---|
| `plugins/app-builder/skills/christmas-tree/SKILL.md` | The 5 steps, every setting, how to explain the wishes, and the traps already fixed |
| `…/assets/template.html` | The page: canvas tree, wishes, picture and video export, music box, language switch |
| `…/assets/defaults.json`, `example.json` | All words (English and 中文), 3 colour themes and labels; and a short example that changes a few |
| `…/scripts/build.py` | Settings + template → `index.html`, with checks (Python standard library only) |
| `…/scripts/shoot.sh` | The link-preview picture, with headless Chrome |

## Outlook email (plugin `outlook-email`)

Reads, searches and summarizes Outlook email through Claude in Chrome. Read-only unless I say otherwise.

## Kana Start (own repo)

A Japanese learning website for complete beginners that works on desktop and phones (H5): a guide to how Japanese works, hiragana and katakana with audio and memory hints, quizzes, words and survival phrases. It lives in its own repo, [HAIYANG8625Coder/kana-start](https://github.com/HAIYANG8625Coder/kana-start), and is live at https://haiyang8625coder.github.io/kana-start/.

## Design principles

- One agent per job; a second agent only where it adds a fresh perspective (review).
- Rules live in files, not in chat — improve the files when output is wrong.
- Nothing public happens without explicit human approval.
