"""Arms that hang and swing like a woman's in the office: closer to the body, more to and fro, elbows a little bent. From the recorded clips -> AR_<clip>_d, FBX for Unreal.
blender -b kombin_N.blend -P kollar.py -- [olc] [ver]   (olc: how near the hands come to body and clothes; ver: writes the FBX)"""
import bpy,os,sys,math,numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); OUT=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; vl=sc.view_layers[0]; arm=sc.objects["Armature"]; [setattr(t,"mute",True) for t in arm.animation_data.nla_tracks]
AM=arm.matrix_world.copy(); AI=AM.inverted(); pb=lambda n:arm.pose.bones["CC_Base_"+n]; D=math.degrees; R=math.radians; B=bpy.context.view_layer
def use(a): arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0] if a.slots else None
def turn(m,o,v0,v1,to): return M.Translation(to)@v0.rotation_difference(v1).to_matrix().to_4x4()@M.Translation(-o)@m
def dirv(g,ab,on): return V((g*math.tan(R(ab)),-math.tan(R(on)),-1)).normalized()
rest=lambda n:AM@arm.data.bones["CC_Base_"+n].head_local
CURL=dict(Index=(17,22,14),Mid=(23,28,18),Ring=(29,32,20),Pinky=(33,34,22),Thumb=(4,10,14))
def key(p,last,f):
    q=p.rotation_quaternion.copy()
    if p.name in last and q.dot(last[p.name])<0: p.rotation_quaternion=-q
    last[p.name]=p.rotation_quaternion.copy(); p.keyframe_insert("rotation_quaternion",frame=f)
def fingers(s,f,last,more=0.):
    """a hand at rest: every finger curls a little more than the one before it"""
    g=1 if s=="L" else -1; d=(rest(s+"_Mid2")-rest(s+"_Mid1")).normalized(); a=(rest(s+"_Index1")-rest(s+"_Pinky1")).normalized(); palm=d.cross(a)*g; fold=d.cross(palm).normalized(); across=palm.cross(d).normalized()
    for k,L in CURL.items():
        for i,c in enumerate(L):
            p=pb("%s_%s%d"%(s,k,i+1)); ax=fold if k!="Thumb" else (fold*.35+d*(-g)*.65).normalized(); b=(AM@p.bone.matrix_local).to_3x3().normalized().inverted()@ax; p.rotation_mode="QUATERNION"; q=__import__("mathutils").Quaternion(b,R(c*(1+more)))
            if i==0:   # the fingers lie together, the thumb beside them
                v=(rest("%s_%s2"%(s,k))-rest("%s_%s1"%(s,k))).normalized(); to=(d if k!="Thumb" else (d+palm*.25).normalized()); v2=v-palm*v.dot(palm)*(k!="Thumb"); to2=to-palm*to.dot(palm)*(k!="Thumb"); w=__import__("mathutils").Quaternion().slerp(v2.normalized().rotation_difference(to2.normalized()),.65 if k!="Thumb" else .42); m=(AM@p.bone.matrix_local).to_3x3().normalized().to_quaternion(); q=q@(m.inverted()@w@m) if k=="Thumb" else (m.inverted()@w@m)@q
            p.rotation_quaternion=q; key(p,last,f)
def catwalk(src,name,sway=.026,roll=6.5,yaw=8.,line=.010,stride=.80):
    """the same recorded walk on one line: the hip goes over the standing leg and swings, chest and head stay calm"""
    A=bpy.data.actions[src].copy(); A.name=name; use(A); f0,f1=[int(x) for x in A.frame_range]; n=f1-f0; B0={}
    for f in range(f0,f1+1): sc.frame_set(f); B0[f]={k:(AM@pb(k).matrix).copy() for k in("Hip","Waist","Spine01","Spine02","NeckTwist01","Head","L_Clavicle","R_Clavicle",*[a+b for a in("L_","R_") for b in("Thigh","Calf","Foot")])}
    d=[B0[f0+i]["R_Foot"].translation.y-B0[f0+i]["L_Foot"].translation.y for i in range(n)]; c=sum(v*math.cos(2*math.pi*i/n) for i,v in enumerate(d)); q=sum(v*math.sin(2*math.pi*i/n) for i,v in enumerate(d)); ph0=math.atan2(q,c); h0=sum((B0[f]["Hip"].translation for f in B0),V())/len(B0); mid={s:sum((B0[f][s+"_Foot"].translation-B0[f]["Hip"].translation for f in B0),V())/len(B0) for s in "LR"}; last={}
    rot=lambda ax,a:M.Rotation(R(a),4,ax)
    for f in range(f0,f1+1):
        sc.frame_set(f); b=B0[f]; p=2*math.pi*(f-f0)/n-ph0; sn,cs=math.sin(p),math.cos(p); hip=b["Hip"]; o=hip.translation.copy(); to=V((h0.x+sway*sn,o.y,o.z-.006))   # sn=1: she stands on the left leg; cs=1: the left foot is in front
        turned=rot("Z",-yaw*cs)@rot("Y",-roll*sn); H=M.Translation(to)@turned@M.Translation(-o)@hip; pb("Hip").matrix=AI@H; B.update(); pb("Hip").keyframe_insert("location",frame=f); key(pb("Hip"),last,f)
        for k,w in(("Waist",.55),("Spine01",.10),("Spine02",-.30),("NeckTwist01",-.12),("Head",0.)):   # how much of the hip's turn each part still has
            x=pb(k); t=rot("Z",-yaw*cs*w)@rot("Y",-roll*sn*w); m=(t@b[k].to_3x3().to_4x4()); m.translation=(AM@x.matrix).translation; x.matrix=AI@m; B.update(); key(x,last,f)
        cx=h0.x
        for s,g in(("L",1),("R",-1)):
            mt=(AM@pb(s+"_Thigh").matrix).copy(); mc=(AM@pb(s+"_Calf").matrix).copy(); mf=b[s+"_Foot"]; S,K,F=mt.translation,mc.translation,(AM@pb(s+"_Foot").matrix).translation; l1,l2=(K-S).length,(F-K).length; fr=mf.translation-o; air=max(0,-sn*g)
            T=V((cx+g*(line+.050*air**1.5),o.y+mid[s].y+(fr.y-mid[s].y)*stride/.66,mf.translation.z)); D_=T-S; Ln=min(D_.length,(l1+l2)*.9985); D_.normalize(); T=S+D_*Ln; x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln); hh=max(l1*l1-x*x,0)**.5; po=V((g*.06,-1,0)); po=(po-D_*po.dot(D_)).normalized(); N=S+D_*x+po*hh
            foot=M.Translation(T)@rot("Z",g*2)@mf.to_3x3().to_4x4()
            for k,m in(("Thigh",turn(mt,S,K-S,N-S,S)),("Calf",turn(mc,K,F-K,T-N,N)),("Foot",foot)): y=pb(s+"_"+k); y.matrix=AI@m; B.update(); key(y,last,f)
    print("KO",name,"phase",round(D(ph0)),"step cm",round((max(d)-min(d))*50*stride/.66)); return A
def make(src,name,ab,keep,mid,swing,flex,fkeep,hand):
    """ab: how far the upper arm stands out; mid, swing: middle and size of the swing; flex: the elbow; hand: how far beside the hip's middle the hand hangs (m)"""
    A=bpy.data.actions[src].copy(); A.name=name; A.use_fake_user=True; use(A); f0,f1=[int(x) for x in A.frame_range]; base={}
    for f in range(f0,f1+1):
        sc.frame_set(f); base[f]={}
        for s,g in(("L",1),("R",-1)): u,e,h=[(AM@pb(s+"_"+k).matrix).copy() for k in("Upperarm","Forearm","Hand")]; d=e.translation-u.translation; w=h.translation-e.translation; base[f][s]=(u,e,h,D(math.atan2(d.x*g,-d.z)),D(math.atan2(-d.y,-d.z)),D(d.angle(w)))
        base[f]["hip"]=(AM@pb("Hip").matrix).translation.x
    mean={s:[sum(base[f][s][i] for f in base)/len(base) for i in(3,4,5)] for s in "LR"}; last={}
    for f in range(f0,f1+1):
        sc.frame_set(f)
        for s,g in(("L",1),("R",-1)):
            u,e,h,a,o,x=base[f][s]; S,E,H=u.translation,e.translation,h.translation; l1,l2=(E-S).length,(H-E).length; o2=mid+(o-mean[s][1])*swing; d=dirv(g,ab+(a-mean[s][0])*keep,o2); N=S+d*l1; fx=max(6,flex+(x-mean[s][2])*fkeep+.22*(o2-mid)); on2=o2+fx
            lo,hi=-25.,30.   # the forearm leans in just so far that the hand hangs beside the hip
            for _ in range(22):
                q=(lo+hi)/2; T=N+dirv(g,q,on2)*l2
                if (T.x-base[f]["hip"])*g<hand: lo=q
                else: hi=q
            T=N+dirv(g,(lo+hi)/2,on2)*l2
            for n,m in(("Upperarm",turn(u,S,E-S,N-S,S)),("Forearm",turn(e,E,H-E,T-N,N))):
                p=pb("%s_%s"%(s,n)); p.matrix=AI@m; B.update(); k=p.name; q=p.rotation_quaternion.copy()
                if k in last and q.dot(last[k])<0: p.rotation_quaternion=-q
                last[k]=p.rotation_quaternion.copy(); p.keyframe_insert("rotation_quaternion",frame=f)
            # the hand hangs: it follows the arm a moment later
            fo=base[min(f1,f+2)][s][4]-base[max(f0,f-2)][s][4]; mh=(AM@pb(s+"_Hand").matrix).copy(); hd=((AM@pb(s+"_Mid1").matrix).translation-mh.translation).normalized(); fd=(T-N).normalized(); w=(fd*.62+V((0,0,-1))*.38+V((-g*.05,.012*max(-9,min(9,fo)),0))).normalized(); p=pb(s+"_Hand"); p.matrix=AI@turn(mh,mh.translation,hd,w,mh.translation); B.update(); key(p,last,f); fingers(s,f,last,.012*(o2-mid))
    print("KO",name,f1-f0+1,"was",{s:[round(v,1) for v in mean[s]] for s in "LR"}); return A
E_=lambda d:float(os.environ.get("EL",d))/100
L=[make("AR_yuruyus_e","AR_yuruyus_d",11.5,.35,-3.,.95,14.,.40,E_(25.3)),make("AR_bekleme","AR_bekleme_d",11.5,1.,-5.,1.,15.,1.,E_(27)),make(catwalk("AR_yuruyus_e","AR_catwalk_ham").name,"AR_catwalk",10.5,.3,-6.,1.25,11.,.35,E_(25.3))]
def olc(a):
    """nearest the hands and forearms come to the hips and to what she wears"""
    use(a); body=sc.objects["CC_Base_Body"]; gn={g.index:g.name for g in body.vertex_groups}; W=[max(v.groups,key=lambda x:x.weight).group if v.groups else -1 for v in body.data.vertices]; el=np.array([any(k in gn.get(w,"") for k in("Hand","Thumb","Index","Mid","Ring","Pinky","ForearmTwist02")) and "Toe" not in gn.get(w,"") for w in W]); [setattr(x,"show_viewport",False) for x in body.modifiers if x.type=="MASK"]; G=[o for o in sc.objects if o.type=="MESH" and o.name.startswith("AR_d_") and not any(k in o.name for k in("ayak","dugme","gomlek","tekkol","bogazli","ceket"))]; best=9; f0,f1=[int(x) for x in a.frame_range]; low=[]
    for f in range(f0,f1+1,max(1,(f1-f0)//9)):
        sc.frame_set(f); g=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(g); m=ev.to_mesh(); w=ev.matrix_world; P=[w@v.co for v in m.vertices]; ps=[tuple(p.vertices) for p in m.polygons if not el[list(p.vertices)].any() and all(abs(P[i].x-P[0].x)<9 and .60<P[i].z<1.15 for i in p.vertices) and all("arm" not in gn.get(W[i],"") for i in p.vertices)]; T=[BVHTree.FromPolygons(P,ps)]; hand=[P[i] for i in np.where(el)[0][::3]]; ev.to_mesh_clear()
        for o in G: e=o.evaluated_get(g); m=e.to_mesh(); q=[e.matrix_world@v.co for v in m.vertices]; T.append(BVHTree.FromPolygons(q,[tuple(p.vertices) for p in m.polygons])); e.to_mesh_clear()
        c=(AM@pb("Hip").matrix).translation; d=.3   # from outside towards the middle: the first cloth met is the outer one
        for p in hand:
            v=V((p.x-c.x,p.y-c.y,0)); r=v.length
            if r<.05: continue
            v/=r; o=V((c.x,c.y,p.z))+v*1.; out=max([1-h[3] for t in T for h in [t.ray_cast(o,-v,1.)] if h[0] is not None],default=0)
            if out: d=min(d,r-out)
        d=d; low.append(d)
    print("KO near",a.name,"clothes",[o.name[5:] for o in G],"closest cm",round(min(low)*100,1),"typical",round(sorted(low)[len(low)//2]*100,1))
if "olc" in sys.argv: [olc(a) for a in ([bpy.data.actions[n] for n in("AR_yuruyus_e","AR_bekleme")] if "eski" in sys.argv else L)]
bpy.data.libraries.write(Y+"hareket_kol.blend",set(L),fake_user=True) if "ver" in sys.argv else None
if "ver" in sys.argv:
    for a in L: a.name=a.name
    arm.animation_data.action=None; [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
    for o in [o for o in sc.objects if o is not arm]: bpy.data.objects.remove(o)
    arm.scale=(1,1,1); vl.update(); sc.unit_settings.scale_length=.01; sc.render.fps=30
    for a in L:
        for p in arm.pose.bones: p.matrix_basis.identity()
        use(a); sc.frame_start,sc.frame_end=[int(x) for x in a.frame_range]; arm.select_set(True); vl.objects.active=arm
        bpy.ops.export_scene.fbx(filepath=OUT+"A_%s.fbx"%a.name[3:],object_types={"ARMATURE"},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,axis_forward="-Z",axis_up="Y",path_mode="STRIP",armature_nodetype="NULL"); print("KO written",a.name)
