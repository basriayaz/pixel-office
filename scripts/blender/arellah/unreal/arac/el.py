"""Bring one motion in again: python3 el.py oturma"""
import sys; from ortak import *
print(py('''import os
n=%r; o=unreal.FbxImportUI(); o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION; o.import_mesh=False; o.import_animations=True; o.import_materials=False; o.import_textures=False; o.skeleton=unreal.load_asset("/Game/Arellah/SK_Arellah_Skeleton"); o.anim_sequence_import_data.set_editor_properties({"convert_scene":True,"convert_scene_unit":False})
k=unreal.AssetImportTask(); k.filename=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/A_"+n+".fbx"); k.destination_path="/Game/Arellah/Hareket"; k.destination_name="A_"+n; k.automated=True; k.replace_existing=True; k.save=False; k.options=o
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([k]); a=unreal.load_asset("/Game/Arellah/Hareket/A_"+n); [a.get_play_length(),[str(m.material_slot_name) for m in unreal.load_asset("/Game/Arellah/SK_Arellah").materials],[str(m.material_interface.get_name()) if m.material_interface else None for m in unreal.load_asset("/Game/Arellah/SK_Arellah").materials]]
'''%sys.argv[1]))
