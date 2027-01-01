"""Office motions made by hand, to the real measures of cup, keyboard and mouse. blender -b kombin_3.blend -P elle.py -- [NAME...] [ver] -> hareket_elle_<first name>.blend, FBX aktarim/A_<name>.fbx
World height in the game = height here + 6.74 cm (the heel)."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); t_=open(HERE+"/isle.py").read(); exec(compile(t_[:t_.index("W_=[x for x")],"isle.py","exec"))
if "AR_sohbet_otur_d" not in ACT or "AR_toplanti_d" not in ACT:
    with bpy.data.libraries.load(Y+"hareket_ofis.blend") as(f,t): t.actions=[a for a in f.actions if a in("AR_sohbet_otur_d","AR_toplanti_d","AR_kahkaha_otur_d")]
pi=math.pi; HAND=.0674; Qn=Quaternion
def start(base,name,n):
    """n frames of a quiet base clip"""
    A,f0,f1=copy(base,name); assert f1>=n,(base,f1,n); cb=A.layers[0].strips[0].channelbags[0]
    for c in cb.fcurves:
        for k in reversed([k for k in c.keyframe_points if k.co.x>n+.5]): c.keyframe_points.remove(k)
    return A
def bend(f,last,**W):
    """turn parts of the spine by (forwards, to her left, tilt) degrees around their own place"""
    for k in("Waist","Spine01","Spine02","NeckTwist01","Head"):
        if k in W:
            a,y,r=W[k]; p=pb(k); m=mat(k); o=m.translation.copy(); put(p,AI@(M.Translation(o)@M.Rotation(R(a),4,"X")@M.Rotation(R(y),4,"Z")@M.Rotation(R(r),4,"Y")@M.Translation(-o)@m)); key(p,last,f)
def arm_(s,T,pole,last,f):
    """wrist to T with the elbow towards pole"""
    u,e,h=mat(s+"_Upperarm"),mat(s+"_Forearm"),mat(s+"_Hand"); S,E,H=u.translation,e.translation,h.translation; l1,l2=(E-S).length,(H-E).length; d=T-S; L=min(d.length,(l1+l2)*.985); d.normalize(); T=S+d*L; x=(l1*l1-l2*l2+L*L)/(2*L); hh=max(l1*l1-x*x,0)**.5; po=V(pole); po=(po-d*po.dot(d)).normalized(); N=S+d*x+po*hh
    for k,m in(("Upperarm",turn(u,S,E-S,N-S,S)),("Forearm",turn(e,E,H-E,T-N,N))): p=pb(s+"_"+k); put(p,AI@m); key(p,last,f)
def palm(s,F2,N2):
    """the turned hand: fingers along F2, palm towards N2"""
    F,U,N,k=grip(s); F2=V(F2).normalized(); N2=V(N2); N2=(N2-F2*N2.dot(F2)).normalized(); sg=1 if F.cross(U).dot(N)>0 else -1; U2=N2.cross(F2)*sg   # from U = (N x F)*sg of the resting hand
    b1=M((F,U,N)).transposed(); b2=M((F2,U2,N2)).transposed(); q=b2@b1.inverted(); assert q.determinant()>0; return q,k
def setarm(s,T,F2,N2,pole,w,last,f):
    """w: 0 = as the quiet clip has it, 1 = wrist at T, hand turned"""
    h=mat(s+"_Hand"); el=(mat(s+"_Forearm").translation-mat(s+"_Upperarm").translation); q,_=palm(s,F2,N2); hh=(AM@arm.data.bones["CC_Base_%s_Hand"%s].matrix_local).to_3x3().normalized(); cur=h.to_3x3().normalized().to_quaternion(); want=(q@hh).to_quaternion()
    if cur.dot(want)<0: want=-want
    po=el.normalized().lerp(V(pole).normalized(),w); arm_(s,h.translation.lerp(V(T),w),po,last,f); m=cur.slerp(want,w).to_matrix().to_4x4(); m.translation=mat(s+"_Hand").translation; p=pb(s+"_Hand"); put(p,AI@m); key(p,last,f)
def curl(s,f,last,C):
    C0=dict(CURL); CURL.clear(); CURL.update(C); fingers(s,f,last); CURL.clear(); CURL.update(C0)
mix=lambda A,B_,w:{k:tuple(a+(b-a)*w for a,b in zip(A[k],B_[k])) for k in A}; REST=dict(CURL)
OPEN=dict(Index=(6,8,5),Mid=(8,10,6),Ring=(10,12,8),Pinky=(12,13,8),Thumb=(4,8,8)); SOFT=dict(Index=(14,18,10),Mid=(18,22,12),Ring=(21,24,14),Pinky=(22,24,14),Thumb=(6,12,12))
def spot(s,F2,N2,P,thing):
    """wrist place so that the point `thing` (palm outwards, towards the index, along the fingers; from the middle knuckle) lies at P"""
    q,k=palm(s,F2,N2); F,U,N,_=grip(s); return V(P)-q@(k+N*thing[0]+U*thing[1]+F*thing[2])
def skin_y(x,z):
    """how far forward chest or belly come at this height, clothes too"""
    g=bpy.context.evaluated_depsgraph_get(); best=9
    for o in sc.objects:
        if o.type!="MESH" or not (o.name=="CC_Base_Body" or o.name.startswith("AR_d_")): continue
        e=o.evaluated_get(g); i=e.matrix_world.inverted(); a=i@V((x,-1,z)); b=i@V((x,1,z)); ok,p,_,_=e.ray_cast(a,(b-a).normalized())
        if ok: best=min(best,(e.matrix_world@p).y)
    return best
def done(name,n): print("EL",name,round((n-1)/30,2),"s")
def gul(n=120):
    """laughing: she leans back a little, a hand on her chest, the other arm across the waist, shoulders shaking, then bends forward"""
    start("bekleme_d","kahkaha_d",n); last={}; sc.frame_set(1); y1,y2=skin_y(0.,1.36),skin_y(.02,1.08); c0=mat("Spine02").inverted(); w0=mat("Waist").inverted(); print("EL chest",round(y1,3),"waist",round(y2,3))
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; T=(n-1)/30; up=sm(t/.55)*sm((T-t)/.6); sh=math.sin(2*pi*4.6*t)*up*sm((T-.5-t)/.8); back=sm(t/.5)*sm((1.75-t)/.6); fw=sm((t-1.35)/.6)*sm((T-t)/.8)
        bend(f,last,Waist=(-3*back+4*fw,0,2*up),Spine01=(-3*back+5*fw+.5*sh,2*up,1*up),Spine02=(-2*back+4*fw+.8*sh,3*up,1*up),NeckTwist01=(-5*back+3*fw+.8*sh,4*up,-3*up),Head=(-7*back+5*fw+1.0*sh,5*up,-5*up))
        for s,g in(("L",1),("R",-1)):
            p=pb(s+"_Clavicle"); m=mat(s+"_Clavicle"); o=m.translation.copy(); put(p,AI@(M.Translation(o)@M.Rotation(R(-g*(1.2+.9*sh)*up),4,"Y")@M.Translation(-o)@m)); key(p,last,f)
        ch=mat("Spine02")@c0; wa=mat("Waist")@w0; r3=ch.to_3x3().normalized(); q3=wa.to_3x3().normalized()
        F2,N2=V((.80,.10,.60)),V((.10,1,-.10)); P=ch@V((-.005,y1-.012,1.365)); setarm("R",spot("R",r3@F2,r3@N2,P,(.014,0,.03)),r3@F2,r3@N2,(-.75,-.1,-1),up,last,f); curl("R",f,last,mix(REST,SOFT,up))
        F2,N2=V((-.97,-.08,.10)),V((-.10,1,0)); P=wa@V((-.045,y2-.02,1.085)); setarm("L",spot("L",q3@F2,q3@N2,P,(.016,0,.02)),q3@F2,q3@N2,(.8,.1,-.8),up,last,f); curl("L",f,last,mix(REST,SOFT,up))
    done("kahkaha_d",n)
def selam(n=90):
    """a small friendly wave beside the shoulder"""
    start("bekleme_d","selam_d",n); last={}
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; T=(n-1)/30; up=sm(t/.55)*sm((T-t)/.6); wv=math.sin(2*pi*2.1*(t-.45))*sm((t-.4)/.25)*sm((T-.55-t)/.3)
        bend(f,last,Spine01=(0,0,1.5*up),Spine02=(0,-2*up,1.5*up),NeckTwist01=(0,0,2*up),Head=(-1.5*up+1.5*math.sin(pi*min(1,t/1.2)),0,5*up))
        F2=V((math.sin(R(-8+17*wv)),-.16,math.cos(R(-8+17*wv)))); setarm("R",V((-.335+.020*wv,-.215,1.435)),F2,(.12,-1,-.05),(-.45,.25,-1),up,last,f); curl("R",f,last,mix(REST,OPEN,up))
    done("selam_d",n)
def alkis(n=108):
    """light clapping in front of the chest, elbows by the side"""
    start("oturma_e","alkis_d",n); last={}
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; T=(n-1)/30; up=sm(t/.5)*sm((T-t)/.55); g=.5+.5*math.cos(2*pi*3.2*(t-.5)); g=g**.8; bend(f,last,Spine02=(-2*up,0,0),NeckTwist01=(0,0,1.5*up),Head=(-3*up,0,4*up))
        C=V((.015,-.285,.915)); NL=V((-.72,.10,.60)).normalized(); FL=V((-.30,-.62,.62)); NR=-NL; FR=V((.34,-.60,.66)); gap=.010+.060*g
        setarm("L",spot("L",FL,NL,C-NL*.004*g,(.012,0,0)),FL,NL,(.55,.25,-1),up,last,f); setarm("R",spot("R",FR,NR,C+NL*gap,(.012,0,0)),FR,NR,(-.55,.25,-1),up,last,f); [curl(s,f,last,mix(REST,OPEN,up)) for s in "LR"]
    done("alkis_d",n)
def onay(n=84):
    """she agrees: two soft nods, a smile, one open hand"""
    start("oturma_e","onay_d",n); last={}
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; T=(n-1)/30; up=sm(t/.45)*sm((T-t)/.5); nd=max(0,math.sin(2*pi*1.25*(t-.35)))*(t>.35)*(t<1.95)*(1-.25*t); h=sm((t-.15)/.45)*sm((T-.25-t)/.5)
        bend(f,last,Spine01=(1.5*up,0,0),Spine02=(2*up+1.2*nd,0,0),NeckTwist01=(4*nd,0,1*up),Head=(-2*up+9*nd,0,4*up)); setarm("R",V((-.215,-.315,.845+.008*nd)),(.10,-1,.18),(.42,-.05,.9),(-.5,.25,-1),h,last,f); curl("R",f,last,mix(REST,SOFT,h))
    done("onay_d",n)
CUP=(.050,.0,.020); WRAP=dict(Index=(36,46,26),Mid=(40,48,28),Ring=(43,50,30),Pinky=(46,50,30),Thumb=(-6,16,20))
def wrap(s,axis,at,rad,C):
    """bend finger after finger round a cylinder: every joint ends on its surface"""
    C={k:list(v) for k,v in C.items()}; L={"Index":.0,"Mid":0,"Ring":0,"Pinky":0}
    for k in L:
        for i in range(3):
            lo,hi=0.,80.
            for _ in range(9):
                C[k][i]=(lo+hi)/2; curl(s,1,{},{q:tuple(v) for q,v in C.items()}); B.update(); p=AM@pb("%s_%s%d"%(s,k,i+1)).tail; d=p-at; d=(d-axis*d.dot(axis)).length
                if d>rad: lo=C[k][i]
                else: hi=C[k][i]
    print("EL wrap",{k:[round(x) for x in v] for k,v in C.items()}); return {k:tuple(v) for k,v in C.items()}
def kahve(name="kahve_d",n=270):
    """a cup in the right hand, upright at chest height, one unhurried sip, the cup tilts only at the lips"""
    start("bekleme_d",name,n); last={}; hr=(AM@arm.data.bones["CC_Base_Head"].matrix_local).inverted()
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; up=sm((t-1.6)/1.1)*sm((6.0-t)/1.2); tl=sm((t-2.5)/.6)*sm((4.9-t)/.6); q=R(8*up+34*tl); bend(f,last,NeckTwist01=(1*up-2*tl,0,0),Head=(3*up-7*tl,0,2*(1-up)))
        hd=mat("Head")@hr; mouth=hd@V((0,-.098,1.632)); A_=V((0,math.sin(q),math.cos(q))); near=V((0,math.cos(q),-math.sin(q))); sip=mouth-A_*.050-near*.038+V((0,-.030*(1-tl),-.012*(1-tl))); carry=V((-.125,-.285,1.135+.004*math.sin(t*1.4))); C=carry.lerp(sip,up)+V((0,-.05*math.sin(pi*up),0)); ax=V((0,.06,1)).lerp(A_,up).normalized()
        N2=V((.62,.78,0)).lerp(V((.30,.95,0)),up); N2=(N2-ax*N2.dot(ax)).normalized(); F2=N2.cross(ax); setarm("R",spot("R",F2,N2,C,CUP),F2,N2,(-.55,.30,-1),1.,last,f); 
        if f==1: W_R=wrap("R",ax,C,.0375+.0085,dict(WRAP,Thumb=(2,10,18)))
        curl("R",f,last,W_R)
    done(name,n)
def kahve_otur(): onto_chair("kahve_d","kahve_otur_d")
KEYZ=.80-HAND; KY=-.490
def yazma(n=495):
    """typing with the fingertips on the keys; now and then the right hand goes to the mouse, clicks and comes back"""
    start("yazma_e","yazma_d",n); last={}; import random; rn=random.Random(4); K=("Index","Mid","Ring","Pinky"); FL,FR=V((-.16,-1,-.10)),V((.16,-1,-.10)); NL,NR=V((-.10,-.08,-1)),V((.10,-.08,-1)); TY=dict(Index=(20,42,26),Mid=(24,44,26),Ring=(25,44,26),Pinky=(20,40,24),Thumb=(0,14,14)); MO=dict(Index=(8,26,16),Mid=(8,28,16),Ring=(16,34,20),Pinky=(20,36,20),Thumb=(-4,14,14))
    tip=lambda s,k:(AM@pb("%s_%s3"%(s,k)).tail)
    def fit(s,F2,N2,C,goal,wrist):
        """finger bends and wrist so that every tip has its height and index and middle lie at the goal"""
        C={k:list(v) for k,v in C.items()}; sc.frame_set(1); T=V(wrist); l={}
        for _ in range(7):
            setarm(s,T,F2,N2,(.5 if s=="L" else -.5,.3,-1),1.,l,1); curl(s,1,l,{k:tuple(v) for k,v in C.items()})
            for k in K: C[k][0]=max(-12,min(60,C[k][0]+D((tip(s,k).z-goal[1][k])/.085)))
            m=(tip(s,"Index")+tip(s,"Mid"))/2; T+=V((goal[0][0]-m.x,goal[0][1]-m.y,0))
        print("EL fit",s,"wrist",[round(v,3) for v in T],"tips cm",{k:[round(100*v,1) for v in tip(s,k)] for k in K}); return T,{k:tuple(v) for k,v in C.items()}
    z={k:KEYZ+.005 for k in K}; TL,CL=fit("L",FL,NL,TY,((.058,KY-.004),z),(.09,-.35,KEYZ+.062)); TR,CR=fit("R",FR,NR,TY,((-.058,KY-.004),z),(-.09,-.35,KEYZ+.062))
    zm=dict(Index=.812-HAND+.004,Mid=.812-HAND+.004,Ring=.790-HAND+.004,Pinky=.784-HAND+.003); FM=V((.06,-1,-.06)); TM,CM=fit("R",FM,NR,MO,((-.288,KY-.040),zm),(-.28,-.36,.812-HAND+.050))
    go=lambda t:sm((t-7.)/.55)*sm((12.6-t)/.55); hit={s:{k:[] for k in K} for s in "LR"}; t=.2
    while t<n/30-.25: s=rn.choice("LR"); k=rn.choices(K,(5,4,3,1.5))[0]; hit[s][k].append(t); t+=rn.choice((.10,.12,.15,.19,.34) if rn.random()<.93 else (.7,))
    click=[8.5,9.6,9.85,11.3]
    for f in range(1,n+1):
        sc.frame_set(f); t=(f-1)/30; w=go(t); bump=math.sin(pi*w)
        for s,T0,F2,N2,C0 in(("L",TL,FL,NL,CL),("R",TR,FR,NR,CR)):
            C={k:list(v) for k,v in C0.items()}; on=1-w if s=="R" else 1-.85*w   # the left hand waits while the mouse works
            for k in K:
                for h in hit[s][k]:
                    a=(t-h)/.16
                    if -1<a<1: C[k][0]-=11*(.5+.5*math.cos(pi*a))*(1 if a<0 else .6)*on
            dr=V((.010*math.sin(t*1.7+(s=="L")),.006*math.sin(t*2.3),.0015*math.sin(t*5)+.002))*on; T=T0+dr
            if s=="R":
                mm=V((.004*math.sin(t*2.2),.005*math.sin(t*1.5+1),0)); C={k:[a+(b-a)*w for a,b in zip(C[k],CM[k])] for k in C}; T=T.lerp(TM+mm,w)+V((0,0,.035*bump)); F2=F2.lerp(FM,w); C["Index"][0]+=sum(5*max(0,1-abs(t-c)/.07) for c in click)*w
            setarm(s,T,F2,N2,(.5 if s=="L" else -.5,.3,-1),1.,last,f); curl(s,f,last,{k:tuple(v) for k,v in C.items()})
    done("yazma_d",n)
def level(src,name,to=1.,yaw=1.,keep=.55):
    """the same clip with the eyes on the person she talks to, not on the floor"""
    A,f0,f1=copy(src,name); hr=(AM@arm.data.bones["CC_Base_Head"].matrix_local).inverted(); last={}; P={}
    for f in range(f0,f1+1): sc.frame_set(f); d=(mat("Head")@hr).to_3x3().normalized()@V((0,-1,0)); P[f]=(D(math.asin(d.z)),D(math.atan2(d.x,-d.y)))
    for f in range(f0,f1+1):
        sc.frame_set(f); p,y=P[f]; want=to+max(-7,min(7,(p+15)*keep)); dp,dy=want-p,y*(yaw-1)
        for k,w in(("NeckTwist01",.4),("Head",.6)):
            x=pb(k); m=mat(k); o=m.translation.copy(); a=R(y+dy*w); side=V((math.cos(a),math.sin(a),0)); put(x,AI@(M.Translation(o)@M.Rotation(R(dy*w),4,"Z")@M.Rotation(R(-dp*w),4,side)@M.Translation(-o)@m)); key(x,last,f)
    Z=[]; 
    for f in range(f0,f1+1,40): sc.frame_set(f); d=(mat("Head")@hr).to_3x3().normalized()@V((0,-1,0)); Z.append((round(D(math.asin(d.z))),round(D(math.atan2(d.x,-d.y)))))
    print("EL",name,"pitch,yaw now",Z[::4])
E_ALL=dict(kahkaha_d=gul,selam_d=selam,alkis_d=alkis,onay_d=onay,kahve_d=kahve,kahve_otur_d=lambda:("kahve_d" in W_ or kahve(),kahve_otur()),yazma_d=yazma,sohbet_d=lambda:level("sohbet_otur_d","sohbet_d",1.,.55),toplanti_e=lambda:level("toplanti_d","toplanti_e",-1.,.9)); W_=[x for x in ARG if x in E_ALL] or list(E_ALL); [E_ALL[x]() for x in W_]; DONE[:]=[a for a in DONE if a.name[3:] in W_]; bpy.data.libraries.write(Y+"hareket_elle_%s.blend"%W_[0],set(DONE),fake_user=True)
if "ver" in ARG:
    i=s_.index("    arm.animation_data.action=None; ["); L=list(dict.fromkeys(DONE)); exec("if 1:\n"+s_[i:])
