"""Real-strand hair in Unreal. python3 tel_unreal.py kur | al NAME..."""
from al_ortak import *; import sys; from sac_unreal import RENK
AL='''import os
WIDTH=.0165
n="%s"; o=unreal.GroomImportOptions(); c=o.get_editor_property("conversion_settings"); c.set_editor_property("rotation",unreal.Vector(%s,0,0)); c.set_editor_property("scale",unreal.Vector(%s)); o.set_editor_property("conversion_settings",c)
k=unreal.AssetImportTask(); k.filename=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/Tel_"+n+".abc"); k.destination_path="/Game/Arellah/Tel"; k.destination_name="G_"+n; k.automated=True; k.replace_existing=True; k.save=False; k.options=o; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([k])
a=unreal.load_asset("/Game/Arellah/Tel/G_"+n); R=a.get_editor_property("hair_groups_rendering")
for q in range(len(R)):
    x=R[q]; g=x.get_editor_property("geometry_settings"); g.set_editor_properties({"hair_width_override":True,"hair_width":WIDTH,"hair_root_scale":1.0,"hair_tip_scale":.45}); x.set_editor_property("geometry_settings",g); R[q]=x
a.set_editor_property("hair_groups_rendering",R); I_=a.get_editor_property("hair_groups_physics")
for q in range(len(I_)):
    x=I_[q]; v=x.get_editor_property("solver_settings"); v.set_editor_property("enable_simulation",False); x.set_editor_property("solver_settings",v); I_[q]=x
a.set_editor_property("hair_groups_physics",I_); a.set_editor_property("lod_mode",unreal.GroomLODMode.MANUAL); E=unreal.EditorAssetLibrary; p="/Game/Arellah/Tel/B_"+n
if E.does_asset_exist(p): E.delete_asset(p)
b=unreal.GroomLibrary.create_new_groom_binding_asset_with_path(p,a,unreal.load_asset("/Game/Arellah/Sac/SK_Sac_dip"),100,None,0); [n,str(b)[-30:],a.get_editor_property("hair_groups_rendering")[0].export_text()[40:200],str(a.get_editor_property("lod_mode"))]'''
if __name__=="__main__":
    a=sys.argv[1:]
    if a[0]=="al": [print(go(AL%(n,"90","1,-1,1"))[-700:],flush=True) for n in a[1:]]
KUR=malzeme.SRC[:malzeme.SRC.index("if not E.does_asset_exist")]+'''m=make("M_Tel","MSM_HAIR"); 
for u in(unreal.MaterialUsage.MATUSAGE_HAIR_STRANDS,): L.set_base_material_usage(m,u,True)
h=ex(m,"HairAttributes",-1300,0); outs=[str(x) for x in L.get_material_expression_output_names(h)] if hasattr(L,"get_material_expression_output_names") else []
def lerp(a,b,src,out,y):
    e=ex(m,"LinearInterpolate",-900,y,const_a=a,const_b=b); L.connect_material_expressions(h,out,e,"Alpha"); return e
S=lerp(.55,1.45,h,"Seed",0); U=lerp(.78,1.22,h,"U",200); t=ex(m,"VectorParameter",-900,400,parameter_name="Ton",default_value=unreal.LinearColor(.1,.05,.03,1)); a=ex(m,"Multiply",-600,100); L.connect_material_expressions(S,"",a,"A"); L.connect_material_expressions(U,"",a,"B"); b=ex(m,"Multiply",-400,200); ok=[L.connect_material_expressions(a,"",b,"A"),L.connect_material_expressions(t,"",b,"B"),L.connect_material_property(b,"",P.MP_BASE_COLOR)]
r=lerp(.30,.46,h,"Seed",600); ok.append(L.connect_material_property(r,"",P.MP_ROUGHNESS)); num(m,.5,P.MP_SPECULAR,"Parlaklik"); num(m,1.0,P.MP_METALLIC,"Sacilma"); L.recompile_material(m); out=[]
R=%s
for k,c in R.items():
    n="MI_Tel_"+k; p="/Game/Arellah/Malzeme/"+n; i=unreal.load_asset(p) if E.does_asset_exist(p) else AT.create_asset(n,"/Game/Arellah/Malzeme",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(i,m); L.set_material_instance_vector_parameter_value(i,"Ton",unreal.LinearColor(*c,1)); L.update_material_instance(i); out.append(n)
[outs,ok,out]'''
TEL='''A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); O={x.get_actor_label():x for x in A.get_all_level_actors()}; b=O["AR_Arellah"]; L=lambda n:unreal.load_asset("/Game/Arellah/Malzeme/"+n)
if "AR_Tel" in O: A.destroy_actor(O["AR_Tel"])
d=O.get("AR_Sac")
if not d: d=A.spawn_actor_from_class(unreal.SkeletalMeshActor,b.get_actor_location()); d.set_actor_label("AR_Sac")
d.set_actor_location_and_rotation(b.get_actor_location(),b.get_actor_rotation(),False,True); k=d.skeletal_mesh_component; k.set_skeletal_mesh_asset(unreal.load_asset("/Game/Arellah/Sac/SK_Sac_dip")); k.override_animation_data(unreal.load_asset("/Game/Arellah/Hareket/A_bekleme"),True,True,0,1); k.set_material(0,L("MI_SacDip_%(r)s"))
s=A.spawn_actor_from_class(unreal.GroomActor,b.get_actor_location()); s.set_actor_label("AR_Tel"); c=s.get_component_by_class(unreal.GroomComponent); K=unreal.AttachmentRule; s.attach_to_component(k,"",K.SNAP_TO_TARGET,K.SNAP_TO_TARGET,K.KEEP_WORLD,False); c.set_groom_asset(unreal.load_asset("/Game/Arellah/Tel/G_%(n)s")); c.set_binding_asset(unreal.load_asset("/Game/Arellah/Tel/B_%(n)s")); c.set_material(0,L("MI_Tel_%(r)s")); c.set_physics_asset(unreal.load_asset("/Game/Arellah/SK_Plaza_06_PhysicsAsset"))
z=c.get_editor_property("simulation_settings"); y=z.get_editor_property("simulation_setup"); y.set_editor_properties({"local_bone":"CC_Base_Spine02","local_simulation":True,"linear_velocity_scale":.6,"angular_velocity_scale":.6}); z.set_editor_property("simulation_setup",y); c.set_editor_property("simulation_settings",z)
q=b.skeletal_mesh_component
for i,x in enumerate(q.get_skeletal_mesh_asset().materials):
    n=str(x.material_slot_name)
    if n.startswith(("Hair_Transparency","Scalp_Transparency")): q.set_material(i,L("M_Gorunmez"))
    elif n=="Female_Angled_Transparency": q.set_material(i,L("MI_Kas_%(r)s"))
    elif n=="Female_Angled_Base_Transparency": q.set_material(i,L("MI_KasTaban_%(r)s"))
    else: q.set_material(i,x.material_interface)
1'''
def tak(n,r="kestane"): return go(TEL%dict(n=n,r=r))
if __name__=="__main__" and sys.argv[1]=="kur": print(go(KUR%repr(RENK)))
if __name__=="__main__" and sys.argv[1]=="tak": print(tak(*sys.argv[2:]))
FIZIK='''n="%s"; stiff,rad=%s
a=unreal.load_asset("/Game/Arellah/Tel/G_"+n); T=a.get_editor_property("hair_groups_interpolation"); t=T[0]; s=t.get_editor_property("interpolation_settings"); s.set_editor_properties({"guide_type":unreal.GroomGuideType.GENERATED,"hair_to_guide_density":.022}); t.set_editor_property("interpolation_settings",s); T[0]=t; a.set_editor_property("hair_groups_interpolation",T)
I=a.get_editor_property("hair_groups_physics"); x=I[0]; v=x.get_editor_property("solver_settings"); v.set_editor_properties({"enable_simulation":True,"sub_steps":6,"iteration_count":6,"gravity_preloading":.9}); x.set_editor_property("solver_settings",v); m=x.get_editor_property("material_constraints"); b=m.get_editor_property("bend_constraint"); b.set_editor_properties({"bend_stiffness":stiff,"bend_damping":.05}); m.set_editor_property("bend_constraint",b); c=m.get_editor_property("collision_constraint"); c.set_editor_properties({"collision_radius":max(rad,.01),"solve_collision":rad>0,"project_collision":rad>0}); m.set_editor_property("collision_constraint",c); x.set_editor_property("material_constraints",m); f=x.get_editor_property("external_forces"); f.set_editor_property("air_drag",.55); x.set_editor_property("external_forces",f); I[0]=x; a.set_editor_property("hair_groups_physics",I)
E=unreal.EditorAssetLibrary; E.save_loaded_asset(a,False); U=unreal.EditorLoadingAndSavingUtils; r=U.reload_packages([a.get_outermost()],unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE); a=unreal.load_asset("/Game/Arellah/Tel/G_"+n); p="/Game/Arellah/Tel/B_"+n
if E.does_asset_exist(p): E.delete_asset(p)
b=unreal.GroomLibrary.create_new_groom_binding_asset_with_path(p,a,unreal.load_asset("/Game/Arellah/Sac/SK_Sac_dip"),100,None,0); i=a.get_editor_property("hair_groups_info")[0]; [n,i.get_editor_property("num_curves"),i.get_editor_property("num_guides"),str(b)[-28:]]'''
SERT=dict(uzunduz=(.16,.5),dalgali=(.22,.5),yarimtoplu=(.20,.5),perdekahkul=(.18,.5),lob=(.16,.08),kutkisa=(.30,0),kivircik=(.45,.4),yuksekat=(.22,.4),alcakat=(.30,0))   # firmness, distance kept from the body
if __name__=="__main__" and sys.argv[1]=="fizik": [print(go(FIZIK%(n,repr(SERT.get(n,(.10,.4)))))[-300:],flush=True) for n in sys.argv[2:]]
KADEME='''n="%s"; a=unreal.load_asset("/Game/Arellah/Tel/G_"+n); T=a.get_editor_property("hair_groups_lod"); g=T[0]; L=[]
for cd,vd,th,ss in ((1.,1.,1.,1.),(.45,.8,1.55,.5),(.17,.6,2.5,.2),(.07,.45,3.9,.05)):   # fewer hairs, each a little thicker, further away
    s=unreal.HairLODSettings(); s.set_editor_properties({"curve_decimation":cd,"vertex_decimation":vd,"thickness_scale":th,"screen_size":ss,"visible":True}); L.append(s)
g.set_editor_property("lo_ds",L); T[0]=g; a.set_editor_property("hair_groups_lod",T); unreal.EditorAssetLibrary.save_loaded_asset(a,False); [n,len(a.get_editor_property("hair_groups_lod")[0].get_editor_property("lo_ds")),str(a.get_editor_property("lod_mode"))[-20:]]'''
if __name__=="__main__" and sys.argv[1]=="kademe": [print(go(KADEME%n)[-260:],flush=True) for n in sys.argv[2:]]
BAG='''n="%s"; a=unreal.load_asset("/Game/Arellah/Tel/G_"+n); E=unreal.EditorAssetLibrary; p="/Game/Arellah/Tel/B_"+n
if E.does_asset_exist(p): E.delete_asset(p)
b=unreal.GroomLibrary.create_new_groom_binding_asset_with_path(p,a,unreal.load_asset("/Game/Arellah/Sac/SK_Sac_dip"),100,None,0); E.save_loaded_asset(b); [n,str(b)[-22:]]'''
if __name__=="__main__" and sys.argv[1]=="bag": [print(go(BAG%n)[-90:],flush=True) for n in sys.argv[2:]]
