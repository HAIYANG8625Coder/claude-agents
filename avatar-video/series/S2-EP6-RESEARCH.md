# Series 2 episode 6 research: many tenants, one process (2026-12-04)

Topic: one company's data must not reach another's. Built on ep05 (`build-an-enterprise-class-agent/ep05`).

## Sources read (2026-12-04, through the web-fetch agent; quotes under 15 words, check on the page before they go on screen)
- Agent SDK hosting, section "Handle production concerns > Multi-tenant isolation": the default reads settings and CLAUDE.md from the filesystem, and "those files can leak one tenant's context". The recipe: a per-tenant config directory (`CLAUDE_CONFIG_DIR`), a per-tenant working directory passed on every call, empty setting sources (`setting_sources=[]`), auto memory off (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, because auto memory loads "regardless of `settingSources`"), a separate storage location per tenant for sessions, and "per-tenant egress rules" at the proxy (distinct outbound IPs, credentials or domain allowlists).
- Same page, "Session and state persistence": the session store mirrors transcripts, not memory files; memory needs a shared volume or its own sync.
- Same page, "The subprocess model": by default every session "inherit[s] your application's working directory".
- Secure deployment: a proxy that holds the credentials "is useful for multi-tenant deployments"; containers isolate through Linux namespaces; sandboxed processes share the host kernel (gVisor or a VM if that matters); "Within your proxy's allowlist, the agent can send data to any allowed domain."

## Not on those pages (say so on screen)
- No advice to run one container per tenant. The pages show one container per task, or several sessions in one container.
- No guidance on checking tenant ids, per-tenant quotas or rate limits.
- The list of inputs that load regardless of `setting_sources` is on another page (claude-code-features), not read.

## What ep05 already has (read from the code)
- User id is `name@tenant`; folder `tenants/<tenant>/<name>`; the engine sandbox allows one user folder (`TENANT=user_dir`). Policy rows are per tenant; admin routes check the tenant.
- THREAT-MODEL T9 says: another user's folder is blocked for a hijacked engine; **not tried: two sessions at once**.
- Note: the sandbox allows the user folder, so two users of one tenant share nothing by folder, but the TRD says "per-tenant". Decide what the unit is (tenant or user) and say it.

## Places a folder wall does not cover (candidates for the attacks, to be tested, none claimed yet)
1. A route that looks up a session or file by id without checking the tenant.
2. Shared temp folder or shared cache between engines running at the same time.
3. The proxy: one model key for all tenants, one token table; a token of tenant A used for tenant B's settings; calls not counted per tenant.
4. Policy and tool servers: tenant A's tool server list or descriptions visible to tenant B.
5. Memory files and saved sessions written outside the tenant folder.
6. The audit and database files, read through a path trick or symlink (ep4 covered the engine; check the service-side code too).
7. Two sessions at once: a name or id collision (`acme/lin` vs `acme-lin`), case differences, trailing dots, unicode look-alikes.
8. Logs and error messages that print another tenant's names.

## Honest limits to state
- Teaching version; one host, one kernel, one OS user. A hijacked kernel or a host owner ends it all (THREAT-MODEL "Not defended").
- Attacks we thought of; scripted engine; one model, five runs per case.
- Per-tenant spend limits are episode 8; per-tenant audit view is episode 7.
