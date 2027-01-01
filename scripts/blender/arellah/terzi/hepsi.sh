#!/bin/bash
# hepsi.sh: every garment sewn finely, four at a time
cd "$(dirname "$0")"; printf '%s\n' gomlek ${@:-kalem p_dar p_bol p_duz askili tekkol bogazli yirtmacli sirt gogus yelek ceket aline} | xargs -P4 -I{} bash -c '/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P kalip.py -- {} 12 2>&1 | grep -E "KA done|rror|line [0-9]+, in"'
