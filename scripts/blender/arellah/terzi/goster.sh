#!/bin/bash
# goster.sh TAG parts view... -> TAG.png side by side
Y=~/Documents/Arellah/yapim/terzi; cd "$(dirname "$0")"; T=$1; P=$2; shift 2
for v in "$@"; do /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P bak.py -- $T $v $P > $Y/v_$v.log 2>&1 & done; wait
python3 - $Y $T "$@" <<'P'
import sys; from PIL import Image
Y,T,*v=sys.argv[1:]; I=[Image.open(f"{Y}/{T}_{x}.png").convert("RGB") for x in v]; h=900; I=[i.resize((i.width*h//i.height,h)) for i in I]; o=Image.new("RGB",(sum(i.width for i in I),h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width
o.save(f"{Y}/{T}.png")
P
