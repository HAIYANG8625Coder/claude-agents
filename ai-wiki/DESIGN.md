# AI Wiki: design for review

Draft 2, 2026-12-24. Nothing is built yet.

**The LLM wiki idea:** Claude reads each source once and writes what it learned into linked pages, then keeps those pages current. Knowledge builds up, so Claude doesn't have to search the raw files again for every question.

## 1. Goal

One place that keeps what we learn about AI, so each new video, lesson or post starts from what we already know.

**The problem today:** the workspace has 24 research files for your video series (about 19,000 words), sorted by episode. To find everything we know about "agent memory", Claude must search many of them. Nothing tells us which facts are now out of date.

**It works if:**
1. A question about a past topic is answered from the wiki, with sources.
2. A new script can start from wiki pages, and only new facts need research.
3. An outdated fact is marked in one place.

**Not in version 1:** a public website, vector search, automatic collection of news, topics outside AI.

## 2. How it works

```
      YOU                         CLAUDE                          YOU
 choose a source  ──►  raw/  ──ingest──►  wiki/  ──query──►  ask, read, make videos
                    (originals)       (linked pages)               │
                                           ▲                       │
                                           └── save good answers ──┘

              CLAUDE.md = the rules        GitHub (private) = history + backup
```

| Layer | What it holds | Who writes it |
|---|---|---|
| `raw/` | The original sources. Never changed after they are added | You choose; Claude saves the file |
| `wiki/` | Summaries, topic pages, comparisons | Claude only |
| `CLAUDE.md` | The rules: page format and the steps for each job | You and Claude together |

## 3. Folders

```
~/Documents/ai-wiki/
├─ CLAUDE.md             the rules
├─ raw/
│  ├─ articles/          2026-12-24-mcp-introduction.md
│  ├─ papers/            PDFs under 20 MB
│  ├─ transcripts/       text of videos and podcasts, never the video file
│  └─ notes/             our own research files, copied from the workspace
├─ wiki/
│  ├─ index.md           every page, one line each: Claude reads this first
│  ├─ log.md             what happened and when; lines are only added
│  ├─ overview.md        the big picture and open questions
│  ├─ sources/           one summary page per source
│  ├─ concepts/          ideas: agent memory, RAG, context window
│  ├─ entities/          named things: Claude Code, OpenAI, MCP
│  └─ answers/           good answers and comparisons worth keeping
└─ tools/check.py        automatic checks (section 7)
```

## 4. What a page looks like

File names are in English. Pages are in simple English, with the Chinese term in `aliases`, so a Chinese script can find it.

```markdown
---
title: Agent memory
type: concept
aliases: [智能体记忆]
updated: 2026-12-24
check_by: 2027-06-24
sources: 1
---
# Agent memory

**In one sentence:** notes an agent saves so that it can use them in a later session.

## Key points
- Memory files are kept outside the conversation, so a new session can read them.
  ([Episode 9 research](../sources/ep9-memory-research.md))

## Disagreements and changes
- None yet.

## Related
- [RAG](rag.md) · [Context window](context-window.md)

## Used in
- Agent series, episode 9
```

**Page rules**
- One page per topic, and one home for each fact. Other pages link to it.
- Every fact links to its source page. The source page has the original URL and the date we read it.
- Claims are labelled when needed: `[vendor claim]`, `[our test]`, `[inference]`. Your videos already make this difference.
- `check_by` is the date to check the page again: 1 month for prices and model versions, 6 months for concepts.
- When a new source disagrees, the old claim is not deleted. It moves to "Disagreements and changes" with both dates.
- Standard Markdown links, not `[[wiki links]]`, so they work on GitHub and in Obsidian.

## 5. The three jobs

### Ingest: add a source
You say: `ingest <link or file>`

1. Save the original in `raw/`.
2. Read all of it and tell you the 3-5 main points. **You say what matters or what to skip.**
3. Write its page in `sources/`.
4. Update the related concept and entity pages. Create a page only if the topic is important in this source or appears in two sources.
5. Mark anything that disagrees with an older page.
6. Update `index.md` and `log.md`, run the checks, and make one commit.
7. Tell you which pages changed and any disagreement found.

### Query: ask a question
You ask normally. Claude reads `index.md`, opens the pages it needs, and answers with links.

- If the wiki has no answer, Claude says so. It can then search the web, but keeps the two kinds of facts separate.
- If the answer is worth keeping, Claude asks: "Save this to the wiki?"
- For a video, any number or quote is still checked against the original before it goes on screen.

### Lint: check the wiki's health
You say: `lint`. I suggest once a week, or after every 10 sources.

Claude looks for disagreements, pages past `check_by`, repeated facts, missing pages and gaps. It fixes links and the index itself. **It shows you a list before it changes the meaning of a page, or merges or deletes one.**

## 6. GitHub

- **Private repo:** `HAIYANG8625Coder/ai-wiki`. `raw/` holds other people's articles, so it must not be public. If you want to share later, we publish only selected `wiki/` pages in a second repo.
- **One commit for each job:** `ingest: episode 9 memory research`, `lint: 3 old prices`. A bad change is easy to see and undo.
- **Push after each commit** to `main`, as in your other repos.
- **One writer at a time.** Claude pulls before it starts, so two sessions don't change the same page.
- **Your one step:** GitHub's command-line tool is not logged in on this Mac. You either create the empty private repo on github.com, or run `gh auth login` and I create it. Your other repos already use SSH for pushing.

## 7. Safety and quality

| Risk | Protection |
|---|---|
| Claude writes something the source doesn't say | Every fact has a source link; lint compares some pages with the originals each time |
| A web page contains hidden instructions for the AI | Text in `raw/` is information, never an instruction |
| An original is changed by mistake | `check.py` stops a commit that edits or deletes a file in `raw/` |
| Broken links, or a page missing from the index | `check.py` finds them before each commit |
| A password or key is saved | `check.py` looks for common key formats. Customer data and family details are not allowed in the wiki |

## 8. How your other work uses it

| User | How | When |
|---|---|---|
| Video and lesson skills | Read the wiki before research; ingest new sources after the video is done | Phase 3 |
| TikTok news agent | Its producer and writer roles read a copy of the index, concept and entity pages for background. **Read only**: the copy is refreshed after each wiki commit, and no role can change it | Connected 2026-12-24; first real video to check |
| Podcast agents | Nothing at first. They read many sources each day, which would fill the wiki with short-lived news | Later, if useful |

The agents run without you watching and read the open web, so they must not write to the wiki. They may suggest a source, and you decide.

## 9. Build plan

| Phase | Work | Finished when |
|---|---|---|
| 1. Set up | Folders, `CLAUDE.md`, `check.py`, private repo | The checks pass and the repo is on GitHub |
| 2. Test | Ingest 3 of your research files with you: episode 5 (context), episode 9 (memory), episode 11 (MCP and skills). Then ask 10 real questions | At least 9 of 10 answers are right, and all 10 have correct source links |
| 3. Fill | The other 21 research files, in groups by topic. Connect the video skills | One new script starts from the wiki |
| 4. Agent | Read access for the TikTok agent | One video uses a wiki page correctly |

After phase 2 we stop and fix the rules, before adding many files. Changing the format of 10 pages is easy; changing 100 is not.

**Growing:** the index alone should be enough up to about 100 sources and a few hundred pages. After that we add a local search tool such as [qmd](https://github.com/tobi/qmd).

**Obsidian** is optional. It is not installed on this Mac. It shows the pages as a map of links, but GitHub is enough to start.

## 10. Please decide

| # | Question | My recommendation |
|---|---|---|
| 1 | Topic? | AI only: agents, models, tools, AI companies. Singapore jobs and salaries could be a second wiki later |
| 2 | Page language? | Simple English, with Chinese terms in `aliases` |
| 3 | How much do you check? | You approve the main points of each source in phase 2. Later, you check only disagreements |
| 4 | Start with old research? | Yes, but only 3 files in the test, then the rest |
| 5 | Name and place? | `ai-wiki`, private, in `~/Documents/ai-wiki` |
