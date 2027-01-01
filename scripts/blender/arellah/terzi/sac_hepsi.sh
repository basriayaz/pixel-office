#!/bin/bash
# sac_hepsi.sh "names": build, picture and export, two at a time (the Mac has no fan)
cd "$(dirname "$0")"; PAR=2 BOY=${BOY:-.50} ./sac.sh "$1" on capraz yan arka | grep -E "rror|line [0-9]"; printf '%s\n' $1 | xargs -P2 -L1 ./sac_ver.sh | cut -c1-60
