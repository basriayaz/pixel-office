"""From raw Mixamo clips to what the office uses. blender -b kombin_3.blend -P isle.py -- [NAME...] [ver] -> yapim/terzi/hareket_ofis.blend, FBX aktarim/A_<name>.fbx (ver)"""
import bpy,os,sys,math; HERE=os.path.dirname(os.path.abspath(__file__)); ARG=sys.argv[sys.argv.index("--")+1:]; s_=open(HERE+"/kollar.py").read(); exec(s_[:s_.index("def catwalk(")].replace("def make(","def _make(")); Quaternion=__import__("mathutils").Quaternion
for F_ in("hareket_ham1.blend","hareket_ham2.blend","hareket_kol.blend"):
    with bpy.data.libraries.load(Y+F_) as(f,t): t.actions=[a for a in f.actions if a not in bpy.data.actions]
def put(p,m):
    """turn a bone to the pose m (armature space); only the hip may also move. Setting p.matrix left small shifts behind that added up from frame to frame"""
    b=p.bone; par=(p.parent.matrix@b.parent.matrix_local.inverted()@b.matrix_local) if p.parent else b.matrix_local; l=par.inverted()@m; p.rotation_quaternion=l.to_3x3().normalized().to_quaternion(); p.location=l.translation if p.name.endswith("_Hip") else (0,0,0); p.scale=(1,1,1); B.update()
ACT=bpy.data.actions; mat=lambda n:(AM@pb(n).matrix).copy(); DONE=[]
def copy(src,name,a=None,b=None):
    old=ACT.get("AR_"+name)
    if old: ACT.remove(old)
    A=ACT["AR_"+src].copy(); A.name="AR_"+name; A.use_fake_user=True; use(A); f0,f1=[int(x) for x in A.frame_range]; DONE.append(A); return A,(a or f0),(b or f1)
def ik(s,T,pole,mf,last,f):
    """leg s with its ankle at T, knee towards pole, foot as mf"""
    mt,mc=mat(s+"_Thigh"),mat(s+"_Calf"); S,K,F=mt.translation,mc.translation,mat(s+"_Foot").translation; l1,l2=(K-S).length,(F-K).length; d=T-S; L=min(d.length,(l1+l2)*.9985); d.normalize(); T=S+d*L; x=(l1*l1-l2*l2+L*L)/(2*L); h=max(l1*l1-x*x,0)**.5; po=(pole-d*pole.dot(d)).normalized(); N=S+d*x+po*h; nf=M.Translation(T)@mf.to_3x3().to_4x4()
    for k,m in(("Thigh",turn(mt,S,K-S,N-S,S)),("Calf",turn(mc,K,F-K,T-N,N)),("Foot",nf)): p=pb(s+"_"+k); put(p,AI@m); key(p,last,f)
def hand(s,T,last,f,mh=None,out=.0):
    """arm s with its wrist at T; the elbow stays where it was as far as it can"""
    u,e,h=mat(s+"_Upperarm"),mat(s+"_Forearm"),mat(s+"_Hand"); S,E,H=u.translation,e.translation,h.translation; l1,l2=(E-S).length,(H-E).length; d=T-S; L=min(d.length,(l1+l2)*.997); d.normalize(); T=S+d*L; x=(l1*l1-l2*l2+L*L)/(2*L); hh=max(l1*l1-x*x,0)**.5; po=(E-S)+V((out*(1 if s=="L" else -1),0,-.02)); po=(po-d*po.dot(d)).normalized(); N=S+d*x+po*hh
    for k,m in(("Upperarm",turn(u,S,E-S,N-S,S)),("Forearm",turn(e,E,H-E,T-N,N))): p=pb(s+"_"+k); put(p,AI@m); key(p,last,f)
    if mh is not None: q=mh.to_3x3().normalized().to_4x4(); q.translation=mat(s+"_Hand").translation; p=pb(s+"_Hand"); put(p,AI@q); key(p,last,f)
use(ACT["AR_yazma_e"]); sc.frame_set(5); SEAT={k:mat(k) for k in("Hip","L_Foot","R_Foot")}
use(ACT["AR_bekleme_d"]); sc.frame_set(1); STAND={k:mat(k) for k in("Hip","L_Foot","R_Foot")}
sm=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
def seated(src,name,mode="otur",calm=1.):
    """hips in the office chair, knees together, both feet down. mode in/kalk: the first or last part is standing"""
    A,f0,f1=copy(src,name); base={}; last={}
    for f in range(f0,f1+1): sc.frame_set(f); base[f]={k:mat(k) for k in("Hip","L_Foot","R_Foot","L_Calf","R_Calf")}
    ref=base[f0 if mode=="in" else f1]["Hip"].translation if mode!="otur" else None; zs=min(b_["Hip"].translation.z for b_ in base.values()); hz=SEAT["Hip"].translation
    for f in range(f0,f1+1):
        sc.frame_set(f); b=base[f]; H=b["Hip"].copy(); z=H.translation.z; w=1. if mode=="otur" else sm((1.0-z)/.38)   # how far she sits
        if mode=="otur": H.translation=V((hz.x,hz.y,hz.z))
        else: H.translation=b["Hip"].translation-V((ref.x,ref.y,0))+V((0,0,(hz.z-zs)*w))   # standing over the middle; the chair is behind her
        put(pb("Hip"),AI@H); pb("Hip").keyframe_insert("location",frame=f); key(pb("Hip"),last,f)
        for s,g in(("L",1),("R",-1)):
            F0=b[s+"_Foot"].translation-(V((ref.x,ref.y,0)) if ref else V()); Fs=SEAT[s+"_Foot"].translation if mode=="otur" else V((g*.060,F0.y,F0.z)).lerp(SEAT[s+"_Foot"].translation-hz+H.translation,sm((w-.55)/.45)); T=F0.lerp(Fs,1. if mode=="otur" else .85+.15*w); qf=(SEAT if mode=="otur" else b)[s+"_Foot"].to_3x3().normalized().to_4x4(); ik(s,T,V((g*(-.02 if w>.5 else .05),-.35 if w>.5 else -1,1.*w)),qf,last,f)
    print("IS",name,round((f1-f0)/30,2),"s"); return A
def calmer(src,name,keep,a=None,b=None,drink="L"):
    """a smaller gesture: spine and head follow only partly, the drinking hand stays at the mouth"""
    A,f0,f1=copy(src,name); S=("Waist","Spine01","Spine02","NeckTwist01","NeckTwist02","Head"); base={}; last={}
    for f in range(f0,f1+1): sc.frame_set(f); base[f]=dict(q={k:pb(k).rotation_quaternion.copy() for k in S},head=mat("Head"),hand=mat(drink+"_Hand"),sp=mat("Spine02"))
    q0=base[f0]["q"]
    for f in range(f0,f1+1):
        sc.frame_set(f); b=base[f]
        for k in S: p=pb(k); a_,b_=q0[k],b["q"][k]; p.rotation_quaternion=a_.slerp(b_ if a_.dot(b_)>=0 else -b_,keep if "Head" not in k and "Neck" not in k else keep*.8); B.update(); key(p,last,f)
        up=sm((b["hand"].translation.z-1.28)/.20); to_head=mat("Head")@b["head"].inverted()@b["hand"]; to_chest=mat("Spine02")@b["sp"].inverted()@b["hand"]; m=to_chest.lerp(to_head,up); hand(drink,m.translation,last,f,m)
    print("IS",name,round((f1-f0)/30,2),"s"); return A
def grip(s):
    """the hand at rest: along the fingers, from the little finger to the index, out of the palm; and where the knuckle of the middle finger lies from the wrist"""
    F=(rest(s+"_Mid2")-rest(s+"_Mid1")).normalized(); U=(rest(s+"_Index1")-rest(s+"_Pinky1")).normalized(); U=(U-F*U.dot(F)).normalized(); N=F.cross(U); N=N if N.z<0 else -N; return F,U,N,rest(s+"_Mid1")-rest(s+"_Hand")
def bring(name,s,thing,N2,U2,spot,when,keep=False):
    """a held thing brought to a spot of the head: thing = its point from the knuckle along (N,U,F); spot in the head at rest"""
    A=ACT["AR_"+name]; use(A); f0,f1=[int(x) for x in A.frame_range]; F,U,N,k=grip(s); last={}; hr=(AM@arm.data.bones["CC_Base_Head"].matrix_local); hh=(AM@arm.data.bones["CC_Base_%s_Hand"%s].matrix_local).to_3x3().normalized(); near=9
    N2=V(N2).normalized(); U2=V(U2); U2=(U2-N2*U2.dot(N2)).normalized(); F2=U2.cross(N2) if (U.cross(N)-F).length<1 else N2.cross(U2); B1=M((N,U,F)).transposed(); B2=M((N2,U2,F2)).transposed(); Q1=(B2@B1.inverted())   # the resting hand turned into the wanted one
    for f in range(f0,f1+1):
        sc.frame_set(f); h=mat(s+"_Hand"); w=when(h.translation.z); 
        if w<=0:
            for k_ in("Upperarm","Forearm","Hand"): key(pb(s+"_"+k_),last,f)
            continue
        hd=mat("Head"); hq=(hd@hr.inverted()).to_3x3().normalized(); cur=h.to_3x3().normalized()@hh.inverted(); want=hq@Q1 if N2.length>.5 and not keep else cur; q=cur.to_quaternion().slerp(want.to_quaternion(),w).to_matrix(); tp=hd@hr.inverted()@V(spot); wr=tp-want@(k+N*thing[0]+U*thing[1]+F*thing[2]); T=h.translation.lerp(wr,w); m=(q@hh).to_4x4(); m.translation=T; hand(s,T,last,f,m); g=mat(s+"_Hand"); near=min(near,((g.translation+want@(k+N*thing[0]+U*thing[1]+F*thing[2]))-tp).length+(1-w))
    print("IS",name,"reaches its spot within cm",round(near*100,1))
def place(name,s,f,C,n,z,what):
    """how a thing lies in the hand at one moment, told in the hand's own axes: C centre, n where the screen looks, z its long side (functions of the knuckle)"""
    use(ACT["AR_"+name]); sc.frame_set(f); F,U,N,k=grip(s); hh=(AM@arm.data.bones["CC_Base_%s_Hand"%s].matrix_local).to_3x3().normalized(); inv=(mat(s+"_Hand").to_3x3().normalized()@hh.inverted()).inverted(); kn=mat(s+"_Mid1").translation; C=C(kn); n=n(C).normalized(); z=V(z); z=(z-n*z.dot(n)).normalized(); ax=lambda v:[round((inv@v).dot(a),3) for a in(N,U,F)]; print("IS place",what,"screen",ax(n),"long",ax(z),"centre cm",[round(100*x,1) for x in ax(C-kn)])
def tablet_place():
    """how the tablet lies in her left hand: the screen looks at her eyes"""
    use(ACT["AR_tablet"]); sc.frame_set(500); F,U,N,k=grip("L"); h=mat("L_Hand"); hh=(AM@arm.data.bones["CC_Base_L_Hand"].matrix_local).to_3x3().normalized(); cur=h.to_3x3().normalized()@hh.inverted(); kn=mat("L_Mid1").translation; r=mat("R_Index3").translation; C=kn.lerp(r,.45)+V((0,-.015,-.012)); n=(mat("Head").translation+V((0,-.06,.09))-C).normalized(); z=V((0,-.6,.8)); z=(z-n*z.dot(n)).normalized(); inv=cur.inverted(); ax=lambda v:[round((inv@v).dot(a),3) for a in(N,U,F)]; print("IS tablet in grip axes N,U,F: screen",ax(n),"long",ax(z),"centre cm",[round(100*x,1) for x in ax(C-kn)])
def onto_chair(src,name):
    """the upper body of a standing clip on the sitting legs"""
    A,f0,f1=copy(src,name); last={}
    for f in range(f0,f1+1):
        sc.frame_set(f); p=pb("Hip"); put(p,AI@SEAT["Hip"]); p.keyframe_insert("location",frame=f); key(p,last,f)
        for s,g in(("L",1),("R",-1)): ik(s,SEAT[s+"_Foot"].translation,V((g*-.02,-.35,1)),SEAT[s+"_Foot"].to_3x3().normalized().to_4x4(),last,f)
    print("IS",name); return A
def model(src,name,stride=.72,lift=.45,side=.55):
    """the recorded model's walk with steps a narrow skirt allows"""
    A,f0,f1=copy(src,name); base={}; last={}
    for f in range(f0,f1+1): sc.frame_set(f); base[f]={k:mat(k) for k in("Hip","L_Foot","R_Foot","L_Calf","R_Calf")}
    mid={s:sum((base[f][s+"_Foot"].translation-base[f]["Hip"].translation for f in base),V())/len(base) for s in "LR"}; z0={s:min(base[f][s+"_Foot"].translation.z for f in base) for s in "LR"}; cx=sum(base[f]["Hip"].translation.x for f in base)/len(base)
    for f in range(f0,f1+1):
        sc.frame_set(f); b=base[f]; h=b["Hip"].copy(); h.translation.z+=.035; put(pb("Hip"),AI@h); pb("Hip").keyframe_insert("location",frame=f); h=h.translation
        for s,g in(("L",1),("R",-1)): F=b[s+"_Foot"].translation; T=V((cx+(F.x-cx)*side+g*.012,h.y+mid[s].y+(F.y-h.y-mid[s].y)*stride,z0[s]+(F.z-z0[s])*lift)); ik(s,T,V((g*.05,-1,0)),b[s+"_Foot"].to_3x3().normalized().to_4x4(),last,f); fingers(s,f,last,-.2)
    print("IS",name); return A
def sula(name="sula",n=240):
    """watering a plant, made by hand: the can comes up in front, tilts, wanders over the leaves and comes level again"""
    A,f0,f1=copy("bekleme_d",name,1,n); last={}
    for c in list(A.layers[0].strips[0].channelbags[0].fcurves) if hasattr(A,"layers") and A.layers else []: 
        for k in reversed([k for k in c.keyframe_points if k.co.x>n+.5]): c.keyframe_points.remove(k)
    for f in range(f0,n+1):
        sc.frame_set(f); t=(f-1)/(n-1); up=sm(t/.16)*sm((1-t)/.16); tilt=sm((t-.20)/.10)*sm((.84-t)/.10); wx=math.sin(t*2*math.pi*1.5)*.055*tilt
        for k,a in(("Waist",2.5),("Spine01",3.),("Spine02",3.),("NeckTwist01",5.),("Head",9.)):   # she bends to it a little and looks at it
            p=pb(k); m=mat(k); o=m.translation.copy(); m=M.Translation(o)@M.Rotation(R(a*up),4,"X")@M.Rotation(R((-7. if k in("Head","NeckTwist01") else -1.5)*up),4,"Z")@M.Translation(-o)@m; put(p,AI@m); key(p,last,f)
        H=mat("R_Hand"); T=H.translation.lerp(V((-.21+wx,-.43,1.15+.015*math.sin(t*2*math.pi*3)*tilt)),up); hand("R",T,last,f,out=.10)
        # the grip: knuckles to the right side, thumb on top and forwards; tilting turns the hand forwards and down
        kn=mat("R_Hand"); F=(mat("R_Mid1").translation-kn.translation).normalized(); U=(mat("R_Index1").translation-mat("R_Pinky1").translation).normalized(); U=(U-F*U.dot(F)).normalized(); tl=R(36*tilt); F2=V((.30,-.25,-.92)).normalized(); U2=V((0,-math.cos(R(18)+tl*.0),math.sin(R(18)))); U2=M.Rotation(tl,3,"X")@U2; F2=M.Rotation(tl*.6,3,"X")@F2; U2=(U2-F2*U2.dot(F2)).normalized(); a=M((F,U,F.cross(U))).transposed(); b=M((F2,U2,F2.cross(U2))).transposed(); q=(b@a.inverted()).to_quaternion(); w=Quaternion().slerp(q,up); m=M.Translation(kn.translation)@w.to_matrix().to_4x4()@M.Translation(-kn.translation)@kn; p=pb("R_Hand"); put(p,AI@m); key(p,last,f)
        fingers("L",f,last); C0={k:v for k,v in CURL.items()}; CURL.update(Index=(48,58,34),Mid=(52,62,36),Ring=(54,62,38),Pinky=(54,60,38),Thumb=(16,24,26)); fingers("R",f,last,-1+(.38+.62*up)); CURL.update(C0)
    A.frame_range  # ends where it began
    print("IS",name,round(n/30,2),"s"); return A
def coffee(): calmer("kahve","kahve_d",.30); bring("kahve_d","L",(.038,.049,.012),(-.93,-.25,-.1),(.10,.62,.78),(0.,-.094,1.630),lambda z:sm((z-1.30)/.20))
def call():
    copy("telefon","telefon_d"); bring("telefon_d","R",(.026,.0,.030),(1,0,0),(0,0,1),(-.098,-.022,1.655),lambda z:sm((z-1.30)/.16),True); eyes=lambda C:mat("Head").translation+V((0,-.07,.085))-C
    hd=lambda v:(mat("Head")@(AM@arm.data.bones["CC_Base_Head"].matrix_local).inverted())@V(v)
    place("telefon_d","R",560,lambda k:hd((-.090,-.020,1.652)),lambda C:hd((0,0,1.66))-C,(0,.45,.9),"call"); place("mesaj","R",250,lambda k:k+(eyes(k).normalized())*.028+V((.02,-.012,0)),eyes,(0,-.6,.8),"text"); tablet_place()
def laugh(): calmer("kahkaha_otur","kahkaha_ham",.38,drink="R"); seated("kahkaha_ham","kahkaha_otur_d")
ALL=dict(kahve_d=coffee,telefon_d=call,kahve_otur_d=lambda:(coffee() if "AR_kahve_d" not in ACT else 0,onto_chair("kahve_d","kahve_otur_d")),kahkaha_otur_d=laugh,otur_d=lambda:seated("otur","otur_d","in"),kalk_d=lambda:seated("kalk","kalk_d","kalk"),yazmaya_d=lambda:seated("yazmaya","yazmaya_d"),yazmadan_d=lambda:seated("yazmadan","yazmadan_d"),alkis_otur_d=lambda:seated("alkis_otur","alkis_otur_d"),onay_otur_d=lambda:seated("onay_otur","onay_otur_d"),sohbet_otur_d=lambda:seated("sohbet_otur","sohbet_otur_d"),toplanti_d=lambda:seated("toplanti","toplanti_d"),manken=lambda:model("catwalk_m","manken"),sula=sula)
W_=[x for x in ARG if x in ALL] or list(ALL); [ALL[x]() for x in W_]
for x in("kahkaha","mesaj","tablet","dusun","merhaba","kol","boyun","sebil"):
    if x in ARG or not [y for y in ARG if y in ALL]: DONE.append(ACT["AR_"+x])
DONE[:]=[a for a in DONE if a.name!="AR_kahkaha_ham"]; bpy.data.libraries.write(Y+("hareket_ofis.blend" if len(W_)>4 else "hareket_ofis2.blend"),set(DONE),fake_user=True)
if "ver" in ARG:
    i=s_.index("    arm.animation_data.action=None; ["); j=s_.index("    for a in L:\n        for p in arm.pose.bones"); L=list(dict.fromkeys(DONE)); exec("if 1:\n"+s_[i:]) 
