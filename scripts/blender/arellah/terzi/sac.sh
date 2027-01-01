#!/bin/bash
# sac.sh "names" views... -> sac.png, one row per hairstyle
cd "$(dirname "$0")"; Y=~/Documents/Arellah/yapim/terzi; NS=$1; shift
printf '%s\n' $NS | xargs -P${PAR:-3} -I{} bash -c "/Applications/Blender.app/Contents/MacOS/Blender -b $Y/kombin_\${K:-3}.blend --factory-startup -P sac.py -- {} $* 2>&1 | grep -E '^SA|rror|line [0-9]+, in'"
python3 - $Y "$NS" "$@" <<'P'
import sys; from PIL import Image
Y,ns,*v=sys.argv[1:]; ns=ns.split(); o=Image.new("RGB",(400*len(v),492*len(ns)))
for r,n in enumerate(ns):
    for c,x in enumerate(v): o.paste(Image.open(f"{Y}/c_{n}_{x}.png").convert("RGB").resize((400,492)),(c*400,r*492))
o.save(f"{Y}/sac.png")
P
