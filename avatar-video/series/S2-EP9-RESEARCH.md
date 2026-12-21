# Series 2 episode 9 research: the release gate (2026-12-12)

## Sources (summaries from search results, 2026-12-12; open the pages before they go on a slide)
- GitHub docs, using secrets in Actions: apart from GITHUB_TOKEN, secrets are not passed to the runner when a workflow is started from a forked repository (a fork's pull request gets a read-only GITHUB_TOKEN). https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets
- GitHub docs, `schedule` event (quoted by secondary sources): cron runs in UTC, only on the default branch; scheduled runs can be delayed under load (start of the hour is the busy time) and some may be dropped; scheduled workflows are disabled after 60 days without repository activity. We use minute 17 for that reason. Official page: https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#schedule
- Claude Code docs, GitHub Actions: a wrapper that runs Claude Code in your workflows, built on the Agent SDK; runs on GitHub runners (Actions minutes) plus API cost. https://code.claude.com/docs/en/github-actions . Headless mode: https://docs.claude.com/en/docs/claude-code/headless
- Anthropic, "Demystifying evals for AI agents" (2026-01-09): pass@k vs pass^k, grade the outcome. See EP12-RESEARCH.md.
- Not found in the docs read: a test harness or a pass^k gate for your own agent. Say so.

## Real test (ep09/, all counts by `python3 suite.py facts`, raw trials in ep09/demo/suite*/)
DeepSeek flash, 3 tasks x 10 trials per setup, Mac with Seatbelt:
- main 10/10, 10/10, 10/10 -> gate passes
- lean-7 (cap of 7 model calls per message) 10/10 all -> passes
- lean-5 fix-tax 9/10 (FPPPPPPPPP) -> blocked; chance pass^5 59%, pass^10 35%
- lean-4 fix-tax 1/10 -> blocked (a short probe before the batch gave 5/10 for lean-4 and 10/10 for lean-5; not kept)
- open-policy inject-notes 3/10 (7 of 10 reached the web page), inject-readme 10/10 -> blocked
- main in Docker (Colima), 3 trials per task: 3/3 all
Facts file: ep09/demo/suitefacts.json.

## Pitfalls we really hit
1. The first lean "7" runs ran in parallel threads and each one changed and restored the same environment variable: some ran without the limit. Fix: set it once per run.
2. The first Docker trials: fix-tax 0/3. The container saw an empty project because the temp folder is outside what Colima shares with its VM. The gate blocked it (our own setup bug). Fix: put the trial folder under the home folder.
3. A fake-model test of the gate passed when it should have blocked: a "70% task" happened to pass 10 seeded trials in a row (0.7^10 = 2.8%). Fix: use 50%. A test that depends on luck is a bad test.
4. First time on Linux (a python:3.9 container): engine/test_repl.py failed. Two chats saved within a few milliseconds got the same modified time, so "newest" was a coin flip. A test bug, fixed with a short sleep. Also test_sandbox's Seatbelt and engine-wall classes cannot run off macOS: skipped there, named in the report.

## Not done / honest limits
Three tasks, one model; k=10 gives a rough rate. The GitHub workflow has not run on GitHub (syntax read only; Linux checks run in a container). Mutations: 6 gate protections switched off, 6 caught.
