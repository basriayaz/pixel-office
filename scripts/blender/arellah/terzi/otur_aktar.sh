#!/bin/bash
# otur_aktar.sh N: sitting shape, then the Unreal export
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; F=~/Documents/Arellah/yapim/terzi/kombin_$1.blend
$B -b $F --factory-startup -P otur.py 2>&1 | grep -E "rror|line [0-9]"; $B -b $F --factory-startup -P ../unreal/export.py -- kombin 2>&1 | grep -E "rror|line [0-9]"; echo "$1 ok"
