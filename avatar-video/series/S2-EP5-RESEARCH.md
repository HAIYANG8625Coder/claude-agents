# Series 2 episode 5 research: a key the engine never sees (official sources; read 2026-12-03)

Pages read as Markdown on 2026-12-03: agent-sdk/secure-deployment, sandboxing, network-config, llm-gateway (code.claude.com/docs/en/). The sandboxing page was only read to about 40,000 of 111,650 characters; points marked [summary] come from a model summary and must be checked on the page before they go on screen.

## The proxy pattern (secure-deployment)
- Heading "Security boundaries": run a proxy outside the agent's environment that injects the key, "rather than giving an agent direct access to an API key."
- "The proxy pattern": "The agent never sees the actual credentials." Benefits: allow-list endpoints, log requests, keep credentials in one place.
- Option 1, `ANTHROPIC_BASE_URL="http://localhost:8080"`: "simple but only for sampling API requests"; the proxy gets plain HTTP, so it can add the key.
- Option 2, `HTTP_PROXY` / `HTTPS_PROXY`: for HTTPS the proxy "cannot see or modify request contents without TLS interception". A TLS-terminating proxy (mitmproxy, Envoy `credential_injector`, Squid, LiteLLM named) with its CA in the agent's trust store covers that.
- Custom tools: an MCP server or tool forwards to a proxy outside the sandbox, which adds the auth (example: a git proxy). "The agent never sees the credentials."
- Container with `--network none`: point the base URL at a localhost port and relay it to a host proxy over a mounted Unix socket.
- Limit: "Within your proxy's allowlist, the agent can send data to any allowed domain." Permissive credentials for an allowed domain stay a risk.

## Pitfall: tools that ignore proxy variables
- "Node.js `fetch()` ignores these variables by default" (Node 24+: `NODE_USE_ENV_PROXY=1`). "Not all programs respect `HTTP_PROXY`/`HTTPS_PROXY`"; workarounds: proxychains or an iptables redirect.
- Sandbox runtime: "A connection to an outside host that skips the proxy fails." Check: `curl --noproxy '*' https://example.com` should fail.

## Credentials inside commands (sandboxing)
- Sandboxed commands inherit Claude Code's environment by default, "including any secrets in its environment."
- "Protect credentials": `sandbox.credentials.files` and `sandbox.credentials.envVars` with `"mode": "deny"`: files unreadable, variables unset before each command. "There is no built-in credential deny list." Affects sandboxed Bash only; `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` strips credentials from all subprocesses.
- "Mask credentials" ([summary] for the settings): the command gets a per-session placeholder, and the sandbox proxy swaps in the real value on requests to allowed hosts (`injectHosts`), needs `network.tlsTerminate`. "The proxy substitutes the real value inside request contents, so it has to see them."
- Outside the sandbox with full access: hooks, local MCP servers, the status line, `apiKeyHelper`.
- Read-only code mounts can still expose credentials: exclude `.env`, `~/.git-credentials`, `~/.aws/credentials`, `~/.kube/config`, `.npmrc`, `.pypirc`, `*.pem`, `*.key`.

## Gateways (llm-gateway)
- "The provider key stays server-side"; each developer gets a gateway credential, so leaving the company revokes one credential.
- Managed settings: `allowedProviders: ["customEndpoint"]` plus the gateway's `ANTHROPIC_BASE_URL`: Claude Code "refuses a session pointed anywhere else" (v2.1.285+).
- "Anthropic doesn't endorse, maintain, or audit third-party gateway products."

## Not in the docs / our own
- A per-session token (not a per-developer credential) that the service issues for one message and the proxy checks; expiry and revocation; the proxy refusing when it cannot record the call (TRD v1.2).
- Proving the engine holds no key: environment, files, process list, memory, the proxy's own port from a command.
- The ep04 gap this closes: the engine wall allows port 443 on any host because the engine holds the key. With the proxy the engine needs one address only.

## Our existing pieces
- `slice/proxy/keyproxy.py` (201 lines, agent repo): checks a session token, records the call, adds the key, forwards; fails closed; refuses redirects; only https upstream (or 127.0.0.1 in tests).
- ep04 runner builds the engine environment with `MODEL_URL` and `MODEL_KEY`; `turn.py client()` reads both. Episode 5 changes this to the proxy URL and a session token.
