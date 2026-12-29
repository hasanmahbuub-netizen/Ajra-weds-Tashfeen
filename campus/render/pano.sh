#!/bin/zsh
# pano.sh <place> [size] [samples] [more options]: depth, then pictures, for every standing point. Finished files are skipped.
cd "${0:a:h}"; p=$1; mkdir -p out/$p
/Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python pano.py -- specs/$p.json out/$p --size ${2:-2048} --samples ${3:-32} ${@:4} > out/$p/render.log 2>&1
grep -hE "POINT|Error|odd uv" out/$p/render.log
