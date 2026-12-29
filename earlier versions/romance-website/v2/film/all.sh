#!/bin/sh
# all.sh OUT WxH SAMPLES STEP : every shot, one after the other, skipping frames that exist; overlaps for the dissolves go to OUT_x
cd "$(dirname "$0")"; O=$1; S=$2; N=$3; P=$4; echo $$ > all.pid
over(){ ./r.sh $1 --size $S --samples $N --frames $2 --out ${O}_x; }
R="--size $S --samples $N --step $P --out $O"
./r.sh steps $R; ./r.sh class_a $R; ./r.sh wall $R; ./r.sh class_b $R; ./r.sh corridor $R; ./r.sh bridge $R; ./r.sh aerial $R; ./r.sh dusk $R
case $S in 720x*) over corridor 613,615,617,619;; esac
over bridge 738,739,740,741,742,743,744,745,746,747,748,749,750
over aerial 931,932,933,934,935,936,937,938,939,940
over dusk 1069,1070,1071,1072,1073,1074,1075,1076,1077,1078,1079,1080
echo ALLDONE
