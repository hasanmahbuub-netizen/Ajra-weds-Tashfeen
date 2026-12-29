#!/bin/zsh
# renders the places in queue.txt one after another; edit queue.txt at any time: the first line is taken, then removed
cd "${0:A:h}"; echo $$ > .queue_pid
while :; do L=$(head -1 queue.txt); [ -z "$L" ] && { sleep 15; [ -s queue.txt ] || break; continue; }
  echo "$(date +%H:%M) start $L" >> queue.log; ./turn.sh big ./pano.sh ${=L} >> queue.log 2>&1; grep -vxF -- "$L" queue.txt > .q; mv .q queue.txt; echo "$(date +%H:%M) end $L" >> queue.log; done; rm .queue_pid
