#!/bin/sh
# the whole final render; every step skips frames that already exist, so it can be started again
cd "$(dirname "$0")"; echo $$ > final.pid
if [ ! -f plates.ok ]; then
./r.sh steps --size 1600x900 --plate a 200; ./r.sh class_b --size 1600x900 --plate b 441
./r.sh steps --size 720x1280 --plate a 200; ./r.sh class_b --size 720x1280 --plate b 441; touch plates.ok; fi
./all.sh fin 1600x900 24 1
./all.sh fin_t 720x1280 20 2
echo FINAL DONE
