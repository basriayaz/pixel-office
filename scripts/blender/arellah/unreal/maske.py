"""Hidden skin as pictures: white = seen, black = under the garment. python3 maske.py -> aktarim/parca/M_<piece>_<Part>.png"""
import json,glob,os; from PIL import Image,ImageDraw
D=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/parca/"); N=1024
for f in sorted(glob.glob(D+"*.json")):
    n=os.path.basename(f)[:-5]
    if n in("beden","kumas_renk"): continue
    for k,P in json.load(open(f))["gizli"].items():
        i=Image.new("L",(N*2,N*2),255); d=ImageDraw.Draw(i)
        for p in P: d.polygon([((u%1.0000001)*N*2,(1-v%1.0000001)*N*2) for u,v in p],fill=0)
        i.resize((N,N),Image.BOX).save(D+"M_%s_%s.png"%(n,k.replace("Std_Skin_","").replace("Std_","")))
print(len(glob.glob(D+"M_*.png")))
