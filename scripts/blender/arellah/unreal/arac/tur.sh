#!/bin/bash
# tur.sh TOUR [W H]: the game itself runs a trial tour and leaves its pictures in Saved/Deneme
P=~/Documents/Arellah/unreal/ArellahOda; mkdir -p $P/Saved/Deneme; W=${2:-1280}; H=${3:-960}
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" $P/ArellahOda.uproject ${HARITA:-/Game/Arellah/Olustur} -game -windowed -ResX=$W -ResY=$H -nosound -NoVerifyGC -DisablePlugins=ModelContextProtocol -Deneme=$1 -Kisi=${KISI:-4} -Yuruyus=${YURUYUS:-normal} ${OLC:+"-Olc=$OLC"} -log=Deneme_$1.log -ExecCmds="t.IdleWhenNotForeground 0" > /dev/null 2>&1 &
G=$!; for i in $(seq 1 ${SURE:-200}); do kill -0 $G 2>/dev/null || break; sleep 1; done; kill $G 2>/dev/null && echo "TOO LONG, closed"
L=~/Library/Logs/ArellahOda/Deneme_$1.log; [ -f "$L" ] || { echo "no log"; exit 1; }
grep -aE "CALISAN|DENEME|Fatal|Assert|Error: " "$L" | grep -avE "LogHAL|LogStreaming" | sed "s/^\[[^]]*\]\[[^]]*\]//" | cut -c1-200 | head -${4:-20}
