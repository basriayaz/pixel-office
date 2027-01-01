#!/bin/bash
# vitrin.sh "1 2 3" TAG ACTION FRAME views... -> TAG.png, one row of views per outfit, laid in a grid
cd "$(dirname "$0")"; Y=~/Documents/Arellah/yapim/terzi; NS=$1; T=$2; shift 2
printf '%s\n' $NS | xargs -P4 -I{} bash -c "/Applications/Blender.app/Contents/MacOS/Blender -b $Y/kombin_{}.blend --factory-startup -P vitrin.py -- $T $* 2>&1 | grep -E 'rror|line [0-9]+, in'"
shift 2; python3 - $Y $T "$NS" ${COLS:-10} ${HH:-620} "$@" <<'P'
import sys; from PIL import Image
Y,T,ns,n,h,*v=sys.argv[1:]; n=int(n); h=int(h); I=[Image.open(f"{Y}/w_{k}_{T}_{x}.png").convert("RGB") for k in ns.split() for x in v]; I=[i.resize((i.width*h//i.height,h)) for i in I]; w=max(i.width for i in I); o=Image.new("RGB",(w*min(n,len(I)),h*((len(I)+n-1)//n)))
for k,i in enumerate(I): o.paste(i,((k%n)*w,(k//n)*h))
o.save(f"{Y}/{T}.png"); print(o.size)
P
