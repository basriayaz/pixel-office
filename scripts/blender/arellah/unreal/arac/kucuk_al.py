"""The card pictures of the creation screen: crops Saved/Deneme/kucuk_*.png and brings them in as /Game/Arayuz/T_<name>. python3 kucuk_al.py"""
from al_ortak import *; import glob; from PIL import Image
S=os.path.expanduser("~/Documents/Arellah/unreal/ArellahOda/Saved/Deneme/"); D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kart/"); os.makedirs(D,exist_ok=True)
# height over width of the cards, and where the picture sits (share of the height, zoom)
ustler="gomlek askili bogazli tekkol yelek ceket tisort crop".split(); altlar="kalem aline p_dar p_bol p_duz kot tenis".split(); elb="gogus sirt yirtmacli".split(); ayak="stiletto bant cizme spor".split()
for f in glob.glob(S+"kucuk_*.png"):
    n=os.path.basename(f)[6:-4]; i=Image.open(f).convert("RGB"); W,H=i.size; o,cy,z=(1.15,.5,.92) if n in ustler else (1.35,.5,.72) if n in altlar else (1.6,.5,.62) if n in elb else (.75,.62,1.) if n in ayak else (1.1,.5,.80) if n.startswith("yuz") and n[3:].isdigit() else (1.,.42,.98)
    w=W*z; h=w*o
    if h>H: h=H; w=h/o
    y=min(max(cy*H-h/2,0),H-h); i=i.crop((int((W-w)/2),int(y),int((W+w)/2),int(y+h))).resize((256,int(256*o)),Image.LANCZOS); i.save(D+"T_%s.png"%n)
print(go('''import glob,os
T=[]
for f in glob.glob(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kart/T_*.png")): k=unreal.AssetImportTask(); k.filename=f; k.destination_path="/Game/Arayuz"; k.destination_name=os.path.basename(f)[:-4]; k.automated=True; k.replace_existing=True; k.save=False; T.append(k)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T)
for k in T: a=unreal.load_asset("/Game/Arayuz/"+k.destination_name); a.set_editor_properties({"compression_settings":unreal.TextureCompressionSettings.TC_EDITOR_ICON,"mip_gen_settings":unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,"lod_group":unreal.TextureGroup.TEXTUREGROUP_UI,"never_stream":True})
U=unreal.EditorLoadingAndSavingUtils; U.save_dirty_packages(True,True); [len(T),len(U.get_dirty_content_packages())]'''))
