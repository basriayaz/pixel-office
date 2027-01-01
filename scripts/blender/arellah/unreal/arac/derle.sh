#!/bin/bash
# builds the project's code (the editor must be closed); shows only errors
"/Users/Shared/Epic Games/UE_5.9/Engine/Build/BatchFiles/Mac/Build.sh" ArellahOdaEditor Mac Development ~/Documents/Arellah/unreal/ArellahOda/ArellahOda.uproject -waitmutex > ~/Documents/Arellah/unreal/ArellahOda/derleme.log 2>&1; grep -E "error:|error |Result:" ~/Documents/Arellah/unreal/ArellahOda/derleme.log | sort -u | head -${1:-20} | cut -c1-330
