"""Runs editor Python without a window and without the control port, so a game the user has open is not disturbed. from sessiz import sessiz"""
import subprocess,os,re
def sessiz(src,sure=280):
    f=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/_sessiz.py"); body="\n".join("    "+l for l in src.split("\n"))
    open(f,"w").write("import unreal,traceback\ntry:\n%s\n    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)\n    unreal.log('SESSIZ tamam')\nexcept Exception:\n    [unreal.log_error('SESSIZ '+l) for l in traceback.format_exc().split('\\n')]\n"%body)
    r=subprocess.run(["/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor",os.path.expanduser("~/Documents/Arellah/unreal/ArellahOda/ArellahOda.uproject"),"-run=pythonscript","-script="+f,"-unattended","-nullrhi","-nosplash","-stdout","-DisablePlugins=ModelContextProtocol"],capture_output=True,text=True,timeout=sure,errors="replace")
    return "\n".join(l.split("SESSIZ",1)[1] for l in r.stdout.split("\n") if "SESSIZ" in l and "Error" not in l[:0]) or [l for l in r.stdout.split("\n") if "rror" in l][-6:]
