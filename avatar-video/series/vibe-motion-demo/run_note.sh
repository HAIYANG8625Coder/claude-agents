#!/bin/zsh
# Follow-up message in the same session: the timed note.  zsh run_note.sh <scratch> <run to continue> <new run name>
set -e
HERE=${0:A:h}; W=$1/$2; OUT=$HERE/runs/$3; mkdir -p $OUT; cd $W
SID=$(python3 -c "import json,sys;print([json.loads(l) for l in open(sys.argv[1]) if l.strip()][-1]['session_id'])" $HERE/runs/$2/turn.jsonl)
SET='{"enabledPlugins":{"telegram@claude-plugins-official":false},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}'
P=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['note'])" $HERE/prompts.json)
claude -p "$P" --resume $SID --model sonnet --setting-sources project --strict-mcp-config --permission-mode acceptEdits --settings "$SET" --max-budget-usd 3 --output-format stream-json --verbose < /dev/null > $OUT/turn.jsonl
cp index.html $OUT/index.html
sed -i "" -E -e "s#${W:A}#/demo#g" -e "s#$W#/demo#g" -e "s#$HOME#~#g" -e "s#/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad#/tmp/scratch#g" $OUT/turn.jsonl
