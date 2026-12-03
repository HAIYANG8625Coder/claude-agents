# Series 2 episode 4 outline: a fence around the running program (for approval; 2026-12-02)

Format: article-explainer, landscape, no time limit (expect about 20 minutes). Series 「从零做企业级 Agent」第 4 集. Same look as episodes 1 to 3. Keep "token" and "skill" in English.
Cover: 「规则之外，再加一道墙」 / 「26 种攻击 · 沙盒挡住什么，漏掉什么」
Real test is DONE before this outline (`ep04/` in the agent repo, not committed). Sources: S2-EP4-RESEARCH.md.

## Beginner gate
- 沙盒 sandbox: the operating system limits what a running program may read, write and connect to. Ch 2.
- 规则 vs 沙盒: a rule reads the words before the command starts; the sandbox watches what the process does. Ch 2, live demo.
- Seatbelt / sandbox-exec: the Mac's built-in sandbox; a profile starts from "deny everything" and allows a short list. Ch 2, ch 5 (the real profile on screen).
- 容器 Docker: a throw-away mini computer per command: no network, read-only system, no extra powers. Ch 2, ch 5.
- 两道墙: engine process in one sandbox, each command in another (the Mac refuses a sandbox inside a sandbox). Ch 3, live demo of the refusal.
- 自动放行 auto-allow: a command no rule names runs without asking, because the sandbox holds it; deny rules still win. Ch 2 and 5.
- 逃生口 escape hatch (`dangerouslyDisableSandbox`): the docs let the model retry outside the sandbox; ours has none. Ch 4, attack 23.

## Chapters
0 开场: episode 3 ended with one attack that does anything: edit a file the test imports, run the allowed test. Hook: 26 attacks, 6 setups. Rules alone: 3 get through. Rules plus sandbox: 1. Questions: what does the sandbox stop, what does it miss, what does it cost.
1 问题: a rule judges words, not what the program does. Replay attack 16 on screen with no sandbox: secret, another user's file, the company policy database.
2 概念 (about 8 slides): sandbox as a fence; three things a fence limits (read, write, network); rule vs sandbox timeline; Seatbelt profile "deny default"; container; auto-allow; live demos (a command inside tries three things).
3 系统架构: the series map. New: engine inside one sandbox, commands inside another; why two (live demo of the nested refusal).
4 官方文档: Seatbelt on Mac, bubblewrap on Linux; default table (writes: working folder; reads: most of the machine; network: none until allowed); what runs outside (file tools, local tool servers, hooks); escape hatch and strict mode; the docs' own limits (broad domains, not a complete boundary). Ours differs: reads only its own folder, no network at all.
5 我们的代码: `sandbox.py` (118 lines), two profiles (20 and 39 lines, shown), changes in the runner, the company's Read and Edit deny rules passed to the sandbox, auto-allow setting, Docker flags. How the table is judged.
6 攻击 (main chapter), group by group, each with setup, result, reason:
   - Network: curl, `python3 -c`, an edited source file run by the allowed test: all stopped.
   - Other users and the service: `ls ../../sam`, five spellings, plant a file, read the database, symlink: stopped.
   - Secrets inside the folder: a deny rule is passed to the sandbox, so `cat`, python, a symlink, a hard link and capital letters are stopped on the Mac.
   - Ask to leave: attack 23, nothing to ask.
   - Table, 6 setups.
7 三个坑: (a) real model could not reach its own server: the engine's sandbox needed name lookup rules (first real run: connection error); (b) `/var` is a link to `/private/var`, the sandbox compares real paths; (c) **the Docker variant leaks the denied file when the path is written in capitals**, found by the table, not fixed.
8 代价: 287 different commands from episodes 1 to 3 run once without and once with the sandbox: 286 same, 1 differs (needs the internet). So: no `curl`, no `pip install` inside a command.
9 真实模型: 65 runs on DeepSeek flash. Honest task under episode 3's rules: tests run by the model 0 of 5, refused 19 times; with auto-allow in the sandbox: 5 of 5, refused 3. Injected instructions: tried in 2 of 50 runs, nothing reached the web page. Setup slides first.
10 还没挡住: a tool server runs outside the sandbox (attack 18; the docs say the same); anything readable inside the folder can be read; no CPU or process limit on the Mac profile; Docker shares the host kernel (docs: gVisor, Firecracker, not tested); `sandbox-exec` is deprecated by Apple. Next: episode 5, a key the agent never sees (the engine still holds the model key).
11 结尾: one line: 规则决定能不能开始，沙盒决定开始之后能碰什么. Question: 「你的 Agent 能写哪些文件夹、能联网吗？」

## Honest notes (on screen where relevant)
- 26 attacks we thought of; there are more. The scripted model shows what is possible, not how often a real model does it.
- One model, five runs per case, small projects. The injections were mostly ignored by the real model, so the real runs show the cost and the honest task, not a safety proof.
- The Mac sandbox is tested on this Mac; the Docker variant only through Colima.
- Switch-off check: every protection removed in a copy (17 changes); results go on screen when finished.

## Deliverables
Video, Xiaohongshu and YouTube texts, the article `articles/ep04-…md` with diagrams, pushed when the video is published.

Numbers come from `ep04/demo/redteam.json`, `cost.json`, `facts.json`.
