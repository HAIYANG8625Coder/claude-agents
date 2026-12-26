# Topic 2 demo: five messy sales tables become one report page

Real Claude Code runs (Sonnet, print mode, sandboxed), 24 Dec 2026. The coffee chain and every order are invented. **Use `runs/run2`** (five messages). `run1` stopped after four and is kept to show how two runs differ.

| Message (`prompts.json`) | What happens on screen | Time |
|---|---|---|
| 1 Look, touch nothing | Finds all the traps below and asks about the 500-cup order | 42 s |
| 2 Make the report, with rules | `report.py`, `汇总.csv`, `报告.html`; total 10,507 with the 500-cup order left out | 78 s |
| 3 Check it another way | A second calculation from the original tables matches | 9 s |
| 4 The 500 cups were 5 | Total 10,617; the correction is written on the page | 14 s |
| 5 Make it look good | Warm coffee design, same numbers | 41 s |

About 3 minutes of Claude's working time, US$0.84 at API prices as reported by the CLI. On a subscription it counts toward the plan's limit.

**Traps, with known answers (`truth.json`):** a total row at the bottom; 6 orders exported twice, with amounts stored as text; 2 refunds in a CSV with English column names; 3 empty amounts and one 500 that should be 5; product names spelled in different ways.

**Adding up every amount as it stands gives 23,966. The right total is 10,617.** (Total row counted, duplicates counted, 500 cups counted, empty amounts missed.)

**The video uses 21,325**, the sum Excel's own SUM gives for the five amount columns, because viewers can repeat it: Excel skips 大学城店's text amounts (2,641). The two errors partly cancel out, and the result is still about double the right total.

**The two runs differ by 102 yuan.** Run 1 left the 3 empty amounts out until someone confirms (10,515); run 2 filled in quantity x price and said so (10,617). Both list them. Say this in the lesson: the rule you give decides the number.

- `make_tables.py` makes the tables, `run_demo.sh` records a run, `verify.py runs/<name>` checks it. Both runs pass.
- Message 5 was added to run 2 after the first four, in the same session. `run_demo.sh` now sends all five.
- Say in the video: invented data; a normal session looks different and asks for permission; check your company's rules before using real files.
- The final page prints on one sheet (checked with Chrome). For pictures of it, use a 780x964 window so there is no empty space below.
- Not done yet: a recording of the normal Claude Code window.
