# AI 帮你解决一件事: demos

Real runs on 26 Dec 2026, Claude Sonnet, with the documents attached to message 1 like a chat upload, no tools. All people, companies, contracts and bills are invented. Not run yet in the Claude app on a free account.

| Topic | Use | What happened | Show this mistake |
|---|---|---|---|
| 1 Lease | `runs/run1` | Found all five planted clauses in both runs; every quoted contract line is in the contract (checked in code) | The two runs chose different top threes. `run2` ranked the deposit fourth, so its message did not ask to change the deduction clause |
| 2 CV | `runs/run1`, `runs/run2` | Asked five questions, then used only the answers. No added numbers, no upgraded roles | A plain "improve my CV" (`naive`, `pushyrun1`, `pushyrun2`) invented nothing, but the lines stayed vague. In `run2` the check caught one word (采购) the person never said |
| 3 Charges | `runs/run1` | Five monthly charges, S$1,678.08 a year; cancelling two saves S$1,187.76. Matches `docs/truth.json` | The S$128 plan charged once cannot be priced per year from three months. In `first-try` the cancel list stayed empty until the person said what they use |

- `run_demo.py <topic> <run>` repeats a run; `to_pdf.mjs` makes the PDFs; `make_statements.py` makes the statements.
- Topic 2, message 3 is the person's own answers (`answers.md`).
- Session ids stay local (`*.jsonl` is ignored by git).
