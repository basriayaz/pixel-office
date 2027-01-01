#!/bin/bash
# closes my Unreal window (save first)
P=$(pgrep -fl "UnrealEditor.*ArellahOda" | grep -v -- " -game" | cut -d" " -f1 | head -1); [ -z "$P" ] && exit; kill $P; for i in $(seq 1 12); do kill -0 $P 2>/dev/null || exit; sleep 1.5; done; kill -9 $P
