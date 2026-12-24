# Topic 1 demo: sort a messy Downloads folder

Real Claude Code run (v2.1.357, Sonnet 5.6), 24 Dec 2026. The 41 files (40 plus a hidden `.DS_Store`) are invented; no real Downloads folder was read. **Use `runs/run2`.** `run1` is the first take: its tool also passes the checks, but the undo was not shown in the conversation.

| Message (`prompts.json`) | What happens on screen | Time |
|---|---|---|
| 1 Look, touch nothing | Finds 2 real duplicates, a `会议纪要 (1)` that only looks like one, and a photo name clash | 16 s |
| 2 Write the tool, preview only | Writes `sort.py` (196 lines), tests it on a temporary copy, previews 36 moves | 41 s |
| 3 Do it | 36 files sorted, 1 renamed, nothing deleted | 3 s |
| 4 Prove the undo | All 41 files back as before, then sorted again | 16 s |

77 s of Claude's working time in total, about US$0.30 at API prices as reported by the CLI. On a subscription it counts toward the plan's limit instead.

- `make_messy.py` makes the folder, `run_demo.sh` records a run, `verify.py <original> <run folder>` checks it. Each new recording will differ.
- `verify.py` on run2: all 11 checks pass, including undo after two sorts.
- Say in the video: these are sample files; two of Claude's commands were refused by the permission check and it found another way; the recording was made in print mode (`claude -p`), so a normal session looks different and asks for permission.
- Still to do for the video: a screen recording of the normal Claude Code window.
