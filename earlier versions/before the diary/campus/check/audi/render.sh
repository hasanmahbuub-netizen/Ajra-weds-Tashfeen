#!/bin/zsh
# test pictures of the seat and the way to it
cd "${0:A:h}/../../render"
for n in 35 34 7,33 30,31,32 6; do /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python pano.py -- ../check/audi/audi_seat.json ../check/audi/hall/audi --size 640 --samples 12 --only $n; done
