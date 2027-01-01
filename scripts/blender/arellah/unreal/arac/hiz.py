"""Frames a second in the playing scene: python3 hiz.py"""
from al_ortak import go; from studyo import cv; from podyum import SIM,END; import time
cv("t.IdleWhenNotForeground 0","t.MaxFPS 0"); go(SIM); time.sleep(4)
print(go('''import asyncio,time
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); a=unreal.SystemLibrary.get_frame_count(); t=time.time(); await asyncio.sleep(6); b=unreal.SystemLibrary.get_frame_count(); [round((b-a)/(time.time()-t),1),len(unreal.GameplayStatics.get_all_actors_of_class(w,unreal.GroomActor))]''')); go(END); cv("t.IdleWhenNotForeground 1","t.MaxFPS 30")
