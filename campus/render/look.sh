#!/bin/zsh
# look.sh place points: small quick pictures of a place, to judge it before the real render
cd "${0:A:h}"; O=out/tests/look_$1; mkdir -p $O; rm -f $O/*.jpg(N)
./turn.sh small /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python pano.py -- specs/$1.json $O --do pictures --size 512 --samples 12 --only $2 > $O/log.txt 2>&1
grep -E "POINT|Error|error|File" $O/log.txt | head; for n in ${(s:,:)2}; do python3 strip.py $O $(printf %02d $n) 500; done
