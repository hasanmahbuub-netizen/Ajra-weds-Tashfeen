#!/bin/zsh
# way.sh: the approved in-between standing points (29 Dec 2026), one place after another, in the big lane. Finished pictures are skipped.
cd "${0:A:h}"
for p in canteen_way plaza_falgun_way plaza_boishakh_way classroom_way; do echo "$(date +%H:%M) $p"; ./turn.sh big ./pano.sh $p 1536 32; done; echo "$(date +%H:%M) done"
