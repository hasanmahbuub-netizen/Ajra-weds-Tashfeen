#!/bin/zsh
# Follows a running ./v2/all.sh: every shot that is done is graded and goes into the site at once. At the end dawn and steps, first made smaller, are rendered again at full size.
#   ./v2/follow.sh <log of all.sh> <folder with the sharper hall>
cd "${0:a:h}/.."; LOG=$1; HALL=$2; typeset -A got
has() { grep -aq "DONE $1 " $LOG && [[ $(ls out/v2/$1 | grep -c '^[0-9]*.jpg') -ge $2 ]]; }
put() { ./v2/grade.sh $1 && python3 ../diary/prints_scenes.py && echo "IN THE SITE $1 $(date +%H:%M)"; got[$1]=1; }
while (( $#got < 7 )); do
  if [[ -z $got[audi] && -s $HALL/audidark_001.jpg ]]; then sleep 5; cp $HALL/audi_001.jpg out/v2/audi/001.jpg; cp $HALL/audidark_001.jpg out/v2/audidark/001.jpg; put audi; fi
  [[ -z $got[campus] ]] && has front 84 && has arrive 108 && has corridor 72 && has bridge 72 && put campus
  [[ -z $got[classroom] ]] && has classroom 96 && { put classroom; ./v2/grade.sh audi; }
  [[ -z $got[gallery] ]] && has gallery 144 && put gallery
  [[ -z $got[falgun] ]] && has falgun 96 && put falgun
  [[ -z $got[boishakh] ]] && has boishakh 96 && put boishakh
  [[ -z $got[night] ]] && has night 120 && put night
  sleep 15
done
for s in steps dawn; do n=$([[ $s = steps ]] && echo 120 || echo 132); ./turn.sh big /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 --python v2/scenes.py -- $s --out out/v2/$s-full --scale 1 --samples 16 2>&1 | grep -E 'Error'; if [[ $(ls out/v2/$s-full | grep -c jpg) -ge $n ]]; then mv out/v2/$s out/v2/$s-small; mv out/v2/$s-full out/v2/$s; put campus; fi; done; echo "ALL IN THE SITE $(date +%H:%M)"
