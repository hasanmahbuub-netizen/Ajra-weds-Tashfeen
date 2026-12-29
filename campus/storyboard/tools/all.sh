#!/bin/zsh
# takes all pictures of the storyboard into pictures/: <world>_<wide|tall>_<1|2|3>.jpg and <world>_look_<1|2>.jpg      tools/all.sh [world ...]
cd ${0:A:h}/..; one() { w=$1; a=$2; b=$3; c=$4; l1=$5; l2=$6; u="place.html?w=$w&t=0"; [[ $w = campus || $w = expo ]] && u="$w.html?t=0"; T=$(mktemp -d)
 (node tools/stills.mjs $T/w 1440x810 "$u" $a $b $c $c/$l1 $c/$l2; node tools/stills.mjs $T/t 390x844 "$u" $a $b $c) </dev/null | grep -v 404
 i=1; for t in $a $b $c; do mv $T/w$t.jpg pictures/${w}_wide_$i.jpg; mv $T/t$t.jpg pictures/${w}_tall_$i.jpg; ((i++)); done; mv $T/w$c${${:-/$l1}//\//_}.jpg pictures/${w}_look_1.jpg; mv $T/w$c${${:-/$l2}//\//_}.jpg pictures/${w}_look_2.jpg; rmdir $T; }
all=("campus 0 5.6 13 150/6 60/4" "classroom 0 5.3 9 112/0 70/0" "canteen 0 5 9 160/2 -150/2" "hall 0 4 10 150/-6 80/-4" "expo 0 4.5 9.4 150/2 -75/0" "gallery 0 4 8.6 150/0 80/2" "falgun 0 4.6 9.6 170/6 75/8" "boishakh 0 4 9 150/8 -80/4" "lights 0 4.8 9 150/8 70/8")
n=0; for l in $all; do x=(${=l}); [[ $# -gt 0 && ${@[(Ie)$x[1]]} = 0 ]] && continue; one $x & ((++n % 4 == 0)) && wait; done; wait
