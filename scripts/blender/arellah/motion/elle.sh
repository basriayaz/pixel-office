#!/bin/zsh
# elle.sh "name name" "name" ...: builds groups of hand-made motions side by side and makes one contact sheet
cd "${0:a:h}"; B=/Applications/Blender.app/Contents/MacOS/Blender; K=~/Documents/Arellah/yapim/terzi/kombin_3.blend; Y=~/Documents/Arellah/yapim/hareket; L=${TMPDIR:-/tmp}
for g in "$@"; do (d=${g%% *}; $B -b $K --factory-startup -P elle.py -- ${=g} ver > $L/e_$d.log 2>&1; grep -E "^EL|^KO wr|rror|line [0-9]+, in" $L/e_$d.log; $B -b $K --factory-startup -P bak_hareket.py -- hareket_elle_$d.blend $Y/e_$d.png ${=g} 2>&1 | grep -E "rror|line [0-9]") & done; wait
python3 birlestir.py $Y/e.png ${=*}
