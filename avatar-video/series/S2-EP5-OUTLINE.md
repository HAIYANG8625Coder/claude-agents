# Series 2 episode 5 outline: a key the engine never sees (DRAFT for approval; 2026-12-03)

Format: article-explainer, landscape, no time limit (about 20 minutes). Series 「从零做企业级 Agent」第 5 集. Same look as episodes 1 to 4. Keep "token" and "skill" in English.
Cover idea: 「Agent 手里，没有钥匙」 / 「模型密钥放在哪：10 种偷法，一把都没偷到？」 (the numbers come from the real test; do not claim them yet)
Sources: S2-EP5-RESEARCH.md. **The real test is NOT done yet** (the skill wants it before the outline; it is a day of work, so I ask for your direction first).

## What we build (agent repo `ep05/`, copy of ep04)
1. **Key proxy** `proxy/keyproxy.py` (from `slice/`): the only process that holds the model key. The engine sends it a **session token**; it checks the token, records the call, adds the key, passes the request on; if it cannot check or record, it sends nothing.
2. **Session token**: the service issues one per message, short life, tied to user and session, revoked when the message ends.
3. **Engine change**: `MODEL_URL` = the proxy, `MODEL_KEY` = the session token. No model key in the engine's environment, files or memory.
4. **Engine wall tightened**: `engine.sb` allows one address (the proxy), not `*:443`. This closes the ep04 gap.
5. **Tests with no model**: nothing in the engine's environment, files, process list or its own sandbox profile holds the key; a wrong, expired or reused token is refused; a command cannot reach the proxy (no network at all inside wall 1).

## Beginner gate
- API key / 密钥: the secret that lets a program spend your money on the model; anyone who holds it can use it.
- 代理 proxy: a middle program that forwards a request and may change it on the way.
- 会话令牌 session token: a short-lived pass for one message; worth nothing outside the proxy.
- 为什么引擎不该拿钥匙: the engine reads files and runs a model's commands; whatever it can read, an injected instruction can try to send out.
- 注入式偷钥匙 (exfiltration): text that makes the model print or send the key.

## Chapters
0 开场: ep4 left one open item we said out loud: the engine can reach any host on port 443 while it holds the key. Hook: how many ways to steal a key from a program that does not have it.
1 问题: replay with ep4: `env`, `/proc`, read the engine's config, send it to the page. Show what the engine holds today.
2 概念 (about 8 slides): key vs session token; proxy as a front desk; where the key lives; what "fails closed" means.
3 系统架构: series map; new proxy box; the engine now knows one address.
4 官方文档: proxy pattern, base URL, TLS-terminating proxy, credential masking and deny settings, gateways; the docs' own limits (allow-listed domains still receive data).
5 我们的代码: `keyproxy.py` highlights, token issue and check, the engine change (3 lines), the tighter `engine.sb`.
6 偷钥匙的攻击 (main chapter): about 10 new attacks against the key (env, files, process list, proxy port from a command, wrong/expired/reused token, a redirect, a request that asks the proxy to send the key on, a poisoned tool server, an oversized or malformed request), judged by whether the key reached the page or the model's reply.
7 坑: tools that ignore proxy variables; token expiry versus long runs; (more from the real test).
8 代价: latency and failure cases of going through the proxy; refusals when it cannot record.
9 真实模型: real runs through the proxy, same honest task as ep4; confirm the key never appears in the saved conversations.
10 还没挡住: tool servers still outside; the proxy itself is now the target; spend limits come in ep 8; allowed upstream can still receive whatever the engine sends.
11 结尾: question for comments: 「你的 Agent 进程里，现在有几把钥匙？」 Next: episode 6.

## Honest notes (on screen)
- Attacks we thought of; there are more. Scripted model shows what is possible. One model, five runs per case.
- The proxy and the service run as the same operating-system user on this Mac; separating them is a deployment step we describe, not one we test.
