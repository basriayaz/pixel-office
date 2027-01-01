"""Fits slim collision capsules to her body for the hair: blender -b kombin_3.blend -P kapsul_olc.py -> aktarim/kapsul.json (ends and radius in cm, her standing coordinates)"""
import os,sys,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=sys.argv[:sys.argv.index("--")] if "--" in sys.argv else sys.argv; exec(open(HERE+"/ortak_giysi.py").read())
C=[]; w=lambda *k:BW[:,[i for i,b in enumerate(bones) if any(q in b for q in k)]].sum(1)
arm=w("Upperarm","Forearm","Hand","Elbow","Thumb","Index","Mid","Ring","Pinky"); T=BP[arm<.35]; A=BP[arm>=.5]
def add(b,p,q,r): C.append(dict(bone=b,a=[round(100*float(v),2) for v in p],b=[round(100*float(v),2) for v in q],r=round(100*float(r),2)))
for z,b in((1.42,"CC_Base_Spine02"),(1.35,"CC_Base_Spine02"),(1.28,"CC_Base_Spine02"),(1.21,"CC_Base_Waist"),(1.13,"CC_Base_Waist"),(1.05,"CC_Base_Pelvis"),(.97,"CC_Base_Pelvis")):
    s=T[np.abs(T[:,2]-z)<.012]; m=s[np.abs(s[:,0])<.05]; y0,y1=np.percentile(m[:,1],[3,97]); x=np.percentile(np.abs(s[:,0]),96); r=(y1-y0)/2*.94; y=(y0+y1)/2; h=max(x-r,.005); print("KO slice",z,"depth",round(y1-y0,3),"half width",round(x,3)); add(b,(-h,y,z),(h,y,z),r)
# rows that follow the back and the chest, a dress thicker than the skin
for z in(1.49,1.45,1.41,1.37,1.33,1.29,1.25):
    s=BP[(np.abs(BP[:,2]-z)<.012)&(np.abs(BP[:,0])<.155)]
    for x0,x1 in((.0,.055),(.05,.115)):
        m=s[(np.abs(s[:,0])>=x0)&(np.abs(s[:,0])<=x1)]
        if len(m)<4: continue
        for sg,r in((1,.045),(-1,.045)):
            if sg<0 and z>1.44: continue
            y=(np.percentile(m[:,1],88) if sg>0 else np.percentile(m[:,1],8)); c=y+sg*(.007-r); 
            if x0==0: add("CC_Base_Spine02",(-.04,c,z),(.04,c,z),r)
            else: [add("CC_Base_Spine02",(q*.05,c,z),(q*.095,c,z),r) for q in(1,-1)]
s=T[(np.abs(T[:,2]-1.55)<.012)&(np.abs(T[:,0])<.09)]; c=np.array([0,(s[:,1].min()+s[:,1].max())/2,1.55]); r=np.percentile(np.linalg.norm(s[:,:2]-c[:2],axis=1),40); add("CC_Base_NeckTwist01",(0,c[1]+.012,1.50),(0,c[1]-.002,1.61),r*.95)
H=BP[(BP[:,2]>1.70)&(w("Head")>.5)]; y0,y1=H[:,1].min(),H[:,1].max(); r=np.percentile(np.abs(H[:,0]),90)*.93; add("CC_Base_Head",(0,y0+r+.012,1.745),(0,y1-r-.004,1.745),r); add("CC_Base_Head",(0,-.035,1.66),(0,.02,1.67),.052)
json.dump(dict(cap=C),open(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kapsul.json"),"w"))
for c in C: print("KO",c)
