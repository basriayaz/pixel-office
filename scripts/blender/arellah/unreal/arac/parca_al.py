"""Her wardrobe in Unreal as separate pieces. python3 parca_al.py maske | al NAME... | ten | renk"""
from al_ortak import *; import sys,glob
D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/parca/"); ALL=[os.path.basename(f)[2:-4] for f in sorted(glob.glob(D+"P_*.fbx"))]
MASKE='''import os,glob
D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/parca/"); T=[]
for f in glob.glob(D+"M_*.png"):
    k=unreal.AssetImportTask(); k.filename=f; k.destination_path="/Game/Arellah/Maske"; k.destination_name="T_"+os.path.basename(f)[:-4]; k.automated=True; k.replace_existing=True; k.save=False; T.append(k)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T); n=0
for f in glob.glob(D+"M_*.png"):
    a=unreal.load_asset("/Game/Arellah/Maske/T_"+os.path.basename(f)[:-4]); a.set_editor_properties({"srgb":False,"compression_settings":unreal.TextureCompressionSettings.TC_MASKS,"never_stream":True}); n+=1
n'''
AL='''import os,json
n="%s"; D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/parca/"); o=unreal.FbxImportUI(); o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=False; o.import_textures=False; o.create_physics_asset=False; o.skeleton=unreal.load_asset("/Game/Arellah/SK_Arellah_Skeleton")
o.skeletal_mesh_import_data.set_editor_properties({"import_morph_targets":True,"normal_import_method":unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,"convert_scene":True,"convert_scene_unit":False,"preserve_smoothing_groups":True})
k=unreal.AssetImportTask(); k.filename=D+"P_"+n+".fbx"; k.destination_path="/Game/Arellah/Parca"; k.destination_name="SK_P_"+n; k.automated=True; k.replace_existing=True; k.save=False; k.options=o; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([k])
m=unreal.load_asset("/Game/Arellah/Parca/SK_P_"+n); A=[]; miss=[]
for x in m.materials:
    q="/Game/Arellah/Malzeme/M_"+str(x.material_slot_name)
    if unreal.EditorAssetLibrary.does_asset_exist(q): x.material_interface=unreal.load_asset(q)
    else: miss.append(str(x.material_slot_name))
    A.append(x)
m.set_editor_property("materials",A); [n,[str(x.material_slot_name) for x in m.materials],"MISSING",miss,m.get_all_morph_target_names()[:4],len(m.get_all_morph_target_names())]'''
if __name__=="__main__":
    a=sys.argv[1:]
    if a[0]=="maske": print(go(MASKE)[-200:])
    if a[0]=="al": [print(go(AL%n)[-420:],flush=True) for n in(a[1:] or ALL)]
