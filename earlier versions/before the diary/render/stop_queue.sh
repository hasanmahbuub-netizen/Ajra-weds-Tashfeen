#!/bin/zsh
# Stops the render queue and the Blender it started, by their process ids, and nothing else.
# ./stop_queue.sh        stops
# ./stop_queue.sh show   only shows what it would stop
# The place that was rendering stays first in queue.txt, so ./start_queue.sh goes on where it stopped.
cd "${0:A:h}"; q=$(cat .queue_pid 2>/dev/null)
[[ -n "$q" && "$(ps -p $q -o command= 2>/dev/null)" == *queue.sh* ]] || { echo "The queue is not running."; exit 0; }
kids() { local c; for c in $(pgrep -P $1); do echo $c; kids $c; done; }
all=($q $(kids $q)); ps -p ${(j:,:)all} -o pid,etime,command | cut -c1-120
[[ "$1" == show ]] && exit 0
kill $all; kill -CONT $all 2>/dev/null; sleep 3; for p in $all; do kill -0 $p 2>/dev/null && echo "still ending: $p"; done; rm -f .queue_pid; echo "Stopped."
