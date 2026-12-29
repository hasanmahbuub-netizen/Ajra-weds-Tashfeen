#!/bin/zsh
# Renders every shot, one after another. Safe to stop and start again: pictures that exist are skipped.  SCALE=.8 for smaller ones.
cd "${0:a:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender
L=($@); (( $#L )) || L=(plan audi audidark steps dawn front arrive corridor bridge classroom gallery falgun boishakh night)
for s in $L; do ./turn.sh big $B -b --python-exit-code 1 --python v2/scenes.py -- $s --scale ${SCALE:-1} --samples 16 2>&1 | grep -E 'SHOT|Error|line [0-9]'; echo "DONE $s $(date +%H:%M)"; done
