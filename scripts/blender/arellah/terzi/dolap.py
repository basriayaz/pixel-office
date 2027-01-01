"""The wardrobe: dresses her in outfit N of the office set. blender -b Arellah.blend -P dolap.py -- N -> kombin_N.blend"""
import os,sys,pickle; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+"/ortak_giysi.py").read()); exec(open(HERE+"/topuk.py").read())
NO=int(sys.argv[sys.argv.index("--")+1]); UB=underwear(BP,BT); UW0=wall_of(UB,BT); objs=[]; rimsall=[]; covers=[]
arm_=np.array([any(k in b for k in("Upperarm","Forearm","Hand","Thumb","Index","Mid","Ring","Pinky","Clavicle","Elbow")) and "Toe" not in b for b in bones]); isarm=BW[:,arm_].sum(1)>.4
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
class Giysi:
    """a draped garment brought in: mesh with its place on the sheet; at() finds a pattern point on it"""
    def __init__(s,name,picture=None,rough=.9,sheen=.1,smooth=14,open_=(),turn=(),spec=.25,duz=None):
        d=pickle.load(open(Y+"d_%s.pkl"%name,"rb")); s.d=d; s.name=name; s.S=d["size"]; s.F=d["free"]; X,T,C,TP=d["X"],d["T"].copy(),d["C"].copy(),d["TP"]
        if duz:   # small ripples of the solver, ironed out below a height
            r_=np.unique(np.concatenate(rims(T,len(X)))); w=np.clip((duz[0]-X[:,2])/.12,0,1)[:,None]; w[r_]*=.0; Xs=smooth_w(X.copy(),T,duz[1]); X=X*(1-w)+Xs*w
        a=X[T]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); b=UW0[0]
        for i in range(len(d["names"])):
            m=np.where(TP==i)[0]; o=np.mean([f[j]@(a[j].mean(0)-np.array(b.find_nearest(a[j].mean(0))[0]))>0 for j in m[::17]])
            if o<.5: T[m]=T[m][:,::-1]; C[m]=C[m][:,::-1]
        s.T=T; s.C=C; s.TP=TP; UV=C.copy()
        for i,n in enumerate(d["names"]): UV[TP==i]=C[TP==i]+d["at"][n]
        s.mat=cloth(picture or name,rough,sheen); W=smooth_w(body_weights(X),T,smooth)
        if smooth>=40:   # a skirt: the two legs share it evenly from side to side
            k=np.clip((1.0-X[:,2])/.12,0,1); f=np.clip(X[:,0]/.095,-1,1); f=.5+.5*np.sin(f*np.pi/2)
            tl,tr=bones.index("CC_Base_L_Thigh"),bones.index("CC_Base_R_Thigh"); W=W*(1-k)[:,None]; c=np.clip((.66-X[:,2])/.14,0,1); c=c*c*(3-2*c)*.62; cl,cr_=bones.index("CC_Base_L_Calf"),bones.index("CC_Base_R_Calf"); W[:,tl]+=f*k*(1-c); W[:,tr]+=(1-f)*k*(1-c); W[:,cl]+=f*k*c; W[:,cr_]+=(1-f)*k*c   # the thighs carry it; the shins only at the knee
        s.M=Mesh(X.copy(),T,UV/s.S,W); s.R=rims(T,len(X)); s.side={k:list(v) for k,v in d["side"].items()}; s.X0=X
        s.mat.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=spec
    def edge(s,*keys):
        L=[]
        for k,flip in keys: l=s.side[k][::-1] if flip else s.side[k]; L+=l if not L else l[1:]
        return np.array(L)
    def turn(s,ids,deep=.014,thick=.0013,strip=.02):
        """fold an open edge inside: ids is a closed ring"""
        l=list(ids); nb=nz(s.M.N[l]); P=s.M.X[l]; t=nz(np.roll(P,-1,0)-np.roll(P,1,0)); inn=np.cross(nb,t); q=P+inn*.01; wq=wall_of(s.X0,s.T); d1=np.linalg.norm(near(wq,q)[0]-q,axis=1).mean(); d2=np.linalg.norm(near(wq,P-inn*.01)[0]-(P-inn*.01),axis=1).mean(); inn=inn if d1<d2 else -inn; inn=cyc(inn,3); turned(s.M,l,((.02)/s.S,(s.F+strip)/s.S,min(.6,s.S-.1)/s.S),deep,thick,inn)
    def ring(s,test): return next(l for l in s.R if test(s.X0[l]))
    def at(s,piece,uv):
        i=s.d["names"].index(piece); m=np.where(s.TP==i)[0]; c=s.C[m]; p=np.array(uv,float); a,b,d=c[:,0],c[:,1],c[:,2]; den=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(d[:,0]-a[:,0])*(b[:,1]-a[:,1]); v=((p[0]-a[:,0])*(d[:,1]-a[:,1])-(d[:,0]-a[:,0])*(p[1]-a[:,1]))/den; w=((b[:,0]-a[:,0])*(p[1]-a[:,1])-(p[0]-a[:,0])*(b[:,1]-a[:,1]))/den; q=np.minimum(np.minimum(v,w),1-v-w); j=q.argmax(); t=s.T[m[j]]; ba=np.clip([1-v[j]-w[j],v[j],w[j]],0,1); ba/=ba.sum(); return ba@s.M.X[t],nz(ba@s.M.N[t]),ba@s.M.W[t]
    def grid(s,P,W,close,uv):
        """rows x cols of points as part of the garment; uv(r,c) in metres on the sheet"""
        r,c=P.shape[:2]; k=s.M.add(P.reshape(-1,3),W.reshape(r*c,-1),[],[])
        for i in range(r-1):
            for j in range(c if close else c-1): e=(j+1)%c; s.M.quads.append((k+i*c+j,k+i*c+e,k+(i+1)*c+e,k+(i+1)*c+j)); s.M.quv.append([tuple(np.clip(np.array(uv(a,b)),0,s.S)/s.S) for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
        return k
    def button(s,piece,uv,r=.0055,h=.0022,col=None,lift=.0004):
        p,n,w=s.at(piece,uv); a=nz(np.cross(n,[0,0,1.])); b=np.cross(n,a); q=14; x=np.linspace(0,2*np.pi,q,endpoint=False); R=[p+n*(hh+lift)+(a*np.cos(x)[:,None]+b*np.sin(x)[:,None])*rr for rr,hh in((r,0),(r,h*.7),(r*.86,h),(r*.62,h*.75),(r*.01,h*.75))]; P=np.array(R); B_=buttons.setdefault(col or "#e9e6df",[]); B_.append((P,np.tile(w,(5,q,1))))
    def cuff(s,side,name="kol",L=.054,r=(.0290,.0275),deep=.012,strip=(.010,.060)):
        """a cuff round the wrist, over the gathered end of the sleeve"""
        l=np.array(next(q for q in s.R if set(s.side[(name+side,"cuff")])&set(q))); P=s.M.X[l]; c=P.mean(0); sd=1 if side=="L" else -1; b=lambda n:(lambda i:(BM[i]@np.append(np.array(arm.matrix_world@arm.data.bones[n].head_local),1))[:3])(bones.index(n)); ax=nz(b("CC_Base_%s_Hand"%side)-b("CC_Base_%s_Forearm"%side)); h0=(c-b("CC_Base_%s_Hand"%side))@ax; c=b("CC_Base_%s_Hand"%side)+ax*h0; d=P-c; d=d-ax*(d@ax)[:,None]; ang=np.unwrap(np.arctan2(*(d@np.stack([nz(np.cross(ax,[0,1,0])),np.cross(ax,nz(np.cross(ax,[0,1,0])))]).T).T)); e1=nz(np.cross(ax,[0,1,0])); e2=np.cross(ax,e1); n=40; o=np.linspace(0,2*np.pi,n,endpoint=False); ring=lambda r_,z:c+ax*z+(e1*np.sin(o)[:,None]*1.0+e2*np.cos(o)[:,None]*1.12)*r_
        # the sleeve's end is gathered into the cuff
        g=np.linalg.norm(s.M.X[:,None]-c,axis=2)[:,0]; near_=np.where(g<.10)[0]; z=(s.M.X[near_]-c)@ax; k=np.clip((z+.045)/.045,0,1)**1.5; v=s.M.X[near_]-c-ax*z[:,None]; rr=np.linalg.norm(v,axis=1); tgt=np.minimum(rr,r[0]-.001); s.M.X[near_]=c+ax*z[:,None]+v*((rr*(1-k)+tgt*k)/np.maximum(rr,1e-6))[:,None]
        R=[ring(r[0]-.002,.004),ring(r[0]+.0006,-.0045),ring(r[0]+.0016,-.0030),ring((r[0]+r[1])/2+.0014,L*.5),ring(r[1]+.0014,L-.001),ring(r[1]+.0004,L),ring(r[1]-.0010,L-.0010),ring(r[1]-.0010,L-deep)]; P=np.array(R); w=np.zeros((n,len(bones))); w[:,bones.index("CC_Base_%s_ForearmTwist02"%side if "CC_Base_%s_ForearmTwist02"%side in bones else "CC_Base_%s_Forearm"%side)]=1; w=np.tile(cyc(w,6),(len(R),1,1)); a,b_=strip; vv=[0,0,.04,.5,.97,1,1,.8]; s.grid(P,w,True,lambda i,j:(.02+.19*j/n,s.F+a+(b_-a)*vv[i])); covers.append((np.array([c+ax*L]),.0)); return c,ax,ring
    def band(s,z0,z1,off=.0072,thick=.0030,strip=(.068,.108),uvx=0.,rows=None,tuckin=None,n=168):
        """waistband round the body between two heights"""
        a=np.linspace(0,2*np.pi,n,endpoint=False)-np.pi/2; cen=np.array([0,.01]); rad=lambda z:cyc(np.array([(lambda h:np.hypot(h[0]-cen[0],h[1]-cen[1]) if h is not None else .12)(UWT[0].ray_cast((cen[0],cen[1],z),(math.cos(t),math.sin(t),0))[0]) for t in a])[:,None],6)[:,0]
        r0,rm,r1=rad(z0),rad((z0+z1)/2),rad(z1); X=s.X0; m=np.abs(X[:,2]-z0)<.004; q=X[m][:,:2]-cen; ang=np.arctan2(q[:,1],q[:,0]); o=np.argsort(ang); rj=np.interp((a+np.pi)%(2*np.pi)-np.pi,ang[o],np.hypot(*q[o].T),period=2*np.pi) if m.any() else r0+off; rj=cyc(np.maximum(rj,r0+off)[:,None],8)[:,0]
        pt=lambda r,z:np.c_[cen[0]+r*np.cos(a),cen[1]+r*np.sin(a),np.full(n,z)]; mid=np.maximum(rm+off,(rj+r1+off)/2*.0+rm+off); R=[(rj+.0002,z0-.014,0),(rj+.0030,z0-.007,.04),(cyc(((mid+rj*.0)+.0034)[:,None],3)[:,0],(z0+z1)/2,.5),(r1+off+.0030,z1-.0025,.95),(r1+off+.0016,z1,1),(r1+off-.0008,z1-.0012,1),(rm+off-.0012,(z0+z1)/2,.5)]; P=np.array([pt(r,z) for r,z,_ in R]); w=body_weights(pt(rm,(z0+z1)/2)); w[:,arm_]=0; w/=w.sum(1)[:,None]; w=np.tile(cyc(w,10),(len(R),1,1)); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[2][np.r_[np.arange(n),0]],axis=0),axis=1))]; a0,b0=strip; s.grid(P,w,True,lambda i,j:(uvx+sl[j]*min(1,(s.S-.03)/sl[-1]),s.F+a0+(b0-a0)*R[i][2])); s.bw=(a,cen,[(r,z) for r,z,_ in R[1:5]],w[0]); return s.bw
    def build(s,name=None):
        o=s.M.build("AR_d_"+(name or s.name),s.mat); fin(o); objs.append(o); return o
def fin(o,weld=False):
    bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
buttons={}
def flat(name,c,rough=.4,metal=0.):
    m=bpy.data.materials.get("AR_"+name) or bpy.data.materials.new("AR_"+name); m.use_nodes=True; b=m.node_tree.nodes.get("Principled BSDF"); h=[int(c[i:i+2],16)/255 for i in(1,3,5)]; b.inputs["Base Color"].default_value=(*[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in h],1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; return m
def solid(name,parts,mat):
    """small solid things (buttons, buckles): list of (rows x cols x 3, weights), closed rings"""
    V=[];W=[];Q=[];k=0
    for P,w in parts:
        r,c=P.shape[:2]; V.append(P.reshape(-1,3)); W.append(w.reshape(r*c,-1)); Q+=[(k+i*c+j,k+i*c+(j+1)%c,k+(i+1)*c+(j+1)%c,k+(i+1)*c+j) for i in range(r-1) for j in range(c)]; k+=r*c
    D=Mesh.__new__(Mesh); D.X=np.vstack(V); D.W=np.vstack(W); D.T=np.zeros((0,3),int); D.UV=np.zeros((0,3,2)); D.quads=Q; D.quv=[[(0,0)]*4 for _ in Q]; o=D.build("AR_d_"+name,mat); fin(o); objs.append(o); return o
def collar(G,ids,uw,stand=.027,fall=.044,point=.072,start=0.,u0=.02,open_=.35):
    """a shirt collar on the neck edge ids (from centre front, over her left shoulder, round the back, to centre front)"""
    P=G.M.X[ids]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=s_[-1]; m=84; u=np.linspace(start*L,(1-start)*L,m); P=np.stack([np.interp(u,s_,P[:,k]) for k in range(3)],1); N=np.stack([np.interp(u,s_,G.M.N[ids][:,k]) for k in range(3)],1); W=np.array([[np.interp(x,s_,G.M.W[ids][:,j]) for j in range(0)] for x in u[:0]]); wi=np.clip(np.searchsorted(s_,u),0,len(ids)-1); W=G.M.W[ids][wi]
    sm_=lambda A,n:[A.__setitem__(slice(1,-1),.25*A[:-2]+.5*A[1:-1]+.25*A[2:]) for _ in range(n)]; sm_(P,3); sm_(N,8); sm_(W,8); N=nz(N); T=nz(np.gradient(P,axis=0)); U=nz(np.cross(N,T)); c=np.array([0,.045,1.60]); U*=np.sign(((c-P)*U).sum(1).mean()); x=np.linspace(-1,1,m); e=np.clip((1-np.abs(x))/.34,0,1); e=e*e*(3-2*e)   # 0 at the front ends, 1 behind
    neck=nz(np.c_[P[:,0]*0+P[:,0],P[:,1]-.045,np.zeros(m)]); up=np.array([0,0,1.]); h=stand*(.18+.82*e); top=P+(U*(1-e)[:,None]+(up*.92-neck*.25)*e[:,None])*h[:,None]+N*.0015; f_=fall*e+point*(1-e); dn=nz((-up*.86+neck*.55)*e[:,None]+(N*.25+neck*[1.15,1.15,0]+np.array([0,-.10,-.75]))*(1-e)[:,None])
    R=[P-N*.0004,P+(top-P)*.5+N*.0004,top,top+neck*.0022+up*.0010,top+neck*.0050-up*.0010]
    for t in(.3,.6,.85,1.): R.append(top+neck*.0050+dn*(f_*t)[:,None])
    R=np.array(R); w0=wall_of(G.M.X[:len(G.X0)],G.T); sh=R.shape; Q=R[5:].reshape(-1,3)
    ef=np.tile(1-e,4)
    for _ in range(5): p,n,ok=near(w0,Q,.06); hh=((Q-p)*n).sum(1); k=ok&(hh<.0028); Q[k]+=n[k]*np.minimum(.0028-hh[k],.02)[:,None]; k=ok&(hh>.0060); Q[k]-=n[k]*((hh[k]-.0060)*.7*ef[k])[:,None]
    R[5:]=Q.reshape(-1,m,3)
    for _ in range(2): R[5:,1:-1]=.25*R[5:,:-2]+.5*R[5:,1:-1]+.25*R[5:,2:]
    back=R[::-1][:5]-0; nn=N*.0016; lo=np.array([R[-1]-nn*.8,R[-2]-nn,R[-3]-nn,R[-4]-nn]); A=np.concatenate([R,lo]); vv=[0,.2,.4,.45,.5,.6,.75,.9,1,1,.9,.75,.6]; G.grid(A,np.tile(W,(len(A),1,1)),False,lambda i,j:(u0+(L*.9)*j/m,G.F+.010+.050*(0 if i<2 else (vv[i]-.4)/.6 if vv[i]>=.4 else 0)))
    for j in(0,m-1):   # close the ends
        q=A[4:9,j]; q2=A[9:,j][::-1]
def neckring(G,front="on",back="arka"): return G.edge(((front,"neckL"),0),((back,"neckL"),1),((back,"neckR"),1),((front,"neckR"),0)) if False else np.array([*G.side[(front,"neckL")],*G.side[(back,"neckL")][::-1][1:],*G.side[(back,"neckR")][::-1][1:],*G.side[(front,"neckR")][1:]])
def belt(G,z,h=.026,off=.0125,col=("#4a2a18","#d8b25a"),name="kemer"):
    """a leather belt over the waistband, with a buckle in front"""
    a,cen,rows,w=G.bw; rz=lambda zz:np.array([np.interp(zz,[q[1] for q in rows],[q[0][i] for q in rows]) for i in range(len(a))]); n=len(a); pt=lambda r,zz:np.c_[cen[0]+r*np.cos(a),cen[1]+r*np.sin(a),np.full(n,zz)]; P=np.array([pt(rz(z-h/2)+o,z+v*h/2) for o,v in((.0004,-1),(.0030,-.98),(.0036,-.8),(.0038,0),(.0036,.8),(.0030,.98),(.0004,1))]); solid(name,[(P,np.tile(w,(len(P),1,1)))],flat(name+"_deri",col[0],.42)); f=np.argmin(np.abs(np.mod(a+np.pi/2+np.pi,2*np.pi)-np.pi)); y=P[3][f,1]-.0016; B_=[]
    pts=[(.017,-.017),(.017,.017),(-.017,.017),(-.017,-.017)]; C=[]
    for i in range(4): p,q=np.array(pts[i]),np.array(pts[(i+1)%4]); C+=[p*(1-t)+q*t for t in np.linspace(0,1,6,endpoint=False)]
    C=np.array(C); d=nz(C); ring=np.array([np.c_[C[:,0]+d[:,0]*r_,np.full(len(C),y-v),z+C[:,1]+d[:,1]*r_] for r_,v in((.0018,0),(.0012,.0022),(-.0012,.0022),(-.0018,0),(.0018,0))]); solid(name+"_toka",[(ring,np.tile(w[f],(5,len(C),1)))],flat(name+"_metal",col[1],.25,1.))
def shorts(mat,S,uv,ZH=.875,ZT=1.12,off=.0028):
    UN=vnorm(UB,BT); m=(BP[:,2]>ZH)&(BP[:,2]<ZT)&~isarm; t=BT[m[BT].any(1)]; u,inv=np.unique(t,return_inverse=True); P=UB[u].copy(); i=m[u]; P[:,2]=np.where(i,P[:,2],np.where(P[:,2]<1.,ZH,ZT)); P+=UN[u]*off; T=inv.reshape(-1,3); K=Mesh(P,T,np.stack([(uv[0]+(P[T][...,0]+.2)*.2)/S,(uv[1]+(P[T][...,2]-ZH)*.1)/S],2),BW[u].copy()); o=K.build("AR_d_ic_sort",mat); fin(o); objs.append(o)
def pumps(picture,rough=.18,kind="pump"):
    s=Shoe(wall); s.shell(); s.sole(); s.heel(); m=cloth(picture,rough,0); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.5; objs.extend(s.build("AR_d_ayakkabi",m)); return s
PIN=dict()
# ================= outfits
def shirt(pic="gomlek",cuffs=True):
    G=Giysi("gomlek",pic,.88,.08); ids=neckring(G); collar(G,ids,None,start=.085); zt=.062+1.402
    [G.cuff(q) for q in "LR"]; y0=G.C[(G.TP==0)][...,1].max(); ys=[1.415-.083*i for i in range(4)]
    for y in ys: G.button("on",(0,y-.0),.0050)
    s=G; return G
def k3():
    global UWT
    UWT=UW0; G=shirt(); K=Giysi("kalem","kalem",.92,.12,smooth=50,duz=(1.02,70)); K.turn(K.ring(lambda p:p[:,2].mean()<.7),.03,.0015); K.band(1.155,1.195); G.build(); K.build(); shorts(K.mat,K.S,(.05,K.F+.03)); pumps("stiletto_siyah"); return dict(skirt=("AR_d_kalem",.52),covers=[G,K],rims=[neckring(G)],legs=.62)
if os.path.exists(HERE+"/dolap2.py"): exec(open(HERE+"/dolap2.py").read())
OUTFIT={3:k3,**globals().get("OUTFIT2",{})}
heel_body(); UB=underwear(BP,BT); UW0=wall_of(UB,BT); UWT=UW0
info=OUTFIT[NO]()
for i,(c,P) in enumerate(buttons.items()): solid("dugme%d"%i if i else "dugme",P,flat("dugme_%s"%c[1:],c,.3))
# ---- her skin: own textures, hidden where the clothes cover
for i,n_ in((3,"Leg"),(1,"Body")):
    k_=bpy.data.materials["Std_Skin_Arm"].copy(); k_.name="Std_Skin_"+n_; body.data.materials[i]=k_
    for x in k_.node_tree.nodes:
        if x.type=="TEX_IMAGE" and x.image: x.image=bpy.data.images[x.image.name.replace("Arm",n_)]
N=wall[3]; cov=np.zeros(len(BP),bool)
for G in info["covers"]:
    f=wall_of(G.X0,G.T)[0]
    for i in np.where(~cov)[0]: p,q=BP[i],N[i]; o=p-q*.004; cov[i]=f.ray_cast(tuple(o),tuple(q),info.get("reach",.07))[0] is not None
rim=[G.X0[np.array(l)] for G in info["covers"] for l in G.R if not (info.get("tucked",1) and 1.09<G.X0[l][:,2].mean()<1.17)]
near_=np.min([np.linalg.norm(BP[:,None]-r[None,::2],axis=2).min(1)*(3.5 if r[:,2].mean()<.3 else 1) for r in rim],0); cov&=near_>info.get("margin",.032)
if "legs" in info: cov&=~((BP[:,2]<info["legs"])&~isarm)
bare=info.get("bare",0); cov&=~(isarm&((bare==2)|((bare==1)&(BP[:,0]>0))))   # arms that no sleeve covers
for sd in(1,-1):   # inside the shoes
    m=(BP[:,0]*sd>0)&(BP[:,2]<.03)&~isarm; zs=np.array([zsole(y) for y in BP[:,1]]); cov|=m&info.get("closed",True)&(((BP[:,1]<-.092)&(BP[:,2]<-.012))|(BP[:,2]<zs+.0005))
if info.get("boots"): cov|=(BP[:,2]<info["boots"]-.02)&~isarm
cov|=(BP[:,2]>.895)&(BP[:,2]<1.10)&~isarm
for o in list(sc.objects):
    if o.name.startswith("AR_giysi_"): bpy.data.objects.remove(o)
old=bpy.data.actions["AR_oturma"]; old.name="eski_oturma"
with bpy.data.libraries.load(Y+"giydir.blend") as (f_,t_): t_.actions=["AR_oturma"]
bpy.data.actions.remove(old); t_.actions[0].name="AR_oturma"; t_.actions[0].use_fake_user=True
mm=next(x for x in body.modifiers if x.type=="MASK"); vg=body.vertex_groups[mm.vertex_group]; ids=np.arange(len(BP)); vg.remove(ids.tolist()); vg.add(ids[cov if mm.invert_vertex_group else ~cov].tolist(),1,"REPLACE"); sc["kombin"]=NO
with bpy.data.libraries.load(Y+"hareket_etek.blend") as (f_,t_): t_.actions=["AR_oturma_e","AR_yazma_e","AR_yuruyus_e"]
for a_ in t_.actions: a_.use_fake_user=True
sc["etek"]=str(info.get("skirt","")); print("GI hidden",cov.sum())
bpy.ops.wm.save_as_mainfile(filepath=Y+"kombin_%d.blend"%NO,copy=True); print("GI done",NO,round(time.time()-t0,1))
