from al_ortak import *; import renk
print(go(renk.BAS+'''m=make("M_FonIsik","MSM_DEFAULT_LIT",None,False); L.set_base_material_usage(m,unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH,False)
w=ex(m,"WorldPosition",-900,0); a=vec(m,"Acik",(.40,.305,.245),200); d=vec(m,"Koyu",(.105,.077,.062),350)
c,ok=kod(m,"float3 p=Yer; float k=p.y<-300.0?1.0-smoothstep(60.0,620.0,length(float2(p.x*.8,p.z-190.0))):0.62*(1.0-smoothstep(60.0,700.0,length(p.xy-float2(0,-60)))); float z=smoothstep(0.0,120.0,p.z); if(p.y<-300.0) k=lerp(.42*(1.0-smoothstep(100.0,700.0,abs(p.x))),k,z); return lerp(Koyu,Acik,saturate(k));",[("Yer",w,""),("Acik",a,""),("Koyu",d,"")]); ok.append(L.connect_material_property(c,"",P.MP_EMISSIVE_COLOR))
b=ex(m,"Constant3Vector",-300,300,constant=unreal.LinearColor(.10,.078,.064,1)); L.connect_material_property(b,"",P.MP_BASE_COLOR); num(m,.75,P.MP_ROUGHNESS,"Puruz"); num(m,.12,P.MP_SPECULAR,"Parlaklik"); L.recompile_material(m)
ls=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ls.load_level("/Game/Arellah/Olustur")
for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if x.get_actor_label() in("AR_Zemin",): x.static_mesh_component.set_material(0,m)
    if x.get_actor_label()=="AR_Duvar" and isinstance(x,unreal.StaticMeshActor): x.static_mesh_component.set_material(0,m)
    if x.get_actor_label()=="AR_Duvar" and isinstance(x,unreal.RectLight): x.destroy_actor()
ls.save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True); ok''')[-300:])
