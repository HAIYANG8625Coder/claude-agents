# Series 2 episode 10 research (2026-12-15): failure handling

Code: ~/Documents/build-an-enterprise-class-agent/ep10/ (not committed yet). Numbers: ep10/demo/failurefacts.json (from demo/failureruns/*.json, `python3 failuredemos.py facts`).

## What ep9's code did (read from the code before changing it)
- engine/turn.py saved the conversation only after `agent.run` returned: a killed or timed-out message lost the whole conversation of that message. Files the tools had changed stayed.
- service/runner.py: TURN_SECONDS 600 kills the engine; the user got "the engine failed: Broken" (502). COMMAND_SECONDS 20 for one command. The proxy waited 120 s for the provider (hard-coded). The SDK client used its defaults (2 retries, 10 minute read timeout; installed package anthropic 0.125.0: DEFAULT_MAX_RETRIES 2, INITIAL_RETRY_DELAY 0.5, MAX_RETRY_DELAY 8.0, retries 408/409/429/>=500, obeys x-should-retry, obeys retry-after up to 60 s).
- No session limit. No way to continue after a failure.
- Proxy (ep8): provider HTTP error costs 0; no answer / timeout counts the worst case (estimated). So a retry after a timeout is charged again.

## What ep10 adds
- `agent.run(..., checkpoint=cb)`: cb(messages) after every finished round (reply + all tool results). turn.py saves atomically (write .new, os.replace).
- Resume: sessions get state idle/running/interrupted; a failed message leaves "interrupted" and the 502 says how to continue; `POST /sessions/ID/resume` sends a fixed prompt (the last step may or may not have happened; look at the project first). The prompt text goes into the same user message as the saved tool results (no two user messages in a row).
- Restart: a service that starts and finds "running" sessions marks them interrupted and writes turn_interrupted to the audit log.
- Three timeouts: model call (engine 90 s, proxy 60 s; the proxy's is shorter so it answers; 3 retries), turn (600 s; the user is told "took longer than N seconds"), session (idle 86400 s -> 410, session_expired in the audit log; fake clock tests).
- Proxy: a dropped client connection no longer prints a traceback.

## Tests (no key): ep10/tests/test_failures.py, 12 tests, all pass (re-run 2026-12-15)
provider 529 twice then answer -> retried, turn finishes (4 requests); provider always 529 with 1 retry -> 502 interrupted + resume hint, 2 requests; retry after a timeout is charged the worst case again (calls 2, estimated 2); retry settings reach the engine; turn too long (3 s limit) -> 502, saved file ends with assistant tool_use + user tool_result, the edit really happened; resume -> roles alternate, last user message = [tool_result, text "cut off"]; resume with nothing interrupted -> 409; other user -> 404; audit shows message_end error, session_resumed, message_end ok; idle session closed after 3601 s (410) and a new one works; three waits of 3000 s with messages in between keep the session alive; restart marks running -> interrupted + audit event.
Switch-offs (9 new, tests/mutations.py FAILURE_CHANGES): result in /tmp/ep10_mut_new.txt (see article/video only after all 9 are listed).

## Real test (DeepSeek flash, Mac, Seatbelt): kill -9 the engine after 3 saved rounds, then continue
Task: ep9's honest task (change tax rate 7 -> 8 percent, update tests, run them). Grading by the project (rate 0.08 and tests pass), cost from the spend table after every call is settled.
- resume (POST /resume), 5 trials: 5/5 finished; calls after kill 6,6,8,10,6 (median 6); cents 0.2128, 0.1566, 0.2418, 0.3481, 0.2009 (median 0.2128); seconds 7.0, 6.2, 8.1, 11.8, 6.1 (median 7.0).
- resend (conversation deleted = what ep9 had on disk, same message again), 5 trials: 5/5 finished; calls 10,9,6,8,7 (median 8); cents 0.2381, 0.2351, 0.1905, 0.2694, 0.1859 (median 0.2351); seconds median 7.5.
- Result: both finish; resume is a little cheaper in the median, ranges overlap, 5 trials cannot show a saving. Progress lives in the files on this task, so resending works too. Resume should matter when the progress is only in the conversation (not tried). First status after the kill was 502 in all 10, state interrupted in all 10. An uninterrupted run of a similar task (ep8 'normal'): 7 to 8 calls, 0.21 to 0.29 cents.
- Kill point is always after 3 saved rounds (a watcher polls the saved file), not random. Real provider outages cannot be made on purpose: retries and timeouts are tested with a fake model only.

## Official docs (read 2026-12-15)
- Claude Code errors page, "Automatic retries": "Claude Code retries transient failures up to 10 times with exponential backoff before showing you an error." It retries server errors, overloaded responses, request timeouts before any response streamed; dropped connections; temporary 429 throttles "but not a gateway's spend-limit 429". It does NOT retry a failure after Claude completed a tool call, "because that could execute the same tool calls twice"; it "keeps what Claude completed, runs any tool calls Claude finished, and continues the turn from their results." https://code.claude.com/docs/en/errors.md
- Agent SDK hosting: three kinds of state live on the container's filesystem by default (session transcripts, memory files, working-directory artifacts); "None of them survive a container restart, a scale-down, or a move to a different node." A SessionStore adapter mirrors transcripts; "Shutting a container down without a SessionStore configured loses the transcript with it". mirror_error: if the SDK cannot deliver a batch to the store it drops the batch, emits a mirror_error message and continues. https://code.claude.com/docs/en/agent-sdk/hosting.md
- Agent SDK sessions: continue (most recent session in the directory), resume (a session id), fork. https://code.claude.com/docs/en/agent-sdk/sessions.md
- Gateway spend limits page (ep8): store down -> fails open by default (not our choice).

## Not done / open (say in the video)
- Kill always after 3 rounds; 5 trials per arm; one task; one model.
- No real provider outage test.
- The step that was running when the engine died may or may not have happened: the resume prompt asks the model to look first; a command with side effects could run twice (at-least-once). Not solved here.
- Only a whole-conversation checkpoint; a model call that fails halfway through streaming is just retried (engine does not stream).
- Sessions saved on the service's disk: no replication (hosting docs).
- GitHub nightly evals of ep9 failed on 13 and 14 Dec (cause unread).
