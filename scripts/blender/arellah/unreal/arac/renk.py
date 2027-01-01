"""Colours that can be chosen: fabrics, skin (with the hiding masks), eyes, lips. python3 renk.py kumas | ten | goz"""
from al_ortak import *; import sys,glob; from PIL import Image,ImageStat
D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); lin=lambda v:(lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(v/255)
BAS=malzeme.SRC[:malzeme.SRC.index("if not E.does_asset_exist")]+'''
def eski(m):
    """what feeds the base colour now, taken out"""
    n=L.get_material_property_input_node(m,P.MP_BASE_COLOR)
    if not n: return
    todo=[n]; seen=[]
    while todo:
        x=todo.pop(); seen.append(x); todo+=[i for i in L.get_inputs_for_material_expression(m,x) if i and i not in seen]
    for x in seen: L.delete_material_expression(m,x)
def kod(m,code,ins,y=-300,typ=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
    c=ex(m,"Custom",-350,y); c.set_editor_property("code",code); c.set_editor_property("output_type",typ); A=[]
    for n,_,_ in ins: i=unreal.CustomInput(); i.set_editor_property("input_name",n); A.append(i)
    c.set_editor_property("inputs",A); ok=[L.connect_material_expressions(e,o,c,n) for n,e,o in ins]; return c,ok
def vec(m,n,c,y): return ex(m,"VectorParameter",-800,y,parameter_name=n,default_value=unreal.LinearColor(*c,1))
def sca(m,n,v,y): return ex(m,"ScalarParameter",-800,y,parameter_name=n,default_value=v)
'''
KUMAS=BAS+'''out=[]
for name,(t,mean,det,esik,cut_) in %r.items():
    m=unreal.load_asset("/Game/Arellah/Malzeme/M_"+name); eski(m); s=pict(m,t,"renk",-500)
    c,ok=kod(m,"float3 r=Renk/max(Ort,0.0015); float l=lerp(1.0,clamp(dot(r,float3(.33,.34,.33)),0.0,2.2),Doku); float3 c=Ton*l; float d=saturate((distance(Renk,Ort)-Esik)*14.0); return lerp(c,Renk,d);",[("Renk",s,"RGB"),("Ort",vec(m,"Ort",mean,-300),""),("Ton",vec(m,"Ton",mean,-150),""),("Doku",sca(m,"Doku",det,0),""),("Esik",sca(m,"Esik",esik,60),"")])
    ok.append(L.connect_material_property(c,"",P.MP_BASE_COLOR))
    if cut_:
        m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); q=ex(m,"PreSkinnedPosition",-1000,900); z=ex(m,"VertexInterpolator",-800,900); L.connect_material_expressions(q,"",z,""); k,o2=kod(m,"return Yer.z<UstSinir?1.0:0.0;",[("Yer",z,""),("UstSinir",sca(m,"UstSinir",1000.0,960),"")],900,unreal.CustomMaterialOutputType.CMOT_FLOAT1); ok+=o2+[L.connect_material_property(k,"",P.MP_OPACITY_MASK)]
    L.recompile_material(m); out.append([name,all(ok)])
out'''
TEN=BAS+'''AT.import_asset_tasks([]); W="/Game/Arellah/Maske/T_M_bos"; out=[]
if not E.does_asset_exist(W): k=unreal.AssetImportTask(); k.filename=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/parca/bos.png"); k.destination_path="/Game/Arellah/Maske"; k.destination_name="T_M_bos"; k.automated=True; k.save=False; AT.import_asset_tasks([k])
w=unreal.load_asset(W); w.set_editor_properties({"srgb":False,"compression_settings":unreal.TextureCompressionSettings.TC_MASKS,"never_stream":True})
for q in("Head","Body","Arm","Leg","Nails"):
    n="Std_Nails" if q=="Nails" else "Std_Skin_"+q; m=unreal.load_asset("/Game/Arellah/Malzeme/M_"+n); eski(m); s=pict(m,n+"_Diffuse","renk",-500); uv=ex(m,"TextureCoordinate",-1100,-700)
    code="float3 c=Renk*Ton;"
    ins=[("Renk",s,"RGB"),("Ton",vec(m,"Ton",(1,1,1),-300),"")]
    if q=="Head": code+=" float2 p=(UV-float2(.5,.513))/float2(.058,.030); float e=1.0-smoothstep(.75,1.05,length(p)); float k=saturate((Renk.r-Renk.g*1.9)*6.0)*e; float l=dot(Renk,float3(.4,.3,.3))/0.33; c=lerp(c,Dudak*l,k*DudakGuc);"; ins+=[("UV",uv,""),("Dudak",vec(m,"Dudak",(.62,.12,.13),-180),""),("DudakGuc",sca(m,"DudakGuc",0.0,-60),"")]
    c,ok=kod(m,code+" return c;",ins); ok.append(L.connect_material_property(c,"",P.MP_BASE_COLOR))
    if 1:
        o_=L.get_material_property_input_node(m,P.MP_OPACITY_MASK)
        if o_: [L.delete_material_expression(m,x) for x in list(L.get_inputs_for_material_expression(m,o_))+[o_] if x]
        T=[ex(m,"TextureSampleParameter2D",-900,1000+200*i,parameter_name="Gizle_"+k,texture=w,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS) for i,k in enumerate(("Ust","Alt","Ayak","Corap"))]
        pq=ex(m,"PreSkinnedPosition",-1200,1900); pv=ex(m,"VertexInterpolator",-1000,1900); L.connect_material_expressions(pq,"",pv,"")
        k,o2=kod(m,"float h=(Bacak>0.5&&Yer.z>AltSinir&&Yer.z<95.0)?0.0:1.0; return A*B*C*D*h;",[(a,t,"R") for a,t in zip("ABCD",T)]+[("Yer",pv,""),("AltSinir",sca(m,"AltSinir",1000.0,2000),""),("Bacak",sca(m,"Bacak",1.0 if q in("Leg","Body") else 0.0,2060),"")],1100,unreal.CustomMaterialOutputType.CMOT_FLOAT1); ok+=o2+[L.connect_material_property(k,"",P.MP_OPACITY_MASK)]; m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("opacity_mask_clip_value",.5)
    L.recompile_material(m); out.append([q,all(ok)])
out'''
GOZ=BAS+'''out=[]
for q in("Std_Eye_L","Std_Eye_R","Std_Cornea_L","Std_Cornea_R"):
    m=unreal.load_asset("/Game/Arellah/Malzeme/M_"+q); eski(m); s=pict(m,J[q]["renk"],"renk",-500)
    c,ok=kod(m,"float r=length(UV-0.5); float w=1.0-smoothstep(.125,.175,r); float l=dot(Renk,float3(.3,.55,.15)); float3 t=lerp(Ton,Ton*float3(1.35,1.1,.75),(1.0-smoothstep(.055,.085,r))*.6); float3 c=t*l*Parlak; float3 a=lerp(float3(.80,.80,.78),c,1.0-smoothstep(.122,.134,r)); float h=smoothstep(.122,.17,r); a=lerp(a,lerp(float3(.45,.42,.40),float3(.80,.80,.78),h),smoothstep(.122,.134,r)); return lerp(lerp(Renk,a,w),Renk,Asil);",[("Renk",s,"RGB"),("UV",ex(m,"TextureCoordinate",-1100,-700),""),("Ton",vec(m,"Ton",(.10,.32,.16),-300),""),("Parlak",sca(m,"Parlak",2.6,-160),""),("Asil",sca(m,"Asil",0.0,-60),"")])
    ok.append(L.connect_material_property(c,"",P.MP_BASE_COLOR)); L.recompile_material(m); out.append([q,all(ok)])
out'''
if __name__=="__main__":
    a=sys.argv[1]
    if a=="kumas":
        R={}
        for f in sorted(glob.glob(D+"parca/*.json")):
            for m,d in json.load(open(f)).get("malzeme",{}).items():
                if "renk" not in d or m in R: continue
                s=Image.open(D+"doku/"+d["renk"]+".png").convert("RGB").resize((256,256)); md=[round(lin(v),4) for v in ImageStat.Stat(s).median]; y=sum(md)/3; R[m]=(d["renk"],md,round(.35 if y<.012 else .6 if y<.05 else .9,2),.05 if y<.05 else .16,any(k in m for k in("cizme","kalem","aline","W_p_","kot","etek")))
        print(go(KUMAS%R)[-900:]); json.dump({k:v[1] for k,v in R.items()},open(D+"parca/kumas_renk.json","w"))
    if a=="ten": Image.new("L",(64,64),255).save(D+"parca/bos.png"); print(go(TEN)[-700:])
    if a=="goz": print(go(GOZ)[-700:])
