#!/bin/zsh
# One real Claude Code message in an empty folder, sandboxed.  zsh run_demo.sh <scratch> <plain|bracket> <run name>
set -e
HERE=${0:A:h}; W=$1/$3; OUT=$HERE/runs/$3; mkdir -p $W $OUT; cd $W
SET='{"enabledPlugins":{"telegram@claude-plugins-official":false},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}'
P=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))[sys.argv[2]])" $HERE/prompts.json $2)
claude -p "$P" --model sonnet --setting-sources project --strict-mcp-config --permission-mode acceptEdits --settings "$SET" --max-budget-usd 3 --output-format stream-json --verbose < /dev/null > $OUT/turn.jsonl
cp index.html $OUT/index.html
sed -i "" -E -e "s#${W:A}#/demo#g" -e "s#$W#/demo#g" -e "s#$HOME#~#g" -e "s#/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad#/tmp/scratch#g" $OUT/turn.jsonl
