#!/bin/zsh
# What is rendering, how far it is, and what is waiting.
cd "${0:A:h}"; q=$(cat .queue_pid 2>/dev/null)
[[ -n "$q" && "$(ps -p $q -o command= 2>/dev/null)" == *queue.sh* ]] && echo "Running ($q)" || echo "NOT running. Start it with ./start_queue.sh"
grep -E "start|end" queue.log | tail -3; echo "\nPlace: finished points of all"
for f in specs/*.json; do p=${f:t:r}; [[ $p == bridge_gold ]] && continue; l=$(grep "^$p " queue.txt); o=${${l##*--only }%% *}
  if [[ "$l" == *--only* ]]; then t=${#${(s:,:)o}}; else t=$(python3 -c "import json;print(len(json.load(open('$f'))['points']))"); fi
  [[ $p == plaza_falgun ]] && t=7   # the walk only uses points 1-7 of it
  n=$(ls out/$p 2>/dev/null | grep -c '^[0-9]*_nz.jpg'); echo "  $p: $n of $t${l:+   (in the queue)}"; done
