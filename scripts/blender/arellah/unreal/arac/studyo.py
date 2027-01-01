"""A small photo studio level with her in it: /Game/Arellah/Studyo."""
from ortak import *
SRC=r'''
ls=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ls.new_level("/Game/Arellah/Studyo",False) if not unreal.EditorAssetLibrary.does_asset_exist("/Game/Arellah/Studyo") else ls.load_level("/Game/Arellah/Studyo")
A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for x in A.get_all_level_actors():
    if x.get_actor_label().startswith("AR_"): A.destroy_actor(x)
V=unreal.Vector; R=lambda p,y,r=0: unreal.Rotator(roll=r,pitch=p,yaw=y)
def put(c,n,at,rot=None): x=A.spawn_actor_from_class(c,at,rot or R(0,0)); x.set_actor_label("AR_"+n); return x
for n,at,s in (("Zemin",V(0,0,-5),V(14,14,.1)),("Duvar",V(0,-320,300),V(14,.1,6.2))):
    p=put(unreal.StaticMeshActor,n,at); p.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube")); p.set_actor_scale3d(s)
E=unreal.EditorAssetLibrary; L=unreal.MaterialEditingLibrary; q="/Game/Arellah/Malzeme/M_Fon"
if not E.does_asset_exist(q):
    m=unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_Fon","/Game/Arellah/Malzeme",unreal.Material,unreal.MaterialFactoryNew()); v=L.create_material_expression(m,unreal.MaterialExpressionVectorParameter,-300,0); v.set_editor_property("parameter_name","Ton"); v.set_editor_property("default_value",unreal.LinearColor(.20,.21,.23,1)); L.connect_material_property(v,"",unreal.MaterialProperty.MP_BASE_COLOR); r=L.create_material_expression(m,unreal.MaterialExpressionConstant,-300,200); r.set_editor_property("r",.85); L.connect_material_property(r,"",unreal.MaterialProperty.MP_ROUGHNESS); L.recompile_material(m)
for x in A.get_all_level_actors():
    if x.get_actor_label() in("AR_Zemin","AR_Duvar"): x.static_mesh_component.set_material(0,unreal.load_asset(q))
def light(n,at,to,cd,w,h,kelvin):
    l=put(unreal.RectLight,n,at,unreal.MathLibrary.find_look_at_rotation(at,to)); c=l.rect_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_properties({"intensity_units":unreal.LightUnits.CANDELAS,"intensity":cd,"source_width":w,"source_height":h,"use_temperature":True,"temperature":kelvin,"attenuation_radius":1500})
F=V(0,0,150)
light("Ana",V(-105,240,205),F,8.5,90,90,5400); light("Dolgu",V(230,200,170),F,1.6,180,180,6200); light("Arka",V(130,-190,260),F,7,60,140,6800); light("Arka2",V(-170,-170,230),F,3.5,50,140,5200)
s=put(unreal.SkyLight,"Gok",V(0,0,400)); s.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); s.light_component.set_editor_properties({"source_type":unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,"cubemap":unreal.load_asset("/Engine/EngineResources/GrayLightTextureCube"),"intensity":.12})
pp=put(unreal.PostProcessVolume,"Goruntu",V(0,0,0)); pp.set_editor_property("unbound",True); t=pp.get_editor_property("settings")
t.set_editor_properties({"override_auto_exposure_method":True,"auto_exposure_method":unreal.AutoExposureMethod.AEM_MANUAL,"override_auto_exposure_apply_physical_camera_exposure":True,"auto_exposure_apply_physical_camera_exposure":False,"override_auto_exposure_bias":True,"auto_exposure_bias":0.0,"override_motion_blur_amount":True,"motion_blur_amount":0.0,"override_vignette_intensity":True,"vignette_intensity":.2,"override_bloom_intensity":True,"bloom_intensity":.2}); pp.set_editor_property("settings",t)
a=put(unreal.SkeletalMeshActor,"Arellah",V(0,0,0)); c=a.skeletal_mesh_component; c.set_skeletal_mesh_asset(unreal.load_asset("/Game/Arellah/SK_Arellah")); c.set_update_animation_in_editor(True); c.override_animation_data(unreal.load_asset("/Game/Arellah/Hareket/A_bekleme"),True,True,0,1)
k=put(unreal.CineCameraActor,"Kamera",V(0,400,120)); z=k.get_cine_camera_component(); z.set_editor_properties({"current_focal_length":50.0,"current_aperture":22.0}); f=z.get_editor_property("focus_settings"); f.focus_method=unreal.CameraFocusMethod.DISABLE; z.set_editor_property("focus_settings",f)
ls.editor_set_game_view(True); ls.pilot_level_actor(k); ls.set_exact_camera_view(True)
[str(c.get_socket_location("CC_Base_Head")),str(c.get_socket_location("CC_Base_L_Eye")),str(c.get_socket_location("CC_Base_L_ToeBase")),str(c.get_socket_location("CC_Base_L_Foot"))]
'''
CAM=r'''
O={x.get_actor_label():x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; c=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=="AR_Arellah"][0].skeletal_mesh_component
at=c.get_socket_location("%s") if "%s" else unreal.Vector(0,0,%f); at.z+=%f
import math
y=math.radians(%f); p=unreal.Vector(at.x+%f*math.sin(y),at.y+%f*math.cos(y),at.z+%f)
u=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); k=O['AR_Kamera']; k.set_actor_location_and_rotation(p,unreal.MathLibrary.find_look_at_rotation(p,at),False,True); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_set_viewport_realtime(True); 1
'''
def pilot(): return py('''l=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); k=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=="AR_Kamera"][0]; l.pilot_level_actor(k); l.set_exact_camera_view(True); l.editor_set_game_view(True); l.editor_set_viewport_realtime(True)
[k.get_path_name(),unreal.SystemLibrary.get_console_variable_string_value("r.DynamicGlobalIlluminationMethod")]''')
def cv(*L): return py("\n".join('unreal.SystemLibrary.execute_console_command(None,"%s")'%c for c in L))
def reset():
    """A NaN frame (seen while materials compile) sticks in the history as black: drop the history."""
    import time; cv("r.AntiAliasingMethod 0"); time.sleep(1.2); cv("r.AntiAliasingMethod 2"); time.sleep(1)
def fresh(n=45): return py("import asyncio,time\nl=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); t=time.time()\nfor i in range(%d):\n    l.editor_invalidate_viewports(); await asyncio.sleep(0.01)\nround(time.time()-t,2)"%n)
def move(n,t=None): return py("""c=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=='AR_Arellah'][0].skeletal_mesh_component
c.set_update_animation_in_editor(True); c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); a=unreal.load_asset('/Game/Arellah/Hareket/A_%s'); c.set_animation(a); t=%r
if t is None: c.play(True)
else: c.stop(); c.set_position(t,False)
[c.get_position(),str(c.get_editor_property('animation_data'))[:200]]"""%(n,t))
def live(n,t=None):
    """In the playing scene (simulate): play a motion, or hold it at t. The edit view does not refresh poses."""
    return py("""w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); c=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor)[0].skeletal_mesh_component; t=%r
c.play_animation(unreal.load_asset('/Game/Arellah/Hareket/A_%s'),True)
if t is not None: c.set_position(t,False); c.set_play_rate(0)
c.get_position()"""%(t,n))
def face(**k): return py("c=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=='AR_Arellah'][0].skeletal_mesh_component; c.clear_morph_targets()\nfor n,v in %r.items(): c.set_morph_target(n,v)"%k)
REST=dict(Mouth_Smile_L=.28,Mouth_Smile_R=.28,Cheek_Raise_L=.2,Cheek_Raise_R=.2,Eye_Squint_L=.12,Eye_Squint_R=.12,Brow_Raise_Inner_L=.08,Brow_Raise_Inner_R=.08)
def shot(path,bone="",z=95,dz=0,yaw=0,dist=430,up=0,wait=2.5):
    import time
    r=py(CAM%(bone,bone,z,dz,yaw,dist,dist,up)); 
    if '"1"' not in r: print(r[:600])
    print('fresh',fresh()); return pic(path)
if __name__=="__main__": print(py(SRC)[:1500])
