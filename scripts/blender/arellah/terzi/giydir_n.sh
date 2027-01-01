#!/bin/bash
# giydir_n.sh N TAG views...: dress outfit N and render
cd "$(dirname "$0")"; N=$1; shift; /Applications/Blender.app/Contents/MacOS/Blender -b ~/Documents/Arellah/Arellah.blend --factory-startup -P dolap.py -- $N 2>&1 | grep -E "GI (hidden|done)|rror|line"; [ -n "$1" ] && SRC=kombin_$N ACT="${ACT:-AR_bekleme 30}" ./goster2.sh "$@"
