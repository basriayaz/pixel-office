"""Hairstyles for her: ribbons of strands that run over the head from the parting and fall by their weight.
blender -b kombin_3.blend -P sac.py -- NAME [view...] -> sac_NAME.blend (cards and scalp on the head bone) and pictures"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+"/ortak_giysi.py").read()); A_=sys.argv[sys.argv.index("--")+1:]; NAME=A_[0]; nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12); sm3=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
rng=np.random.default_rng(abs(hash(NAME))%1000 if 0 else sum(map(ord,NAME))); HB=BM[bones.index("CC_Base_Head")]; HI=np.linalg.inv(HB)
# ---- the scalp with its hairline, from her own hair
hb=bpy.data.objects.get("Hair_Base")
if hb is None:
    with bpy.data.libraries.load(os.path.expanduser("~/Documents/Arellah/Arellah.blend")) as(f,t): t.objects=["Hair_Base"]
    hb=t.objects[0]
hm=hb.data; w_=np.array(hb.matrix_world); hx=np.array([v.co[:] for v in hm.vertices])@w_[:3,:3].T+w_[:3,3]; hx=np.c_[hx,np.ones(len(hx))]@HB.T[:, :3]; mi=[m.name.split(".")[0] for m in hm.materials].index("Scalp_Transparency"); sf=[p for p in hm.polygons if p.material_index==mi]; uvl=hm.uv_layers.active.data; ST=[];SU=[]
for p in sf:
    v=list(p.vertices); u=[tuple(uvl[l].uv) for l in p.loop_indices]
    for i in range(1,len(v)-1): ST.append((v[0],v[i],v[i+1])); SU.append((u[0],u[i],u[i+1]))
ST=np.array(ST); SU=np.array(SU); oi=next(i.image for i in hm.materials[mi].node_tree.nodes if i.type=="TEX_IMAGE" and "pacity" in i.image.name); op=np.empty(oi.size[0]*oi.size[1]*4,np.float32); oi.pixels.foreach_get(op); op=op.reshape(oi.size[1],oi.size[0],4)[...,0]
def roots(n,thr=.55,dens=None,hi=9.):
    """n points spread evenly over the haired part of the scalp, with normals"""
    a=hx[ST]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); ar=np.linalg.norm(f,axis=1); k=rng.choice(len(ST),n*14,p=ar/ar.sum()); r=rng.random((n*14,2)); m=r.sum(1)>1; r[m]=1-r[m]; b=np.c_[1-r.sum(1),r]; P=np.einsum("ij,ijk->ik",b,a[k]); u=np.einsum("ij,ijk->ik",b,SU[k])%1; o=op[(u[:,1]*(op.shape[0]-1)).astype(int),(u[:,0]*(op.shape[1]-1)).astype(int)]; N=f[k]/ar[k][:,None]; N*=np.sign(((P-np.array([0,.02,1.70]))*N).sum(1))[:,None]; g=(o>thr)&(o<hi); P,N=P[g],N[g]
    if dens is not None: g=rng.random(len(P))<dens(P); P,N=P[g],N[g]
    pick=[0]; d=np.linalg.norm(P-P[0],axis=1)
    while len(pick)<min(n,len(P)): j=int(d.argmax()); pick.append(j); d=np.minimum(d,np.linalg.norm(P-P[j],axis=1))
    return P[pick],N[pick]
# ---- what the hair lies on: her body, dressed (a little thicker below the neck)
bw_=np.array([any(k in b for k in("Forearm","Hand","Thumb","Index","Mid","Ring","Pinky")) and "Toe" not in b for b in bones]); keep=(BW[:,bw_].sum(1)<.4)&(BP[:,2]>.95); SP=BP+wall[3]*(.011*sm3((1.56-BP[:,2])/.05))[:,None]; ear=(np.abs(BP[:,0])>.0745)&(BP[:,2]>1.635)&(BP[:,2]<1.735)&(BP[:,1]>-.03)&(BP[:,1]<.075); SP[ear,0]=np.sign(SP[ear,0])*(.0745+(np.abs(SP[ear,0])-.0745)*.12)   # ears flat: gathered hair passes over their root
TIGHT=wall_of(SP,BT[keep[BT].all(1)])
def hullwall():
    """for hanging hair: the head as one round shape, ears included, on top of the body"""
    import bmesh; q=BP[(BP[:,2]>1.655)&(BP[:,1]>-.062)&(np.abs(BP[:,0])<.12)]; b=bmesh.new(); [b.verts.new(v) for v in q]; g=bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS"); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.subdivide_edges(b,edges=b.edges,cuts=2,use_grid_fill=True); bmesh.ops.triangulate(b,faces=b.faces); [bmesh.ops.smooth_vert(b,verts=b.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(3)]; bmesh.ops.recalc_face_normals(b,faces=b.faces); b.verts.index_update(); HV=np.array([v.co[:] for v in b.verts]); HF=np.array([[v.index for v in f.verts] for f in b.faces]); c=HV.mean(0); f=HV[HF]; n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); HF=HF if ((f.mean(1)-c)*n).sum(1).mean()>0 else HF[:,::-1]; b.free(); T=BT[keep[BT].all(1)]; T=T[(SP[T][:,:,2].max(1)<1.665)|(SP[T][:,:,1].min(1)<-.055)]; return wall_of(np.vstack([SP,HV+0]),np.vstack([T,HF+len(SP)]))
SW=TIGHT
CX=np.array([0,.022])
def axisn(P): n=np.c_[P[:,0]-CX[0],P[:,1]-CX[1],np.zeros(len(P))]; return nz(n)
def comb(P,part,by=.25):
    """tangent direction away from the parting (a line of points from the forehead to the crown)"""
    q=np.asarray(part,float); best=np.full(len(P),9.); near_=np.zeros_like(P)
    for a,b in zip(q,q[1:]): d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); c=a+t[:,None]*d; e=np.linalg.norm(P-c,axis=1); m=e<best; best[m]=e[m]; near_[m]=c[m]
    v=P-near_; v=nz(v*np.array([1,1,.6])); v[:,1]+=by; return nz(v)
def flow(P,N,part,layer,L,step=.0065,by=.25,grav=.16,stiff=.80,cut=None,steer=None,lift=.0,rootpush=.030,face=1.):
    """strands grown step by step; layer: how far from the head each one lies; cut(p,s)->True where it ends; steer(P,D,s,i)->D"""
    n=len(P); X=P.copy(); side=np.where(P[:,0]>=part[0][0],1.,-1.); D=nz(comb(P,part,by)*.92+N*(.45+lift)); T=int(L.max()/step)+1; C=[X.copy()]; alive=np.ones(n,bool); end=np.full(n,T)
    for i in range(1,T+1):
        s=i*step; p,nn,ok=near(SW,X,.30); h=((X-p)*nn).sum(1); d=comb(X,part,by); onhead=sm3((.030-h)/.02)*sm3((X[:,2]-1.655)/.05); tg=nz(d-nn*(d*nn).sum(1)[:,None]); down=np.array([0,0,-1.]); g=grav*(1.2-.75*onhead)
        D=nz(D*stiff+tg*(.30*onhead)[:,None]+down*g[:,None])
        if face:   # nothing falls over the face: it is led round it
            q=face*sm3((.074-np.abs(X[:,0]))/.02)*sm3((-.030-X[:,1])/.025)*sm3((1.785-X[:,2])/.03)*sm3((X[:,2]-1.60)/.03); D=nz(D+np.c_[side*1.1*q,.55*q,np.zeros(n)])
        if steer: D=nz(steer(X,D,s,i))
        Y_=X+D*step; p,nn,ok=near(SW,Y_,.30); h=((Y_-p)*nn).sum(1); t=layer*sm3(s/rootpush)+.0008; m=ok&(h<t); Y_[m]+=nn[m]*(t-h)[m][:,None]; D=nz(D*.35+nz(Y_-X)*.65); X=np.where(alive[:,None],Y_,X); C.append(X.copy())
        e=alive&((s>=L)|(cut(X,s) if cut else False)); end[e]=i; alive&=~e
        if not alive.any(): break
    C=np.array(C).transpose(1,0,2); return [c[:max(e,3)+1] for c,e in zip(C,np.minimum(end,C.shape[1]-1))]
class Sac:
    def __init__(s): s.V=[];s.Q=[];s.U=[];s.k=0;s.n=0
    def card(s,c,w,col,blunt=0,seg=None,roll=0.,arch=.10,nrm=None,tip=.75,root=.7,flip=0,own=1.):
        """one ribbon along the curve c"""
        c=np.array(c,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k_=own*.0042*sm3((d-.015)/.10)[:,None]; ph=rng.uniform(0,6.3,6); l_=rng.uniform(.09,.22,3); c=c+k_*rng.uniform(.3,1.3)*np.stack([np.sin(2*np.pi*d/l_[a]+ph[a])+.5*np.sin(4.4*np.pi*d/l_[a]+ph[a+3]) for a in range(3)],1)*[1,1,.3]; roll=roll+rng.normal(0,.22)*np.sin(d[-1]*9+ph[0]) if np.ndim(roll)==0 else roll; seg=seg or int(np.clip(d[-1]/.021,5,20)); u=np.linspace(0,1,seg+1); o=np.stack([np.interp(u*d[-1],d,c[:,k]) for k in range(3)],1)
        if len(o)>4: o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
        T=nz(np.gradient(o,axis=0)); 
        if nrm is None: p,n1,ok=near(SW,o,.30); hd=sm3((o[:,2]-1.63)/.08)[:,None]; n=nz(n1*hd+axisn(o)*(1-hd))
        else: nrm=np.asarray(nrm,float); n=np.stack([np.interp(u*d[-1],d,nrm[:,k]) for k in range(3)],1) if len(nrm)==len(c) else nrm*np.ones_like(o)
        n=nz(n-T*(n*T).sum(1)[:,None])
        for _ in range(2): n[1:-1]=nz(.25*n[:-2]+.5*n[1:-1]+.25*n[2:])
        S_=np.cross(T,n); a=np.asarray(roll)*np.ones(seg+1); n2=n*np.cos(a)[:,None]+S_*np.sin(a)[:,None]; S2=np.cross(T,n2); ww=w*np.interp(u,[0,.12,.7,1],[root,1,1,tip]); s0=(.075,.075,.075,.15,.15,.22,.22,.22)[int(col)]; v0=.004+s0*(1-min(1,.012/max(d[-1],.02)/s0))   # the soft beginning is a centimetre long, whatever the length
        G=np.stack([o-S2*ww[:,None]/2,o+n2*(ww*arch)[:,None],o+S2*ww[:,None]/2],1); r=seg+1
        for i in range(seg):
            for j in range(2): s.Q.append((s.k+i*3+j,s.k+i*3+j+1,s.k+(i+1)*3+j+1,s.k+(i+1)*3+j)); f=lambda a,b:((col+(.03+.94*((1-b/2) if flip else b/2)))/8,(blunt+v0+(.994-v0)*u[a])*.5); s.U.append([f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j)])
        s.V.append(G.reshape(-1,3)); s.k+=r*3; s.n+=1
    def build(s,name):
        V=np.vstack(s.V); D=Mesh.__new__(Mesh); D.X=V; D.T=np.zeros((0,3),int); D.UV=np.zeros((0,3,2)); D.quads=s.Q; D.quv=s.U; W=np.zeros((len(V),len(bones))); z=V[:,2]; h=sm3((z-1.520)/.085); sp=sm3((1.500-z)/.09); nk=np.clip(1-h-sp,0,1); t=h+sp+nk; W[:,bones.index("CC_Base_Head")]=h/t; W[:,bones.index("CC_Base_NeckTwist01")]=nk/t; W[:,bones.index("CC_Base_Spine02")]=sp/t; D.W=W; o=D.build("AR_sac_"+name,hairmat()); print("SA",name,"cards",s.n,"tris",len(s.Q)*2,flush=True); return o
COLOR=dict(kestane=(.100,.047,.024),siyah=(.018,.014,.013),kumral=(.27,.155,.075),sari=(.62,.43,.22),kizil=(.26,.065,.022),platin=(.80,.70,.55))
def hairmat(c="kestane"):
    m=bpy.data.materials.get("AR_sac") or bpy.data.materials.new("AR_sac"); m.use_nodes=True; t=m.node_tree; [t.nodes.remove(x) for x in list(t.nodes)]; N=lambda k:t.nodes.new("ShaderNode"+k); b=N("BsdfPrincipled"); o=N("OutputMaterial"); t.links.new(b.outputs[0],o.inputs[0])
    def img(k,cs): i=N("TexImage"); i.image=bpy.data.images.load(Y+"sac_%s.png"%k,check_existing=True); i.image.name="sac_"+k; i.image.colorspace_settings.name=cs; return i
    r=img("renk","sRGB"); a=img("alfa","Non-Color"); x=N("Mix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; x.inputs[7].default_value=(*[min(1,1.75*q) for q in COLOR[c]],1); t.links.new(r.outputs[0],x.inputs[6]); t.links.new(x.outputs[2],b.inputs["Base Color"]); t.links.new(a.outputs[0],b.inputs["Alpha"]); b.inputs["Roughness"].default_value=.42; b.inputs["Specular IOR Level"].default_value=.42; b.inputs["Anisotropic"].default_value=.7; m.surface_render_method="DITHERED"; return m
def partline(pt,n,both=True,span=.010):
    """roots set close along the parting, on both sides of it"""
    q=np.array(pt); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,1.,n)*d[-1]; o=np.stack([np.interp(u,d,q[:,k]) for k in range(3)],1); o=np.vstack([o+[e,0,0] for e in((.0012,-.0012) if both else (.0,))]); o[:,0]+=np.sign(o[:,0]-np.interp(o[:,1],q[:,1],q[:,0]))*rng.uniform(0,span,len(o)); p,nn,ok=near(wall,o+[0,0,.03],.1); return p,nn
def scalp(name):
    """the scalp cap goes along, in the colour of the hair"""
    a=hx[ST]; uv=SU.copy()
    for _ in range(2): mid=lambda A:(A[:,[0,1,2]]+A[:,[1,2,0]])/2; ma,mu=mid(a),mid(uv); sp=lambda A,M:np.concatenate([np.stack([A[:,0],M[:,0],M[:,2]],1),np.stack([M[:,0],A[:,1],M[:,1]],1),np.stack([M[:,2],M[:,1],A[:,2]],1),M]); a,uv=sp(a,ma),sp(uv,mu)
    P=a.reshape(-1,3); u,inv=np.unique(P.round(6),axis=0,return_inverse=True); p,n,ok=near(wall,u,.05); u=p+n*float(os.environ.get('DIP','.0016')); T=inv.reshape(-1,3); q=u[T]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); g=np.linalg.norm(f,axis=1)>1e-10; T,uv=T[g],uv[g]; fl=(f[g]*n[T[:,0]]).sum(1)<0; T[fl]=T[fl][:,::-1]; uv[fl]=uv[fl][:,::-1]
    D=Mesh(u,T,uv,np.eye(len(bones))[np.full(len(u),bones.index("CC_Base_Head"))]); m=bpy.data.materials.new("AR_sacdip"); m.use_nodes=True; t=m.node_tree; b=t.nodes["Principled BSDF"]; i=t.nodes.new("ShaderNodeTexImage"); i.image=oi; t.links.new(i.outputs[0],b.inputs["Alpha"]); c=COLOR["kestane"]; b.inputs["Base Color"].default_value=(c[0]*.55,c[1]*.55,c[2]*.55,1); b.inputs["Roughness"].default_value=.8; m.surface_render_method="DITHERED"; return D.build("AR_sac_dip",m)
def wave(c,A,lam,ph,s0=.07,grow=.10,norm=.55,lay=.008):
    """a wave down the strand: sideways and in and out, growing away from the root"""
    c=np.asarray(c,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; m=max(12,int(d[-1]/min(.012,lam/7))); u=np.linspace(0,d[-1],m); o=np.stack([np.interp(u,d,c[:,k]) for k in range(3)],1); T=nz(np.gradient(o,axis=0)); n=axisn(o); n=nz(n-T*(n*T).sum(1)[:,None]); S_=np.cross(T,n); g=A*sm3((u-s0)/grow); q=2*np.pi*u/lam+ph; o=o+S_*(g*np.sin(q))[:,None]+n*(g*norm*np.cos(q))[:,None]; p,nn,ok=near(SW,o,.10); h=((o-p)*nn).sum(1); k=ok&(h<lay)&(u>.01); o[k]+=nn[k]*(lay*sm3(u/.03)-h).clip(0)[k][:,None]; return o
def swell(c,A,lam,top=1.700,run=.10,ph=0.,norm=.7,lay=.008,turnw=.9):
    """big waves that neighbouring strands share: the phase goes with the height, not with the strand"""
    c=np.asarray(c,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; m=max(12,int(d[-1]/min(.013,lam/9))); u=np.linspace(0,d[-1],m); o=np.stack([np.interp(u,d,c[:,k]) for k in range(3)],1); n=axisn(o); S_=np.c_[-n[:,1],n[:,0],np.zeros(m)]; an=np.arctan2(o[:,0]-CX[0],o[:,1]-CX[1]); g=A*sm3((top-o[:,2])/run)*sm3((u-.03)/.06); q=2*np.pi*(top-o[:,2])/lam+turnw*an+ph; o=o+S_*(g*np.sin(q))[:,None]+n*(g*norm*(1+np.cos(q))*.6)[:,None]; p,nn,ok=near(SW,o,.10); h=((o-p)*nn).sum(1); k=ok&(h<lay)&(u>.01); o[k]+=nn[k]*(lay*sm3(u/.03)-h).clip(0)[k][:,None]; return o
def cols(n,mix):
    """which kind of card: weights for dense, medium, thin, single"""
    k=rng.choice(4,n,p=np.array(mix)/sum(mix)); return np.array([[rng.integers(0,3),rng.integers(3,5),rng.integers(5,7),7][q] for q in k])
exec(open(HERE+"/sac_modeller.py").read())
for o in list(sc.objects):
    if o.name in("Bang","Real_Hair","Bun") or o.name.startswith("Hair_Base"): bpy.data.objects.remove(o)
H=Sac(); MODEL[NAME](H);
for m_ in bpy.data.materials:   # eyebrows in the hair's colour
    if m_.name.startswith('Female_Angled') and m_.use_nodes:
        t=m_.node_tree; b=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if b: [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*[q*.8 for q in COLOR['kestane']],1)
objs=[H.build(NAME),scalp(NAME)]
bpy.ops.wm.save_as_mainfile(filepath=Y+"sac_%s.blend"%NAME,copy=True)
if A_[1:]:
    act=bpy.data.actions["AR_bekleme"]; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]; sc.frame_set(30); h=(arm.matrix_world@arm.pose.bones["CC_Base_Head"].matrix).translation; cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_percentage=100; LOW_=float(os.environ.get("BOY",".46"))
    for v in A_[1:]:
        d=V(dict(on=(0,-1,.02),capraz=(-.75,-1,.05),yan=(-1,-.02,.02),sol=(1,-.02,.02),arka=(0,1,.05),ust=(0,-.55,1))[v]).normalized(); t=V((h.x,h.y,h.z+.155-LOW_/2+.105)); sc.render.resolution_x=520; sc.render.resolution_y=640; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24; cam.location=t+d*(LOW_*85/24); cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=Y+"c_%s_%s.png"%(NAME,v); bpy.ops.render.render(write_still=True)
print("SA done",NAME,round(time.time()-t0,1))
