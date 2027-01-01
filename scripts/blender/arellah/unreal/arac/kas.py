"""Brows, scalp and shine in the hair's colour. python3 kas.py"""
from al_ortak import *; from sac_unreal import RENK
import malzeme
K=malzeme.SRC[:malzeme.SRC.index("if not E.does_asset_exist")]+'''MASK=unreal.BlendMode.BLEND_MASKED; R=%s; out=[]
m=make("M_KasTaban","MSM_DEFAULT_LIT",MASK,True); v=ex(m,"VectorParameter",-700,-200,parameter_name="Ton",default_value=unreal.LinearColor(.05,.03,.02,1)); L.connect_material_property(v,"",P.MP_BASE_COLOR); cut(m,"Female_Angled_Base_Transparency_Diffuse_001","Alpha",.8); num(m,.7,P.MP_ROUGHNESS,"Puruz"); num(m,.15,P.MP_SPECULAR,"Parlaklik"); L.recompile_material(m)
d=make("M_SacDip","MSM_DEFAULT_LIT",MASK,True); v=ex(d,"VectorParameter",-700,-200,parameter_name="Ton",default_value=unreal.LinearColor(.05,.03,.02,1)); L.connect_material_property(v,"",P.MP_BASE_COLOR); cut(d,"Scalp_Transparency_Opacity","Color",.62); num(d,.8,P.MP_ROUGHNESS,"Puruz"); num(d,.1,P.MP_SPECULAR,"Parlaklik"); L.recompile_material(d)
def inst(n,parent,col,**s):
    p="/Game/Arellah/Malzeme/"+n; i=unreal.load_asset(p) if E.does_asset_exist(p) else AT.create_asset(n,"/Game/Arellah/Malzeme",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(i,parent); L.set_material_instance_vector_parameter_value(i,"Ton",unreal.LinearColor(*col,1)); [L.set_material_instance_scalar_parameter_value(i,k,v) for k,v in s.items()]; L.update_material_instance(i); out.append(n)
SKIN=(.52,.31,.22); br=unreal.load_asset("/Game/Arellah/Malzeme/M_Female_Angled_Transparency"); t=unreal.load_asset("/Game/Arellah/Malzeme/M_Tel")
for k,c in R.items():
    g=sum(c)/3; f=min(1,g/.45); dark=[q*(1-.52*f) for q in c]     # brows a little darker than light hair
    inst("MI_KasTaban_"+k,m,dark); inst("MI_Kas_"+k,br,dark); w=.12+.33*f; inst("MI_SacDip_"+k,d,[.8*q*(1-w)+s*w for q,s in zip(c,SKIN)]); inst("MI_Tel_"+k,t,c,Parlaklik=.5-.24*f)
out[-4:]'''
if __name__=="__main__": print(go(K%repr(RENK))[-300:])
