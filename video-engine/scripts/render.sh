#!/bin/bash
# bash scripts/render.sh <CompositionId> <slug> [extra remotion args, e.g. --frames=0-89 for a quick test]
# Detached render (survives the end of a tool call). Poll:  tail -c 80 out/<slug>/render.log ; cat out/<slug>/render.done
cd "$(dirname "$0")/.." || exit 1
mkdir -p "out/$2"; rm -f "out/$2/render.done"
setsid nohup bash -c "npx remotion render src/index.ts $1 out/$2/raw.mp4 --crf=18 ${@:3} > out/$2/render.log 2>&1; echo \$? > out/$2/render.done" > /dev/null 2>&1 < /dev/null &
echo "render started: $1 -> out/$2/raw.mp4"
