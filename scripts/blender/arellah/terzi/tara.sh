#!/bin/bash
# tara.sh TAG name:viewpair ...: front and back of several garments on one sheet
cd "$(dirname "$0")"; Y=~/Documents/Arellah/yapim/terzi; T=$1; shift
for x in "$@"; do n=${x%%:*}; v=${x##*:}; for s in on ark; do echo "$n $v$s"; done; done | xargs -P5 -L1 bash -c '/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P bak.py -- s_$0 $1 d_$0 > /dev/null 2>&1'
python3 - $Y $T "$@" <<'P'
import sys; from PIL import Image
Y,T,*a=sys.argv[1:]; I=[Image.open(f"{Y}/s_{x.split(':')[0]}_{x.split(':')[1]}{s}.png").convert("RGB") for x in a for s in("on","ark")]; h=620; I=[i.resize((i.width*h//i.height,h)).crop(((i.width*h//i.height)//2-190,0,(i.width*h//i.height)//2+190,h)) for i in I]; n=8; o=Image.new("RGB",(380*min(n,len(I)),h*((len(I)+n-1)//n)))
for k,i in enumerate(I): o.paste(i,((k%n)*380,(k//n)*h))
o.save(f"{Y}/{T}.png")
P
