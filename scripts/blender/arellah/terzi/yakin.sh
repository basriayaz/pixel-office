#!/bin/bash
# yakin.sh "outfits": dress them again, five at a time
cd "$(dirname "$0")"; printf '%s\n' $1 | xargs -P5 -I{} bash -c './giydir_n.sh {} | grep -E "rror|line [0-9]"'
