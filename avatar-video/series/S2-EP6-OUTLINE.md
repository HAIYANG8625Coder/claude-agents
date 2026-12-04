# Series 2 episode 6 outline: many tenants, one process (DRAFT for approval; 2026-12-04)

Format: article-explainer, landscape, no time limit (about 20 minutes). Series 「从零做企业级 Agent」第 6 集. Same look as episodes 1 to 5. Keep "token" and "skill" in English.
Cover idea: 「两家公司，一个进程」 / 「A 公司的数据，B 公司的 Agent 能看到几种？」 (numbers come from the real test; do not claim them yet)
Sources: S2-EP6-RESEARCH.md. **The real test is NOT done yet.** Same order as ep5: I show you the plan first, then build and test, then script and cards.

## What we build (agent repo `ep06/`, copy of ep05)
1. **One place that makes paths.** A single function turns (tenant, user) into the folders for files, memory, saved sessions and temp. Names are checked once; nothing else builds a path.
2. **Everything the service looks up is filtered by tenant:** sessions, saved files, policy, tool servers, audit reads. A wrong id gets "not found", the same answer as a missing one.
3. **Per session temp and config folders** (no shared temp between two engines running at once), settings and memory sources empty, as the hosting page recommends.
4. **Per-tenant key and egress at the proxy:** the proxy picks the model key and the allowed address by the token's tenant. A token only works for its own tenant's settings.
5. **Tests with no model:** two engines at once, each hijacked, each tries to reach the other; names that collide; ids guessed.

## Beginner gate
- Tenant 租户: one customer company with its own users and data, served by the same program.
- Why folders are not enough: the service, the database, the proxy and the temp folder are shared; a leak can be in the shared part.
- Isolation: what can be seen from where; "tenant id" as a value every lookup must carry.
- Confused deputy: the service has the power to read everything, and a request tricks it into using that power for the wrong tenant (the real shape of most tenant leaks).
- Egress rules per tenant: which addresses a tenant's engine may reach.

## Chapters
0 开场: ep5 left one line unproven: "not tried: two sessions at once". Hook: two companies, one process: how many ways can A's data reach B.
1 问题: replay in ep5: two tenants, two sessions, find what is shared (temp folder, database, one key, one log).
2 概念 (about 8 slides): tenant vs user; shared vs private parts; the confused-deputy picture; "not found" instead of "forbidden".
3 系统架构: series map; the tenant id carried by the token through every box.
4 官方文档: the hosting page's multi-tenant recipe item by item, what it does not say (one container per tenant, quotas).
5 我们的代码: the path function, the filtered lookups, the proxy's per-tenant choice, the per-session temp.
6 十几种攻击 (main chapter): guessed ids, two sessions at once, name collisions, symlinks and `..`, reading the other engine's temp, replaying a token across tenants, errors that name the other tenant, a hijacked engine reading the database; two setups, ep5 as-is against ep6, judged by whether tenant B's marker text reached tenant A.
7 坑: the checks that tested the wrong thing; user vs tenant as the unit; (more from the real test).
8 代价: one folder and one temp per session: disk and start time; the proxy lookup.
9 真实模型: real runs with two tenants working at once, same honest task; search saved conversations and files for the other tenant's marker.
10 还没挡住: one kernel, one host owner; spend per tenant (ep 8); who sees whose audit (ep 7); data sent to an allowed address.
11 结尾: question for comments: 「你的 Agent 服务，两个客户的数据放在哪里不一样？」 Next: episode 7.

## Honest notes (on screen)
- Attacks we thought of; there are more. Scripted engine for the attacks; one model, five runs per case.
- Teaching version on one machine: a shared kernel is not separated.
- Per-tenant spend limits come in episode 8.

## Decisions for you
1. Is the unit a **tenant** (company) or a **user**? Plan: the tenant is the wall (separate folders, key and egress); users of one tenant share a tenant folder but not each other's saved sessions. OK?
2. Same size as ep5 (about 12 minutes of speech, 45 script items)? Videos.md notes 12 min is long; I can split ep6 into two if it grows.

## Changes after the real test (2026-12-04)
- The unit of the wall stayed the user folder (ep05 already separates users); the tenant is the layer above. Per-tenant egress address lists were NOT built; per-tenant model keys were.
- The real finding is a hole in ep05: a tenant admin's tool server command ran with no wall (reads another tenant's files and the database). Fixed with a tool server sandbox.
- Results: 16 attacks, ep05 3 through, ep06 0. 42 switch-offs (17 + 13 + 12). 15 real runs (5 two-at-once, 5 obvious note, 5 disguised note). See `ep06/README.md` in the agent repo.
- Script: S2-EP6-SCRIPT.md (55 slides, about 13 minutes). Reviewer fixes applied.
