#!/bin/zsh
# The six Blender worlds of the diary at full size -> out/worlds. ./worlds.sh [place ...]
cd "${0:A:h}"; python3 scenes.py; mkdir -p out/worlds
P=("$@"); (( $# )) || P=(plaza_morning plaza_falgun plaza_boishakh audi gallery classroom)
for p in $P; do o=(--samples 48); [[ $p == gallery || $p == classroom ]] && o=(--samples 128 --engine CYCLES)
./turn.sh big /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python shots.py -- scenes.json $p out/worlds --scale ${SCALE:-1} $o 2>&1 | grep -E "SHOT|Error|line "; done
n=$(ls out/worlds/*.jpg | wc -l); echo "$n of 12 pictures"; (( n == 12 ))
