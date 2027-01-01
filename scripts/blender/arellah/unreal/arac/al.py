"""Bring her mesh and the clothes' pictures in again after an export."""
from ortak import *
print(py('''import os
D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); T=[]
for n in ("tisort_renk","tisort_normal","kot_renk","kot_normal"):
    k=unreal.AssetImportTask(); k.filename=D+"doku/"+n+".png"; k.destination_path="/Game/Arellah/Doku"; k.destination_name="T_"+n; k.automated=True; k.replace_existing=True; k.replace_existing_settings=False; k.save=False; T.append(k)
o=unreal.FbxImportUI(); o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=False; o.import_textures=False; o.skeleton=unreal.load_asset("/Game/Arellah/SK_Arellah_Skeleton")
o.skeletal_mesh_import_data.set_editor_properties({"import_morph_targets":True,"normal_import_method":unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,"convert_scene":True,"convert_scene_unit":False,"preserve_smoothing_groups":True})
k=unreal.AssetImportTask(); k.filename=D+"Arellah.fbx"; k.destination_path="/Game/Arellah"; k.destination_name="SK_Arellah"; k.automated=True; k.replace_existing=True; k.save=False; k.options=o; T.append(k)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T)
a=unreal.load_asset("/Game/Arellah/Doku/T_tisort_normal"); [str(a.get_editor_property("compression_settings")),a.get_editor_property("flip_green_channel"),len(unreal.load_asset("/Game/Arellah/SK_Arellah").materials)]
'''))
