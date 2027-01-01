#!/bin/bash
# opens the employee creation screen as a game window
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" ~/Documents/Arellah/unreal/ArellahOda/ArellahOda.uproject /Game/Arellah/Olustur -game -windowed -ResX=2560 -ResY=1600 -nosound -DisablePlugins=ModelContextProtocol -ExecCmds="t.MaxFPS 30,t.IdleWhenNotForeground 1" > /dev/null 2>&1 &
disown; echo "Açılıyor, yarım dakika sürebilir. Bu pencereyi kapatabilirsin."
