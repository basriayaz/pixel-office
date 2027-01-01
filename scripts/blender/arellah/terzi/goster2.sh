#!/bin/bash
# goster2.sh TAG view... -> TAG.png: Arellah in the new clothes
Y=~/Documents/Arellah/yapim/terzi; T=$1; shift; cd "$(dirname "$0")"
for v in "$@"; do /Applications/Blender.app/Contents/MacOS/Blender -b $Y/${SRC:-giydir}.blend --factory-startup -P bak2.py -- $Y/${T}_ $v $ACT > $Y/v_$v.log 2>&1 & done; wait
python3 - $Y $T "$@" <<'P'
import sys; from PIL import Image
Y,T,*v=sys.argv[1:]; I=[Image.open(f"{Y}/{T}_{x}.png").convert("RGB") for x in v]; h=900; I=[i.resize((i.width*h//i.height,h)) for i in I]; o=Image.new("RGB",(sum(i.width for i in I),h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width
o.save(f"{Y}/{T}.png")
P
