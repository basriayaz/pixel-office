#!/bin/bash
# tel.sh NAME STRANDS
cd "$(dirname "$0")"; /Applications/Blender.app/Contents/MacOS/Blender -b ~/Documents/Arellah/yapim/terzi/kombin_3.blend --factory-startup -P sac_tel.py -- $1 $2 2>&1 | grep -E "^SF|^ST [a-z]* locks|rror|line [0-9]+, in" | cut -c1-90
