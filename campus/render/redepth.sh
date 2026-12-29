#!/bin/zsh
# redepth.sh <place>: makes the depth of a finished place again, finer, and swaps it in at the end
cd "${0:A:h}"; O=out/redepth_$1; mkdir -p $O
./turn.sh small /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python pano.py -- specs/$1.json $O --do depth ${@:2} > $O/log.txt 2>&1 || { tail -3 $O/log.txt; exit 1; }
mv $O/*_depth.bin out/$1/ && mv $O/place.json out/$1/ && mv $O/log.txt out/$1/redepth.log && rmdir $O && echo "$1 done"
