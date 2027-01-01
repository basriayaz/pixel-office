#!/bin/bash
editor(){ pgrep -fl "UnrealEditor.*ArellahOda" | grep -v -- " -game" | cut -d" " -f1 | grep .; }   # the game the user plays is never touched
# Opens the project in Unreal (once) and waits up to ~50 s for the control port and the editor to be ready.
editor >/dev/null || { for i in $(seq 1 30); do netstat -an | grep -q "127.0.0.1.8000 " || break; sleep 2; done; }   # the port rests for half a minute after closing
editor >/dev/null || open -n "/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app" --args ~/Documents/Arellah/unreal/ArellahOda/ArellahOda.uproject
cd "$(dirname "$0")"; for i in $(seq 1 16); do sleep 3; O=$(python3 ue.py call list_toolsets 2>/dev/null | head -c 60); case "$O" in ""|"Not run"*) ;; *) echo ready; exit 0;; esac; done; echo "still loading"
