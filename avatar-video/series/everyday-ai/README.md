# AI 帮你解决一件事: demos

Real runs on 26 Dec 2026, Claude Sonnet, with the documents attached to message 1 like a chat upload, no tools. All people, companies, contracts and bills are invented. Not run yet in the Claude app on a free account.

| Topic | Use | What happened | Show this mistake |
|---|---|---|---|
| 1 Lease | `runs/run1` | Found all five planted clauses in both runs; every quoted contract line is in the contract (checked in code) | The two runs chose different top threes. `run2` ranked the deposit fourth, so its message did not ask to change the deduction clause |
| 2 CV | `runs/run1`, `runs/run2` | Asked five questions, then used only the answers. No added numbers, no upgraded roles | A plain "improve my CV" (`naive`, `pushyrun1`, `pushyrun2`) invented nothing, but the lines stayed vague. In `run2` the check caught one word (采购) the person never said |
| 3 Charges | `runs/run1` | Five monthly charges, S$1,678.08 a year; cancelling two saves S$1,187.76. Matches `docs/truth.json` | The S$128 plan charged once cannot be priced per year from three months. In `first-try` the cancel list stayed empty until the person said what they use |

- Kept for the Claude Code series (`bash video/setup.sh 1-claude-code`), not used in lesson 1: `topic1-lease/runs/claude-code-1`: a real interactive Claude Code session (2.1.358, Sonnet) in a folder with only `lease.pdf`, given with `@lease.pdf`. All 14 contract lines quoted in the first answer are in the contract (checked in code). It ranked the deposit fourth, so the message to the landlord left the deduction clause out, but a note under it said so.
- `topic1-lease/recording/`: every screen of that session (`rec.py` reads tmux). `python3 video/termclip.py topic1-lease/recording video/clips1-claude-code.json video/clips1-claude-code` draws the clips again. Checked: no name, email or session link in them.
- `run_demo.py <topic> <run>` repeats a run; `to_pdf.mjs` makes the PDFs; `make_statements.py` makes the statements.
- Topic 2, message 3 is the person's own answers (`answers.md`).
- Session ids stay local (`*.jsonl` is ignored by git).

## Cards for the videos

`video/` holds the cards of the three full lessons (16:9). `content1.py` to `content3.py` have the approved script, split into clauses, and one card per beat. `content<n>-short.py` and `short.css` are the 9:16 shorts. `pics.py` and `extra.css` add the card types this series needs to `avatar-video/template-tutorial`. `bash video/setup.sh <1|2|3> [short]` makes the working folder in `avatar-video/videos/` (not in git). Then build, check and take card pictures there, as the tutorial skill describes. The cards and scripts are approved (2026-12-26), except the full lesson 1: `content1.py` is a draft for the normal chat app, with five places kept for a recording Michael makes (`topic1-lease/RECORDING.md`). The voice needs HeyGen signed in and the voice id from the git-ignored `AVATAR-*.md`, so make it on the Mac, or in the cloud after connecting HeyGen.

## Covers and post texts

`node covers/make.mjs` draws the covers; `python3 texts.py` writes `x-assistant/{xhs,yt}-everyday<n>[-short]-post.md`, with the prompts taken from `prompts.json`. Still to fill in: YouTube chapter times (from the real voice) and the lesson links. Approved 2026-12-26, not posted.

## Next steps (from 2026-12-26)

1. Voice, on the Mac or wherever HeyGen is signed in and `AVATAR-*.md` exists. Make the six folders with `video/setup.sh`, then follow steps 5 and 7 of the `tutorial` skill. Full lessons first. Say before the takes that they may use HeyGen credits.
2. Render, listen, and get the exact videos approved.
3. Run the three messages of each lesson once in the Claude app on a free account.
4. Fill in the chapter times and links, run `humanizer` over the texts, and show any changed wording again.
5. Agree on platforms and times, then schedule: the full lesson first, its short about an hour later.
