#!/bin/zsh
# Renders the Remotion films into out/:  ./render.sh [Routes Slides Everybody EverybodyTall]
cd "${0:a:h}"; L=($@); (( $#L )) || L=(Routes RoutesTall Slides Everybody EverybodyTall)
for n in $L; do npx remotion render src/index.ts $n out/$n.mp4 --codec=h264 --crf=$([[ $n = Routes* ]] && echo 8 || echo 18) --scale=$([[ $n = Slides ]] && echo .75 || echo 1) --concurrency=4 --browser-executable="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --chrome-mode=chrome-for-testing --log=error && echo "DONE $n"; done
