#!/bin/bash
# sac_ver.sh NAME: one hairstyle out for Unreal
cd "$(dirname "$0")"; /Applications/Blender.app/Contents/MacOS/Blender -b ~/Documents/Arellah/yapim/terzi/sac_$1.blend --factory-startup -P ../unreal/export_sac.py 2>&1 | grep -E "^ES|rror|line [0-9]+, in"
