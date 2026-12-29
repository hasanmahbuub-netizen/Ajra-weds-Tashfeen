#!/bin/sh
# renders again everything the finishing review changed. Can be started again: finished parts are ticked in redo.ok
cd "$(dirname "$0")"; echo $$ > redo.pid; touch redo.ok
q(){ seq -s, "$@" | sed 's/,$//'; }
do_(){ n=$1; shift; grep -qx "$n" redo.ok && return; ./r.sh "$@" --force; echo "$n" >> redo.ok; echo "PART $n"; }
W="--size 1600x900 --samples 24 --out"; T="--size 720x1280 --samples 20 --out"
do_ w1 class_a $W fin --frames $(q 201 245),$(q 300 308),$(q 322 330),$(q 341 390)
do_ w2 wall $W fin --frames $(q 391 440)
do_ w3 class_b $W fin --frames $(q 545 553),$(q 562 570),$(q 578 586),$(q 592 600)
do_ w4 corridor $W fin --frames $(q 621 750)
do_ w5 bridge $W fin_s --sky --frames $(q 904 940)
do_ w6 bridge $W fin --frames $(q 751 918)
do_ w7 bridge $W fin_x --frames $(q 738 750)
do_ w8 dusk $W fin --frames $(q 1081 1320)
do_ w9 dusk $W fin_x --frames $(q 1069 1080)
do_ w10 aerial $W fin --frames $(q 962 1080)
echo WIDE DONE
do_ t1 class_a $T fin_t --frames $(q 201 2 245),$(q 299 2 309),$(q 321 2 331),$(q 341 2 389)
do_ t2 wall $T fin_t --frames $(q 391 2 439)
do_ t3 class_b $T fin_t --frames $(q 543 2 619)
do_ t4 corridor $T fin_t --frames $(q 621 2 749)
do_ t5 corridor $T fin_t_x --frames $(q 613 2 619)
do_ t6 bridge $T fin_t_s --sky --frames $(q 905 2 939)
do_ t7 bridge $T fin_t --frames $(q 751 2 917)
do_ t8 bridge $T fin_t_x --frames $(q 739 2 749)
do_ t9 dusk $T fin_t --frames $(q 1081 2 1319)
do_ t10 dusk $T fin_t_x --frames $(q 1069 2 1079)
do_ t11 aerial $T fin_t --frames $(q 963 2 1079)
echo REDO DONE
