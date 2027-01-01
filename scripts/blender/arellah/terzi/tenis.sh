#!/bin/bash
# tenis.sh TAG view...: dress her in the second outfit and render
cd "$(dirname "$0")"; /Applications/Blender.app/Contents/MacOS/Blender -b ~/Documents/Arellah/Arellah.blend --factory-startup -P tenis.py 2>&1 | grep -E "^GI|Error|rror|line"; [ -n "$1" ] && SRC=tenis ACT="${ACT:-AR_bekleme 30}" ./goster2.sh "$@"
