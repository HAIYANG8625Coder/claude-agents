# Series 2 episode 3 research: rules the model cannot argue with (official sources; read 2026-11-29)

Pages downloaded as Markdown from code.claude.com/docs/en/ and modelcontextprotocol.io on 2026-11-29; the quotes below were matched against those files. Check any quote on the page before it goes on screen.

## Prompt injection (security)
- "Prompt injection is a technique where an attacker attempts to override or manipulate an AI assistant's instructions by inserting malicious text."
- "A `-p` session shows neither prompt." (trust dialog and `.mcp.json` approval)
- Command injection detection: "In Manual mode, Claude Code asks before running a Bash command it can't fully analyze. An allow rule for part of a command, such as `Bash(git *)`, doesn't skip that prompt."
- "Fail-closed matching: In Manual mode, unmatched commands require approval by default"
- "Working directory boundary: ... The boundary is a permission prompt, so a Bash command you approve can still write anywhere your user account can"
- "While these protections significantly reduce risk, no system is completely immune to all attacks."
- Best practice listed: "Use virtual machines (VMs) to run scripts and make tool calls"

## Limits of command rules (permissions)
- "Bash permission patterns that try to constrain command arguments are fragile." Examples there: options before the URL, another protocol, redirects, variables.
- Deny and ask rules also apply to a command nested inside a subshell, a command substitution or a loop body. **Claude Code parses the shell; ours only splits and matches text.**
- "Claude Code is aware of shell operators ... Every subcommand must be allowed."
- Read-only commands such as `ls` and `cat` run without a prompt; unquoted globs make some commands prompt (write-capable ones such as `find`, `sed`).

## Tool servers (MCP)
- Claude Code mcp page: "Verify you trust each server before connecting it." (servers that fetch external content expose you to prompt injection risk)
- Security page: Anthropic "does not security-audit or manage any MCP server."
- MCP spec 2025-11-25, tools: clients "**MUST** consider tool annotations to be untrusted unless they come from trusted servers"; "there **SHOULD** always be a human in the loop with the ability to deny tool invocations."
- MCP spec 2025-11-25, overview: "descriptions of tool behavior such as annotations should be considered untrusted, unless obtained from a trusted server."
- Managed MCP: a `serverName` entry "is not a security control"; `serverCommand` entries match the command and arguments exactly; the `env` block isn't compared. `managed-mcp.json` fixes the set of servers; a cloned repository can't approve its own servers.
- Permission rule names: `mcp__<server>__*` or one tool; an allow rule with a specifier doesn't match any call.
- **Not found in the docs:** pinning a fingerprint of the tool descriptions. That is our own control; say so.

## Where the docs point for the rest
- Secure deployment (Agent SDK): "Defense in depth is still good practice though. For example, if an agent processes a malicious file that instructs it to send customer data to an external server, network controls can block that request entirely."
- Permissions: "For filesystem and network enforcement that doesn't depend on the command text, use sandboxing." (episode 4)

## Our own results (`ep03/`, 2026-11-29)
Numbers come from `ep03/demo/redteam.json`, `demo/cost.json`, `demo/facts.json`; the table is in `ep03/README.md`.
