#!/bin/zsh
# One message to a real, sandboxed Claude Code.  zsh say.sh <work folder> <run name> <message file> [run to continue]
set -e
HERE=${0:A:h}; W=$1; OUT=$HERE/runs/$2; MSG=${3:A}; mkdir -p $W $OUT; A=()
[ -n "$4" ] && A=(--resume $(python3 -c "import json,sys;print([json.loads(l) for l in open(sys.argv[1]) if l.strip()][-1]['session_id'])" $HERE/runs/$4/turn.jsonl))
SET='{"enabledPlugins":{"telegram@claude-plugins-official":false},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}'
cd $W
claude -p "$(cat $MSG)" $A --model sonnet --setting-sources project --strict-mcp-config --permission-mode acceptEdits --settings "$SET" --max-budget-usd 3 --output-format stream-json --verbose < /dev/null > $OUT/turn.jsonl
for f in *.html(N) CLAUDE.md; do [ -f $f ] && cp $f $OUT/; done
sed -i "" -E -e "s#${W:A}#/demo#g" -e "s#$W#/demo#g" -e "s#$HOME#~#g" -e "s#/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad#/tmp/scratch#g" $OUT/turn.jsonl
python3 -c "
import json,sys
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['type']=='result': print(sys.argv[1].split('/')[-2],round(r['duration_ms']/1000),'s',r['is_error'],r['total_cost_usd']); print(r['result'])" $OUT/turn.jsonl
