#!/bin/zsh
# One look for every film: highlights glow, warm lights, soft blacks. Reads out/v2/<shot>/NNN.jpg, writes ../site/film/.
#   ./v2/grade.sh [campus classroom gallery falgun boishakh night audi]      (campus also needs ../motion/out/Routes.mp4)
cd "${0:a:h}/.."; O=../site/film; T=out/v2/graded; mkdir -p $T
LOOK="format=gbrp,split[a][b];[b]curves=all='0/0 .62/0 .86/.55 1/1',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=.42,curves=r='0/.012 .5/.515 1/1':g='0/.008 .5/.5 1/.992':b='0/.02 .5/.482 1/.955',eq=saturation=1.07:contrast=1.03,vignette=PI/8"
X=(-c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -movflags +faststart -an); Q=(-y -v error)
one() { ffmpeg $Q -framerate 24 -i out/v2/$1/%03d.jpg -vf "$LOOK,scale=1600:1120" -c:v libx264 -preset fast -crf 10 -pix_fmt yuv420p $T/$1.mp4; }
# a loop without a seam: the end melts into the beginning
loop() { one $1; ffmpeg $Q -i $T/$1.mp4 -i $T/$1.mp4 -filter_complex "[0]trim=start_frame=16,setpts=PTS-STARTPTS[m];[1]trim=end_frame=16,setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration=0.6667:offset=2.6667,format=yuv420p" $X $O/$1.mp4; }
campus() { for s in dawn front corridor bridge arrive steps; do one $s & done; wait
  # on two pages she walks on the left one and he on the right one; on a phone above each other
  for w in wide tall; do [[ $w = wide ]] && { B="scale=1600:1120"; R=Routes; G=$B; C="[2]crop=800:1120:400:0[l];[3]crop=800:1120:400:0[r];[l][r]hstack"; F=campus; } || { B="crop=517:1120:560:0,scale=900:1950:flags=lanczos,setsar=1"; C="[2]crop=1034:1120,scale=900:975,setsar=1[l];[3]crop=1034:1120,scale=900:975,setsar=1[r];[l][r]vstack"; F=campus-tall; R=RoutesTall; G="scale=900:1950,setsar=1"; }
    ffmpeg $Q -i $T/dawn.mp4 -i $T/front.mp4 -i $T/corridor.mp4 -i $T/bridge.mp4 -i $T/arrive.mp4 -i $T/steps.mp4 -i ../motion/out/$R.mp4 -filter_complex "[0]$B,fps=24,settb=1/24,format=yuv420p[a];[1]$B,fps=24,settb=1/24,format=yuv420p[b];[6]eq=saturation=.92:brightness=-.02,$G,fps=24,settb=1/24,format=yuv420p[c];$C,setsar=1,fps=24,settb=1/24,format=yuv420p[d];[4]$B,fps=24,settb=1/24,format=yuv420p[e];[5]$B,setpts=1.25*PTS,fps=24,settb=1/24,format=yuv420p[f];[a][b]xfade=duration=.5:offset=5[1a];[1a][c]xfade=duration=.5:offset=8[1b];[1b][d]xfade=duration=.4:offset=12.6[1c];[1c][e]xfade=duration=.5:offset=15.1[1d];[1d][f]xfade=duration=.6:offset=19[v]" -map "[v]" $X $O/$F.mp4; done; }
still() { ffmpeg $Q -i out/v2/$1/001.jpg -vf "$LOOK" -q:v 2 -frames:v 1 $O/$1.jpg; }
L=($@); (( $#L )) || L=(campus classroom gallery falgun boishakh night audi)
for s in $L; do case $s in campus) campus;; classroom|falgun|boishakh) loop $s;; audi) still audi; still audidark; python3 -c "import json;json.dump({k:json.load(open(f'out/v2/{k}/marks.json')) for k in ('classroom','audi') if __import__('os').path.exists(f'out/v2/{k}/marks.json')},open('$O/marks.json','w'))";; *) one $s; ffmpeg $Q -i $T/$s.mp4 $X $O/$s.mp4;; esac; echo "GRADED $s"; done
