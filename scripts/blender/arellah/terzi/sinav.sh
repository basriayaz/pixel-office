#!/bin/bash
# sinav.sh: the tennis outfit in the five motions -> sinav.png
cd "$(dirname "$0")"; Y=~/Documents/Arellah/yapim/terzi
for a in AR_oturma AR_konusma AR_yazma AR_yuruyus; do /Applications/Blender.app/Contents/MacOS/Blender -b $Y/tenis.blend --factory-startup -P hareket.py -- $a 2>&1 | grep -E "Error|rror" & done; wait
cd $Y; python3 - <<'P'
from PIL import Image
o=Image.new("RGB",(2400,1000))
for r,a in enumerate(("oturma","yazma","yuruyus","konusma")):
    for i in range(4): o.paste(Image.open(f"t_AR_{a}_{i}.png").convert("RGB").crop((50,110,410,710)).resize((300,500)),((r%2)*1200+i*300,(r//2)*500))
o.save("sinav.png")
P
