"""The body's invisible collision shapes, read and written through Epic's physics tool."""
from ortak import *
PA="/Game/Arellah/SK_Plaza_06_PhysicsAsset.SK_Plaza_06_PhysicsAsset"; TS="PhysicsToolsets.PhysicsAssetToolset"
def fz(n,**a): return text(tool(TS,n,{"physicsAsset":{"refPath":PA},**a}))
if __name__=="__main__":
    r=fz("GetBodyNames"); print(r[:1500])
    try: names=json.loads(r)["returnValue"]
    except Exception: names=[]
    for b in names:
        if any(k in b for k in("Head","Neck","Spine","Clav","Upperarm","Waist","Hip","Breast","Jaw","Teeth","Eye")): print(b,fz("GetBodyShapes",boneName=b).replace("\n"," ")[:420])
YER='''import json,os
C=json.load(open(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kapsul.json")))["cap"]; s=unreal.load_asset("/Game/Arellah/SK_Plaza_06"); X=unreal.AnimPoseExtensions; k=X.get_reference_pose(s.skeleton); W=unreal.AnimPoseSpaces.WORLD; B=lambda n:X.get_bone_pose(k,n,W); out=[]; V=unreal.Vector
L=[(c["bone"].replace("NeckTwist01","Spine02"),V(c["a"][0],-c["a"][1],c["a"][2]),V(c["b"][0],-c["b"][1],c["b"][2]),c["r"]) for c in C]
for q in "LR":
    a,b,e=[B("CC_Base_%s_%s"%(q,n)).translation for n in("Clavicle","Upperarm","Forearm")]; L+=[("CC_Base_%s_Clavicle"%q,a*.5+b*.5+V(0,-1.,.3),b+V(0,0,-.6),4.),("CC_Base_%s_UpperarmTwist01"%q,b,e,4.3)]
for n,a,b,r in L:
    t=B(n); p=t.inverse_transform_location(a); q=t.inverse_transform_location(b); d=q-p; l=d.length(); m=(p+q)*.5; u=unreal.MathLibrary.make_rot_from_z(d); out.append([n,[m.x,m.y,m.z],[u.pitch,u.yaw,u.roll],r,l])
json.dump(out,open(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kapsul_kemik.json"),"w")); len(out)'''
if __name__=="__main__" and "kur" in sys.argv:
    from al_ortak import go; print(go(YER)); L=json.load(open(os.path.expanduser("~/Documents/Arellah/unreal/aktarim/kapsul_kemik.json"))); names=json.loads(fz("GetBodyNames"))["returnValue"]; new={n for n,*_ in L}
    for n in sorted(new|{"CC_Base_FacialBone","CC_Base_Hip"}):
        for x in json.loads(fz("GetBodyShapes",boneName=n))["returnValue"]: r=fz("RemoveShape",physicsAsset_=0,boneName=n,shapeName=x["shapeName"]) if 0 else fz("RemoveShape",boneName=n,shapeName=x["shapeName"]); r and "rror" in r and print(n,r[:200])
    for i,(n,m,u,r,l) in enumerate(L): q=fz("SetCapsule",boneName=n,shapeName="sac_%d"%i,center=dict(zip("xyz",m)),rotation=dict(zip(("pitch","yaw","roll"),u)),radius=r,length=l); "rror" in q and print(n,q[:300])
    for n in sorted(new): print(n,[(x["shapeName"],x["shapeType"],round(x["radius"],1),round(x["length"],1)) for x in json.loads(fz("GetBodyShapes",boneName=n))["returnValue"]])
    print(go('p=unreal.load_asset("/Game/Arellah/SK_Plaza_06_PhysicsAsset"); unreal.EditorAssetLibrary.save_loaded_asset(p)'))
