"""Motions for skirts and dresses, from the recorded ones: sitting and typing with the knees together, walking with a shorter step on a narrow line. -> hareket_etek.blend"""
import bpy,os,numpy as np
from mathutils import Vector as V, Matrix, Quaternion
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; [setattr(t,"mute",True) for t in arm.animation_data.nla_tracks]
AM=arm.matrix_world.copy(); AI=AM.inverted(); pb=lambda n:arm.pose.bones["CC_Base_"+n]
def turn(m,o,v0,v1,to): return Matrix.Translation(to)@v0.rotation_difference(v1).to_matrix().to_4x4()@Matrix.Translation(-o)@m
def make(src,mode):
    A=bpy.data.actions[src].copy(); A.name=src+"_e"; arm.animation_data.action=A; arm.animation_data.action_slot=A.slots[0]; a,b=[int(x) for x in A.frame_range]; last={}; err=0; foot0=[]
    base={}
    for f in range(a,b+1):
        sc.frame_set(f); base[f]={s:[(AM@pb("%s_%s"%(s,x)).matrix).copy() for x in("Thigh","Calf","Foot")] for s in "LR"}; base[f]["hip"]=(AM@pb("Hip").matrix).copy()
    mid={s:sum((base[f][s][2].translation-base[f]["hip"].translation for f in base),V())/len(base) for s in "LR"}
    for f in range(a,b+1):
        sc.frame_set(f); h=base[f]["hip"].translation
        for s in "LR":
            sg=1 if s=="L" else -1; mt,mc,mf=base[f][s]; S,K,F=mt.translation,mc.translation,mf.translation; l1,l2=(K-S).length,(F-K).length; cx=(base[f]["L"][0].translation.x+base[f]["R"][0].translation.x)/2
            if mode=="otur":
                fw=V((0,-1,0)); T=V((cx+sg*.062,min(base[f]["L"][2].translation.y,base[f]["R"][2].translation.y)*.5+max(base[f]["L"][2].translation.y,base[f]["R"][2].translation.y)*.5-(.035 if sg>0 else -.035),F.z)); pole=V((sg*-.02,-.35,1.)); ya=0
            else:
                r=F-h; m=mid[s]; T=V((cx+sg*.052+(r.x-m.x)*.5,h.y+m.y+(r.y-m.y)*.66,F.z)); e=(K-S)-(F-S).normalized()*(K-S).dot((F-S).normalized()); pole=V((e.x*.3,e.y,e.z)); ya=1
            d=T-S; L=min(d.length,(l1+l2)*.9985); d.normalize(); T=S+d*L; x=(l1*l1-l2*l2+L*L)/(2*L); hh=max(l1*l1-x*x,0)**.5; pole=(pole-d*pole.dot(d)).normalized(); N=S+d*x+pole*hh
            q=mf.to_quaternion(); 
            if mode=="otur":   # both feet point forward
                y0=(pb("%s_Foot"%s).bone.matrix_local.to_quaternion()); rest=(AM.to_quaternion()@y0); dq=q@rest.inverted(); v=dq@V((0,-1,0)); yaw=np.arctan2(v.x,-v.y); q=Quaternion((0,0,1),-yaw+sg*.06)@q
            nf=Matrix.Translation(T)@q.to_matrix().to_4x4()@Matrix.Diagonal((*mf.to_scale(),1))
            for n,m in(("Thigh",turn(mt,S,K-S,N-S,S)),("Calf",turn(mc,K,F-K,T-N,N)),("Foot",nf)):
                p=pb("%s_%s"%(s,n)); p.matrix=AI@m; bpy.context.view_layer.update(); qq=p.rotation_quaternion.copy(); k=p.name
                if k in last and qq.dot(last[k])<0: p.rotation_quaternion=-qq
                last[k]=p.rotation_quaternion.copy(); p.keyframe_insert("rotation_quaternion",frame=f)
            err=max(err,((AM@pb("%s_Foot"%s).matrix).translation-T).length)
    A.use_fake_user=True; sc.frame_set((a+b)//2); print("HE",A.name,b-a+1,"ankle error mm",round(err*1000,2),"knees x",[round((AM@pb("%s_Calf"%s).head).x,3) for s in "LR"],"knee z",[round((AM@pb("%s_Calf"%s).head).z,3) for s in "LR"]); return A
L={make("AR_oturma","otur"),make("AR_yazma","otur"),make("AR_yuruyus","yuru")}
bpy.data.libraries.write(Y+"hareket_etek.blend",L,fake_user=True)
