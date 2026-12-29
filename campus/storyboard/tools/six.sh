#!/bin/zsh
# tools/six.sh <world> <WxH> <columns> <t> ...   one picture with several moments, for looking at them
SC=${OUT:-/private/tmp/claude-502/s/454359569686/scratchpad}; w=$1; s=$2; c=$3; shift 3; u="place.html?w=$w&t=0"; [[ $w = campus || $w = expo ]] && u="$w.html?t=0"
node tools/stills.mjs $SC/q_${w}_${s}_ $s "$u" $@ | grep -v 404; n=(); for t in $@; do n+=($SC/q_${w}_${s}_${t//\//_}.jpg); done
python3 - $SC/z_${w}_$s.jpg $c $n <<'P'
import sys;from PIL import Image
o,c,*n=sys.argv[1:];c=int(c);I=[Image.open(k) for k in n];w,h=I[0].size;s=min(1,1800/(c*w));w,h=int(w*s),int(h*s)
W=Image.new('RGB',(w*c,h*((len(n)+c-1)//c)))
for i,m in enumerate(I): W.paste(m.resize((w,h)),(w*(i%c),h*(i//c)))
W.save(o,quality=88)
P
