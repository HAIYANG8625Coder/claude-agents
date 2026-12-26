#!/bin/zsh
# Real Claude Code run, four messages in one session, sandboxed, starting from an empty folder.
#   zsh run_demo.sh <scratch folder> <run name>
set -e
HERE=${0:A:h}; W=$1/$2; OUT=$HERE/runs/$2; mkdir -p $W $OUT
SET='{"enabledPlugins":{"telegram@claude-plugins-official":false},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}'
cd $W
for i in 0 1 2 3; do
  P=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))[int(sys.argv[2])])" $HERE/prompts.json $i)
  A=(); [ $i -gt 0 ] && A=(--resume $SID)
  claude -p "$P" $A --model sonnet --setting-sources project --strict-mcp-config --permission-mode acceptEdits --settings "$SET" \
    --max-budget-usd 3 --output-format stream-json --verbose < /dev/null > $OUT/turn$((i+1)).jsonl
  SID=$(python3 -c "import json,sys;print([json.loads(l) for l in open(sys.argv[1]) if l.strip()][-1]['session_id'])" $OUT/turn$((i+1)).jsonl)
  cp index.html $OUT/index-turn$((i+1)).html
done
sed -i "" -E -e "s#${W:A}#/demo#g" -e "s#$W#/demo#g" -e "s#$HOME#~#g" -e "s#/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad#/tmp/scratch#g" $OUT/*.jsonl
