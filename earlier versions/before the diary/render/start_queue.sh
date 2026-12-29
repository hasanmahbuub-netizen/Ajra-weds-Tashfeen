#!/bin/zsh
# Starts the render queue in the background and keeps the Mac awake while it runs. Finished pictures are skipped.
cd "${0:A:h}"; q=$(cat .queue_pid 2>/dev/null)
[[ -n "$q" && "$(ps -p $q -o command= 2>/dev/null)" == *queue.sh* ]] && { for a in $(pgrep -P $q); do for b in $a $(pgrep -P $a); do for c in $b $(pgrep -P $b); do kill -CONT $c 2>/dev/null; done; done; done; echo "Already running: $q"; exit 0; }
[ -s queue.txt ] || { echo "queue.txt is empty: nothing to render."; exit 0; }
nohup ./queue.sh > /dev/null 2>&1 &! p=$!; nohup caffeinate -s -w $p > /dev/null 2>&1 &!
echo "Started: $p"; tail -2 queue.log; echo "Waiting:"; cat queue.txt
