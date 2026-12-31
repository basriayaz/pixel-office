# Mixamo clip -> Arellah's armature. World-space rotation transfer through a shared T-pose.
import bpy, math
from mathutils import Vector as V, Matrix, Quaternion as Q
MX=(__import__("os").path.expanduser("~/Documents/Arellah/yapim/")+"mixamo/")
MAP={"Hip":"Hips","Waist":"Spine","Spine01":"Spine1","Spine02":"Spine2","NeckTwist01":"Neck","Head":"Head"}
for s,S in (("L","Left"),("R","Right")):
    MAP.update({s+"_Clavicle":S+"Shoulder",s+"_Upperarm":S+"Arm",s+"_Forearm":S+"ForeArm",s+"_Hand":S+"Hand",s+"_Thigh":S+"UpLeg",s+"_Calf":S+"Leg",s+"_Foot":S+"Foot",s+"_ToeBase":S+"ToeBase"})
    for a,b in (("Thumb","Thumb"),("Index","Index"),("Mid","Middle"),("Ring","Ring"),("Pinky","Pinky")):
        for i in "123": MAP[s+"_"+a+i]=S+"Hand"+b+i
AIM={}
for s in "LR":
    AIM.update({s+"_Upperarm":s+"_Forearm",s+"_Forearm":s+"_Hand",s+"_Hand":s+"_Mid1",s+"_Thigh":s+"_Calf",s+"_Calf":s+"_Foot"})
    for a in ("Thumb","Index","Mid","Ring","Pinky"): AIM[s+"_"+a+"1"]=s+"_"+a+"2"; AIM[s+"_"+a+"2"]=s+"_"+a+"3"
def rot(M): return M.to_3x3().normalized().to_quaternion()
def retarget(sc,arm,clip,name,inplace=True,lean=0):
    before=set(bpy.data.objects); acts=set(bpy.data.actions)
    with bpy.context.temp_override(scene=sc,view_layer=sc.view_layers[0]) if False else __import__("contextlib").nullcontext(): bpy.ops.import_scene.fbx(filepath=MX+clip)
    new=[o for o in bpy.data.objects if o not in before]; src=next(o for o in new if o.type=="ARMATURE"); f0,f1=[int(round(x)) for x in src.animation_data.action.frame_range]
    sb={b.name.split(":")[-1]:b for b in src.data.bones}; tb={b.name.replace("CC_Base_",""):b for b in arm.data.bones}; SW,TW=src.matrix_world.copy(),arm.matrix_world.copy(); tw=rot(TW)
    m={t:s for t,s in MAP.items() if t in tb and s in sb}; sh=lambda n:SW@sb[n].head_local; th=lambda n:TW@tb[n].head_local
    # D: what turns Arellah's rest pose into the clip's T-pose, limb by limb
    D={}
    for b in arm.data.bones:
        n=b.name.replace("CC_Base_",""); d=D.get(b.parent.name.replace("CC_Base_",""),Q()) if b.parent else Q()
        if n.endswith(("_Foot","_ToeBase")): d=Q()
        elif n in AIM and n in m and AIM[n] in m: d=(d@(th(AIM[n])-th(n))).rotation_difference(sh(m[AIM[n]])-sh(m[n]))@d
        D[n]=d
    R0={t:rot(SW@sb[s].matrix_local) for t,s in m.items()}; T0={n:tw@rot(b.matrix_local) for n,b in tb.items()}
    k=(th("L_Thigh").z-th("L_Foot").z)/(sh("LeftUpLeg").z-sh("LeftFoot").z); H=[]; Wr=[]
    vis=[(o,o.hide_viewport) for o in sc.objects if o.type=='MESH']
    for o,_ in vis: o.hide_viewport=True
    for f in range(f0,f1+1):
        sc.frame_set(f); Wr.append({t:rot(SW@src.pose.bones[sb[s].name].matrix)@R0[t].inverted()@D[t] for t,s in m.items()}); H.append(((SW@src.pose.bones[sb["Hips"].name].head)-sh("Hips"))*k)
    for o,h in vis:
        try: o.hide_viewport=h
        except ReferenceError: pass
    n=len(H); drift=(H[-1]-H[0]); drift.z=0
    if inplace: H=[h-drift*(i/(n-1)) for i,h in enumerate(H)]
    mid=sum((h for h in H),V())/n; H=[V((h.x-mid.x,h.y-mid.y,h.z)) for h in H] if inplace else H
    old=bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    act=bpy.data.actions.new(name); act.use_fake_user=True; arm.animation_data_create(); arm.animation_data.action=act; last={}
    for p in arm.pose.bones: p.rotation_mode="QUATERNION"; p.matrix_basis=Matrix()
    LW={'Waist':.45,'Spine01':.75,'Spine02':1,'L_Clavicle':1,'R_Clavicle':1,'NeckTwist01':.7,'Head':.25} # forward lean, spread up the spine
    for i,w in enumerate(Wr):
        P={}
        for nm,a in LW.items(): w[nm]=Q((1,0,0),math.radians(lean*a))@w[nm]
        for s in "LR": # the wrist's twist is shared along the forearm
            F,Hd=w[s+"_Forearm"]@D[s+"_Forearm"].inverted(),w[s+"_Hand"]@D[s+"_Hand"].inverted(); ax=(D[s+"_Forearm"]@(th(s+"_Hand")-th(s+"_Forearm"))).normalized(); r=F.inverted()@Hd; c=V(r[1:]).dot(ax); t=Q((r.w,*(ax*c)))
            if t.magnitude>1e-6:
                t.normalize()
                for nm,a in (("_ForearmTwist01",.25),("_ForearmTwist02",.65)): w[s+nm]=F@Q().slerp(t if t.w>0 else -t,a)@D[s+"_Forearm"]
        a,b=w["NeckTwist01"],w["Head"]; w["NeckTwist02"]=a.slerp(b if a.dot(b)>0 else -b,.5)
        for b in arm.data.bones:
            nm=b.name.replace("CC_Base_",""); par=P[b.parent.name]@b.parent.matrix_local.inverted()@b.matrix_local if b.parent else b.matrix_local.copy(); pb=arm.pose.bones[b.name]; loc=V()
            if nm=="Hip": loc=par.to_3x3().inverted()@(TW.to_3x3().inverted()@H[i])
            q=Q()
            if nm in w: q=rot(par).inverted()@(tw.inverted()@w[nm]@T0[nm])
            if nm in last and last[nm].dot(q)<0: q=-q
            P[b.name]=par@Matrix.LocRotScale(loc,q,None)
            if nm in w: last[nm]=q; pb.rotation_quaternion=q; pb.keyframe_insert("rotation_quaternion",frame=i+1,group=b.name)
            if nm=="Hip": pb.location=loc; pb.keyframe_insert("location",frame=i+1,group=b.name)
    junk=[(o.data,o.type) for o in new]
    for o in new: bpy.data.objects.remove(o)
    for a in [a for a in bpy.data.actions if a not in acts and a is not act]: bpy.data.actions.remove(a)
    sc.render.fps=30; sc.frame_start=1; sc.frame_end=n-1 if inplace else n; sc.frame_set(1); return dict(frames=n,scale=round(k,3),drift=[round(x,3) for x in drift],seconds=round(n/30,2))
