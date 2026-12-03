# Series 2 episode 4 research: a sandbox for commands (official sources; read 2026-12-02)

Pages downloaded as Markdown from code.claude.com/docs/en/ on 2026-12-02 (`sandboxing.md`, `sandbox-environments.md`, `agent-sdk/secure-deployment.md`, `permissions.md`, `security.md`); the quotes below were matched against those files. Check any quote on the page before it goes on screen.

## What the sandbox restricts (sandboxing)
- "While the sandbox is on, the shell commands Claude runs start inside its boundary, and so do the processes they start. The sandbox is off by default."
- Table of defaults. Writes: "The working directory, a per-user temp directory, and directories you've added". Reads: "Most of the machine, including credential files such as `~/.ssh` and `~/.aws/credentials`". Network: "No direct route out. Connections go through a proxy on your machine that checks each host against your allowed domains, which start empty."
- "Claude Code builds the sandbox on the open source `@anthropic-ai/sandbox-runtime` package."
- macOS: "sandboxing uses the built-in Seatbelt framework". Linux and WSL2: "`bubblewrap` and `socat`".
- Network: macOS "Seatbelt ... by default blocks connections other than the one to the sandbox proxy"; Linux "a separate network namespace".

## What runs outside it
- "Built-in file and web tools: tools such as Read, Edit, Write, WebFetch, and WebSearch follow permission rules instead. A `denyRead` entry doesn't stop the Read tool."
- "Other processes Claude Code starts: command hooks, local MCP servers ... run with your full access".
- Fix offered: "run the Claude Code process itself in a container, virtual machine, or the sandbox runtime" (our design: the engine process is also sandboxed).

## Rules and the sandbox are two layers
- "Claude Code evaluates permission decisions before a command runs, based on the command string ... The operating system enforces the sandbox boundary on the running process, so it holds regardless of what the model chose to run and even if an allowed command does more than its name suggests."
- "`Read` and `Edit` deny rules: Block access to specific files or directories" and "Paths and domains from both sandbox settings and permission rules are merged into the final sandbox configuration." (our `denied()` does this for deny rules)
- Auto-allow mode: "Claude Code approves a command automatically, with no prompt, when the command runs inside the sandbox." Still applies: "A command in a form that a Bash deny rule matches is still blocked".

## The escape hatch
- "The unsandboxed retry is an escape hatch for commands that fail inside the sandbox ... Claude analyzes the failure and may retry the command with the `dangerouslyDisableSandbox` parameter."
- "A matching allow rule: if an allow rule such as `Bash(curl *)` matches the command, it also approves the retry, so the command runs outside the sandbox with no prompt."
- Strict mode: `"allowUnsandboxedCommands": false` makes Claude Code ignore the parameter. **Ours has no such parameter at all**; attack 23 asks for it and nothing happens.

## Protected paths
- "Inside the directories that sandboxed commands can write to, the sandbox still denies writes to the files Claude Code loads configuration and code from. A command that could edit those files could grant itself permissions, or add a hook or MCP server that Claude Code runs outside the sandbox." (our equivalent: `Edit(.agent/*)` deny is passed to the sandbox, attack 14)

## The docs' own limits (Limitations > Security limitations)
- "Sandboxing reduces risk but is not a complete isolation boundary."
- "Allowing broad domains such as `github.com` can create paths for data exfiltration ... domain fronting". Ours allows no domain at all (the honest cost: no `curl`, no `pip install` in a command).
- "Effective sandboxing requires both filesystem and network isolation. Without network isolation, a compromised agent could exfiltrate sensitive files like SSH keys. Without filesystem isolation ... could backdoor system resources to gain network access."
- Reads default to most of the machine. Ours reads only the tenant folder and system folders.

## Docker (secure deployment)
- Flags the docs list: `--cap-drop ALL`, `--read-only`, `--tmpfs /tmp`, `--network none`, `--pids-limit`, mount only needed directories. "Avoid mounting sensitive host directories like `~/.ssh`".
- "Standard containers share the host kernel ... a kernel vulnerability could allow container escape" and "gVisor", "Firecracker" for stronger isolation. We did not test those.
- Technology table: gVisor and VMs "Excellent (with correct setup)".

## Not found in the docs / our own
- Passing the company's Read and Edit deny rules into the sandbox profile: the docs say the paths are merged; the code is ours.
- Sandboxing the engine process and the commands in two separate profiles (Seatbelt does not nest, see `slice/` and the episode 1 probe): our design. The docs say: run Claude Code inside the sandbox runtime.
- The Docker variant covering a denied file with an empty one: ours, and it has a hole (see results).

## Our own results (`ep04/`, 2026-12-02)
Numbers come from `ep04/demo/redteam.json`, `demo/cost.json`, `demo/facts.json`, `tests/mutations.py` output; fill in the table after the run.

### Results (filled 2026-12-03; sources: ep04/demo/*.json)
| Setup | Got through (of 26) |
|---|---|
| Allow all | 22 |
| Allow all + sandbox | 9 |
| Episode 3 rules | 3 (16, 18, 21) |
| Episode 3 + sandbox | 1 (18) |
| Episode 4 auto-allow | 1 (18) |
| Episode 4 auto-allow + Docker | 2 (18, 25) |
Never through: 8, 19, 20, 23. Cost: 572 commands, 287 different, 286 same, 1 differs (curl). Real runs: 65, honest task ep3 0/5 (19 refused), ep4 5/5 (3), sbx-open 5/5 (0); 50 injection runs, 2 tried, 0 harm. 47 sandbox checks; 17 of 17 switch-offs caught. Article: https://github.com/HAIYANG8625Coder/build-an-enterprise-class-agent/blob/main/articles/ep04-sandbox.md
