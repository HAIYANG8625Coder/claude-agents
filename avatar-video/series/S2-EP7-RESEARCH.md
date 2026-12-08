# Series 2 episode 7 research: audit log (2026-12-08)

Topic: afterwards, say who did what and whether it was allowed, and notice if the record was changed. PRD R5, stories S1 and S2.

## Official pages (read 2026-12-08 through the web-fetch agent; check each quote on the page before it goes on screen)
- monitoring-usage: events are claude_code.<name> (user_prompt, tool_result, tool_decision, api_request, api_error and more; the event list rests on a model summary). Section "Audit security events": "OpenTelemetry events are the audit data source for Claude Code activity." Events can go to a SIEM; "Claude Code emits the raw event stream only."
- Content off by default: prompts (OTEL_LOG_USER_PROMPTS), responses, tool details, tool content, raw API bodies. SDK observability page: "The content your agent reads and writes is not recorded by default."
- Enforcement: telemetry variables in managed settings; a repo's settings files are ignored for exporter variables, but a repo can still set an exporter selector to none unless managed settings set it.
- Limits: batched export (logs 5 s); "anything still in the batch buffer is lost" if the process is killed; export errors are silent by default.
- Not found on the pages read: tamper evidence, hash chains, log integrity. Say "not on the pages we read", not "Claude Code has none".
- hooks: a hook is not a hard gate; managed hooks cannot be disabled from lower levels.

## Our code
- ep06 has no audit log in the service: only the proxy's record() hook (kept in memory unless one is passed).
- slice/service/audit.py (84 lines) already has a hash chain, one file per day, an anchor file, verify(); slice/verify_audit.py. Port it, do not rewrite.
- TRD: one audit writer (the service), engine events marked source: engine, cross-check engine reports against what the service and proxy saw, content null by default.

## Honest limits to state
- A hash chain shows change, it does not prevent it. The anchor is on the same host: whoever owns the host rewrites both. Real systems ship the log elsewhere.
- Engine events are self-reported. The cross-check only catches what the service or proxy also saw.
