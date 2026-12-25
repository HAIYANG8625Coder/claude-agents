#!/bin/zsh
# Real Claude Code run, five messages in one session, sandboxed.   zsh run_demo.sh <scratch folder> <run name>
set -e
HERE=${0:A:h}; W=$1/$2; OUT=$HERE/runs/$2; mkdir -p $W $OUT
python3 $HERE/make_tables.py $W/sales $OUT/truth.json > /dev/null
(cd $W/sales && shasum -a 256 *) > $OUT/original-hashes.txt
SET='{"enabledPlugins":{"telegram@claude-plugins-official":false},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false}}'
cd $W
for i in 0 1 2 3 4; do
  P=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))[int(sys.argv[2])])" $HERE/prompts.json $i)
  A=(); [ $i -gt 0 ] && A=(--resume $SID)
  claude -p "$P" $A --model sonnet --setting-sources project --strict-mcp-config --permission-mode acceptEdits --settings "$SET" \
    --max-budget-usd 2 --output-format stream-json --verbose < /dev/null > $OUT/turn$((i+1)).jsonl
  SID=$(python3 -c "import json,sys;print([json.loads(l) for l in open(sys.argv[1]) if l.strip()][-1]['session_id'])" $OUT/turn$((i+1)).jsonl)
  mkdir -p $OUT/after-turn$((i+1)); for f in report.py 汇总.csv 报告.html; do [ -f $f ] && cp $f $OUT/after-turn$((i+1))/; done
  echo "$2 turn $((i+1)) done"
done
(cd $W/sales && shasum -a 256 *) > $OUT/hashes-after.txt
sed -i "" -E -e "s#${W:A}#/demo#g" -e "s#$W#/demo#g" -e "s#$HOME#~#g" -e "s#/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad#/tmp/scratch#g" $OUT/*.jsonl $OUT/after-turn*/*(N.)
