"""Her materials in Unreal, built from aktarim/malzeme.json. Run again to rebuild."""
from ortak import *
SRC = r'''
import json, os
L=unreal.MaterialEditingLibrary; E=unreal.EditorAssetLibrary; P=unreal.MaterialProperty; AT=unreal.AssetToolsHelpers.get_asset_tools()
J=json.load(open(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/malzeme.json")))
def tex(n): return unreal.load_asset("/Game/Arellah/Doku/T_"+n)
def make(name,shading,blend=None,two=False):
    p="/Game/Arellah/Malzeme/"+name
    m=unreal.load_asset(p) if E.does_asset_exist(p) else AT.create_asset(name,"/Game/Arellah/Malzeme",unreal.Material,unreal.MaterialFactoryNew())
    L.delete_all_material_expressions(m); m.set_editor_property("shading_model",getattr(unreal.MaterialShadingModel,shading)); m.set_editor_property("blend_mode",blend or unreal.BlendMode.BLEND_OPAQUE); m.set_editor_property("two_sided",two)
    for u in (unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH,unreal.MaterialUsage.MATUSAGE_MORPH_TARGETS): L.set_base_material_usage(m,u,True)
    return m
def ex(m,c,x=-600,y=0,**k):
    e=L.create_material_expression(m,getattr(unreal,"MaterialExpression"+c),x,y)
    for a,b in k.items(): e.set_editor_property(a,b)
    return e
def num(m,v,prop,name): e=ex(m,"ScalarParameter",-300,len(name)*40,parameter_name=name,default_value=v); L.connect_material_property(e,"",prop); return e
def pict(m,n,kind,y=0): return ex(m,"TextureSampleParameter2D",-900,y,parameter_name=kind,texture=tex(n),sampler_type={"renk":unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,"normal":unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,"alfa":unreal.MaterialSamplerType.SAMPLERTYPE_MASKS}[kind])
def tint(m,src,c,prop=P.MP_BASE_COLOR,out="RGB"):
    v=ex(m,"VectorParameter",-700,-200,parameter_name="Ton",default_value=unreal.LinearColor(*c,1)); u=ex(m,"Multiply",-400,-100); L.connect_material_expressions(src,out,u,"A"); L.connect_material_expressions(v,"",u,"B"); L.connect_material_property(u,"",prop); return u
def cut(m,n,ch,gain):
    a=pict(m,n,"alfa",400) if ch=="Color" else pict(m,n,"renk",400)
    g=ex(m,"ScalarParameter",-700,600,parameter_name="Doluluk",default_value=gain); u=ex(m,"Multiply",-500,450); L.connect_material_expressions(a,"R" if ch=="Color" else "A",u,"A"); L.connect_material_expressions(g,"",u,"B")
    s=ex(m,"Saturate",-380,450); L.connect_material_expressions(u,"",s,""); f=ex(m,"MaterialFunctionCall",-250,450); f.set_material_function(unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA")); L.connect_material_expressions(s,"",f,"Alpha Threshold"); L.connect_material_property(f,"Result",P.MP_OPACITY_MASK)
    m.set_editor_property("opacity_mask_clip_value",.3333)
if not E.does_asset_exist("/Game/Arellah/Malzeme/SSP_Ten"):
    AT.create_asset("SSP_Ten","/Game/Arellah/Malzeme",unreal.SubsurfaceProfile,unreal.SubsurfaceProfileFactory())
ssp=unreal.load_asset("/Game/Arellah/Malzeme/SSP_Ten"); s=ssp.get_editor_property("settings")
s.set_editor_properties({"enable_burley":True,"surface_albedo":unreal.LinearColor(.91,.60,.48,1),"mean_free_path_color":unreal.LinearColor(1,.38,.24,1),"mean_free_path_distance":.55,"world_unit_scale":.1,"roughness0":.8,"roughness1":1.25,"lobe_mix":.85}); ssp.set_editor_property("settings",s)
MASK=unreal.BlendMode.BLEND_MASKED; made={}
for name,d in J.items():
    slot=name.replace(".","_"); q="M_"+slot
    if name.startswith(("Std_Skin","Std_Nails","Std_Tongue")):
        m=make(q,"MSM_SUBSURFACE_PROFILE"); m.set_editor_property("subsurface_profile",ssp); c=pict(m,d["renk"],"renk"); tint(m,c,(1,1,1)); L.connect_material_property(pict(m,d["normal"],"normal",250),"RGB",P.MP_NORMAL); num(m,.30 if "Tongue" in name else .46,P.MP_ROUGHNESS,"Puruz"); num(m,.40,P.MP_SPECULAR,"Parlaklik"); num(m,1.0,P.MP_OPACITY,"Isik_gecirme")
    elif name.startswith(("Hair","Female_Angled","Scalp","Std_Eyelash")):
        hair=name.startswith(("Hair","Female_Angled_T")); m=make(q,"MSM_HAIR" if hair else "MSM_DEFAULT_LIT",MASK,True); c=pict(m,d["renk"],"renk"); tint(m,c,(1.6,1.34,1.14) if name.startswith("Hair") else (1.2,1.1,.95) if name.startswith("Scalp") else (1,1,1)); cut(m,d["alfa"],d["alfa_kanal"],1.25 if hair else 1.0); num(m,.42 if hair else .8,P.MP_ROUGHNESS,"Puruz"); num(m,.35 if hair else .1,P.MP_SPECULAR,"Parlaklik")
        if hair: num(m,.35,P.MP_METALLIC,"Sacilma")
    elif name.startswith(("Std_Eye","Std_Cornea")):
        m=make(q,"MSM_DEFAULT_LIT"); c=pict(m,d["renk"],"renk"); tint(m,c,(1,1,1)); L.connect_material_property(pict(m,d["normal"],"normal",250),"RGB",P.MP_NORMAL); num(m,.04,P.MP_ROUGHNESS,"Puruz"); num(m,.9,P.MP_SPECULAR,"Parlaklik")
    elif name in("Teeth","Mouth"):
        m=make(q,"MSM_DEFAULT_LIT"); c=pict(m,d["renk"],"renk"); tint(m,c,(.80,.74,.66) if name=="Teeth" else (.85,.75,.75)); num(m,.28,P.MP_ROUGHNESS,"Puruz"); num(m,.45,P.MP_SPECULAR,"Parlaklik")
    elif "renk" in d:
        m=make(q,"MSM_DEFAULT_LIT",None,True); c=pict(m,d["renk"],"renk"); tint(m,c,(1,1,1)); L.connect_material_property(pict(m,d["normal"],"normal",250),"RGB",P.MP_NORMAL); num(m,d["puruz"],P.MP_ROUGHNESS,"Puruz"); num(m,.25,P.MP_SPECULAR,"Parlaklik")
    else:
        m=make(q,"MSM_DEFAULT_LIT",None,True); v=ex(m,"VectorParameter",parameter_name="Ton",default_value=unreal.LinearColor(*d["renk_deger"])); L.connect_material_property(v,"",P.MP_BASE_COLOR); num(m,d["puruz"],P.MP_ROUGHNESS,"Puruz"); num(m,.4,P.MP_SPECULAR,"Parlaklik")
    L.recompile_material(m); made[slot]=m
k=unreal.load_asset("/Game/Arellah/SK_Arellah"); A=[]
for x in k.materials:
    x.material_interface=made.get(str(x.material_slot_name)); A.append(x)
k.set_editor_property("materials",A)
[len(made),[str(x.material_slot_name) for x in k.materials if not x.material_interface]]
'''
if __name__ == "__main__": print(py(SRC))
