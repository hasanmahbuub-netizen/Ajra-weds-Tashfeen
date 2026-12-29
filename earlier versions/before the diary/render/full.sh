#!/bin/zsh
# The finished stills and camera moves, one place after another:  ./full.sh <place[:shot,shot]> ...   Run in the background; it waits for its turn.
cd "${0:A:h}"; mkdir -p out/shots/full
for x in "$@"; do p=${x%%:*}; o=(); [[ $x == *:* ]] && o=(--only ${x#*:})
  ./turn.sh big /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python shots.py -- shots.json $p out/shots/full --scale 1 --samples ${SAMPLES:-40} --frames 36 $o 2>&1 | grep -E "SHOT|MOVE|Error|line " | sed "s/^/$(date +%H:%M) /"; done
