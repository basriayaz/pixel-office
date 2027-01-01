"""Second outfit: ribbed crop top, pleated tennis skirt with shorts, socks (and shoes from ayakkabi.py). -> tenis.blend"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+"/ortak_giysi.py").read())
UB=underwear(BP,BT); UN=vnorm(UB,BT)
def region(mask,offs,clamp):
    """part of the body surface as thin cloth: triangles touching the mask, their outer corners brought to the edge plane"""
    t=BT[mask[BT].any(1)]; u,inv=np.unique(t,return_inverse=True); P=UB[u].copy(); P=clamp(P,mask[u]); P+=UN[u]*offs; return P,inv.reshape(-1,3),BW[u].copy(),u
arm_=np.array([any(k in b for k in("Upperarm","Forearm","Hand","Thumb","Index","Mid","Ring","Pinky","Clavicle","Elbow")) and "Toe" not in b for b in bones]); isarm=BW[:,arm_].sum(1)>.4
# ---- crop top
def top(name,mat,size,hemturn):
    Z,X,T,C,TP=load(name); UV=C.copy()
    for i in range(4): m=TP==i; UV[m]=C[m]+((.52*i+.26,.44-1.06) if i<2 else (.32*(i-2)+.16,.20))
    W=smooth_w(body_weights(X),T,14); S=Mesh(X.copy(),T,UV/size,W); R=rims(T,len(X)); print("GI rims",[len(l) for l in R]); nk=max(R,key=lambda l:X[l][:,2].mean()-9*abs(X[l][:,0].mean())); hm=min(R,key=lambda l:X[l][:,2].mean())
    for l in R:
        if l is nk: continue
        if l is hm: turned(S,l,(.0,.30/size,.62/size),.016,.0014,np.array([0,0,1.])); continue
        sg=np.sign(X[l][:,0].mean()); c=X[l].mean(0); far=X[(np.sign(X[:,0])==sg)&(np.linalg.norm(X-c,axis=1)<.075)].mean(0)-c; turned(S,l,(.0,.036/size,.27/size),.016,.0012,far/np.linalg.norm(far))
    l=np.array(nk); n=len(l); P=cyc(X[l],6); S.X[l]=P; nn=cyc(S.N[l],10); nn/=np.linalg.norm(nn,axis=1)[:,None]; tg=np.roll(P,-1,0)-np.roll(P,1,0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=np.cross(nn,tg); cc=P.mean(0); up*=np.sign(((cc-P)*up).sum(1).mean()); up=cyc(up,10); up/=np.linalg.norm(up,axis=1)[:,None]
    ks=[(l,0)]; bwn=cyc(W[l],6); s_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]
    for h,q,v in((-.0010,.0013,.0),(.0020,.0021,.18),(.0075,.0021,.5),(.0130,.0014,.85),(.0143,.0002,1),(.0125,-.0012,1.1),(.002,-.0016,1.6)): ks.append((S.add(P+up*h+nn*q,bwn,[],[])+np.arange(n),v))
    for (p,v0),(q,v1) in zip(ks,ks[1:]):
        for i in range(n): j=(i+1)%n; S.quads.append((int(p[i]),int(p[j]),int(q[j]),int(q[i]))); S.quv.append([((.665+(x*.7)%.36)/size,(.05+.02*v)/size) for x,v in((s_[i],v0),(s_[i]+(s_[i+1]-s_[i]),v0),(s_[i]+(s_[i+1]-s_[i]),v1),(s_[i],v1))])
    return S,[X[np.array(l)] for l in R]
S,croprims=top("crop",None,1.04,True); mc=cloth("crop",.90,.15); objs=[S.build("AR_tenis_Crop",mc)]
# ---- her own skin again on the legs and the waist
for i,n_ in((3,"Leg"),(1,"Body")):
    k_=bpy.data.materials["Std_Skin_Arm"].copy(); k_.name="Std_Skin_"+n_; body.data.materials[i]=k_
    for x in k_.node_tree.nodes:
        if x.type=="TEX_IMAGE" and x.image: x.image=bpy.data.images[x.image.name.replace("Arm",n_)]
# ---- socks, on the crop's ribbed cloth
ZS=.232
zk=np.r_[.050,.062,.074,.086,.098,.112,.128,.145,.162,.180,.198,.212,.222,ZS]; nk=64; ak=np.linspace(0,2*np.pi,nk,endpoint=False)+np.pi/2   # rings from the foot up to the cuff; the seam of the picture is at the back
for sd,sg in(("L",1),("R",-1)):
    cz=lambda z:np.array([sg*np.interp(z,[.05,.09,.25],[.077,.077,.078]),np.interp(z,[.05,.09,.13,.25],[.004,.001,.004,.010])]); G=[]
    for z in zk:
        c_=cz(z); r=[]
        for t in ak:
            h=wall[0].ray_cast((c_[0],c_[1],z),(math.cos(t),math.sin(t),0))[0]; r.append(np.hypot(h[0]-c_[0],h[1]-c_[1]) if h is not None else np.nan)
        r=np.array(r); r=np.where(np.isfinite(r)&(r<.075),r,np.nan); r=np.where(np.isfinite(r),r,np.nanmedian(r)); lim=np.interp(z,[.05,.09,.10],[.046,.050,.075]); r=cyc(np.minimum(r,lim)[:,None],2)[:,0]+.0024; el_=1/np.sqrt((np.cos(ak)/.0285)**2+(np.sin(ak)/np.where(np.sin(ak)>0,.041,.036))**2); kz=np.clip((z-.078)/.026,0,1); r=np.minimum(r,el_*(1-kz)+np.maximum(r,el_)*kz);   # inside the shoe's opening
        G.append(np.c_[c_[0]+r*np.cos(ak),c_[1]+r*np.sin(ak),np.full(nk,z)])
    G=np.array(G); G[1:-1]=.25*G[:-2]+.5*G[1:-1]+.25*G[2:]; c_=np.r_[cz(ZS),0]; rd=G[-1]-c_; rd[:,2]=0; rd/=np.linalg.norm(rd,axis=1)[:,None]; G=np.concatenate([G,[G[-1]+[0,0,.0012]-rd*.0006,G[-1]+[0,0,.0006]-rd*.0018,G[-1]-[0,0,.012]-rd*.0020]],0); nr=len(G); K=Mesh.__new__(Mesh); K.X=G.reshape(-1,3); K.T=np.zeros((0,3),int); K.UV=np.zeros((0,3,2)); K.quads=[];K.quv=[]; vz=np.r_[zk,ZS+.001,ZS+.002,ZS+.012]
    for r in range(nr-1):
        for c in range(nk): d=(c+1)%nk; f=[(r,c,c),(r,d,c+1),(r+1,d,c+1),(r+1,c,c)]; f=f if sg>0 else f; K.quads.append(tuple(a*nk+b for a,b,_ in f)); K.quv.append([((.02+.30*(sg<0)+.0034*64/nk*cc)/1.04,(.25+vz[a])/1.04) for a,_,cc in f])
    K.W=smooth_w(body_weights(K.X),np.array([[q[0],q[1],q[2]] for q in K.quads]+[[q[0],q[2],q[3]] for q in K.quads]),4); fo=np.clip((.128-K.X[:,2])/.040,0,1)[:,None]; one=np.zeros(len(bones)); one[bones.index("CC_Base_%s_Foot"%sd)]=1; K.W=K.W*(1-fo)+one*fo; objs.append(K.build("AR_tenis_Corap_"+sd,mc))
# ---- shorts under the skirt
me_=cloth("etek",.88,.10); ZH,ZT=.862,1.150; m=(BP[:,2]>ZH)&(BP[:,2]<ZT)&~isarm; P,T,W,u=region(m,.0032,lambda P,i:np.c_[P[:,:2],np.where(i,P[:,2],np.where(P[:,2]<1.,ZH,ZT))]); K=Mesh(P,T,np.stack([(.3+P[T][...,0])/1.04,(.60+P[T][...,2]-ZH)/1.04],2),W)
for l in rims(T,len(P)):
    if len(l)>8 and P[l][:,2].mean()<.9: turned(K,l,(.1,.60/1.04,.3),.014,.0014,np.array([0,0,1.]))
objs.append(K.build("AR_tenis_Sort",me_))
# ---- skirt
rng=np.random.default_rng(5); NP=30; WT,WB,HE=1.198,1.158,.800; cen=np.array([0,.012]); na=360; aa=np.linspace(0,2*np.pi,na,endpoint=False); uw=wall_of(UB,BT[~isarm[BT].any(1)])
def rad(z): r=np.array([(lambda h:np.hypot(h[0]-cen[0],h[1]-cen[1]) if h is not None else np.nan)(uw[0].ray_cast((cen[0],cen[1],z),(math.cos(t),math.sin(t),0))[0]) for t in aa]); return np.where(np.isfinite(r),r,np.nanmean(r))
def low(r,k=6): f=np.fft.rfft(r); f[k:]=0; return np.fft.irfft(f,na)
def cover(r,k=6): l=low(r,k); return l+max(0,(r-l).max())*.6
zs=np.r_[np.linspace(WB+.004,1.0,12),np.linspace(.985,HE,20)]; prof=[]; prev=None; hip=None
for z in zs:
    r=cover(rad(max(z,.975)))+.0075+.006*min(1,(WB-z)/.05 if z<WB else 0); r=r if prev is None else np.maximum(r,prev*(1.0015)); 
    if z<.985: hip=prof[-1] if hip is None else hip; r=np.maximum(r,hip*(1+.185*((.985-z)/.185)**1.05))
    prof.append(r); prev=r
prof=np.array(prof); prof=np.array([low(p,8) for p in prof])
sh=[(0,.0),(.22,.30),(.48,.62),(.74,.88),(.95,1.0),(1.0,.93),(.90,.52),(.72,.10)]; ul=[0,.010,.022,.034,.0455,.0475,.055,.070]; j1=rng.uniform(-1,1,NP); j2=rng.uniform(-1,1,NP); j3=rng.uniform(.8,1.2,NP); V=[];Q=[];U=[]; m=len(sh); ncol=NP*m; hz=[]
for zi,z in enumerate(zs):
    op=np.clip((1.100-z)/(1.100-HE),0,1); h=.0016+.0135*op**.75
    for k in range(NP):
        for p,f in sh:
            dp=(.10*j1[k]*op if .5<p else .10*j1[k-1]*op if p<.1 else 0); a=2*np.pi*((k+p+dp)/NP)+.035*j2[k]*op*op*(.5 if p in(0,1.) else 1); rr=np.interp(a%(2*np.pi),aa,prof[zi],period=2*np.pi)+h*f*j3[k]+.003*op*math.sin(3*a+1.); V.append((cen[0]+rr*math.cos(a),cen[1]+rr*math.sin(a),z+(.004*math.sin(2*a+.6)*op)))
V=np.array(V); H_=len(zs)
for zi in range(H_-1):
    for c in range(ncol):
        d=(c+1)%ncol; k,i=divmod(c,m); u0=(k%11)*.085+ul[i]; u1=(k%11)*.085+(ul[i+1] if i<m-1 else .085); v0,v1=(.02+zs[zi]-HE),(.02+zs[zi+1]-HE); Q.append((zi*ncol+c,(zi+1)*ncol+c,(zi+1)*ncol+d,zi*ncol+d)); U.append([(u0/1.04,v0/1.04),(u0/1.04,v1/1.04),(u1/1.04,v1/1.04),(u1/1.04,v0/1.04)])
ax_=np.c_[cen[0]+(V[:,0]-cen[0])*.86,cen[1]+(V[:,1]-cen[1])*.86,V[:,2]]; W=body_weights(ax_)*1.; W[:,arm_]=0; W/=W.sum(1)[:,None]
def ring(W,n,nz):
    G=W.reshape(H_,ncol,-1)
    for _ in range(n): G=.25*np.roll(G,1,1)+.5*G+.25*np.roll(G,-1,1)
    for _ in range(nz): G=np.concatenate([G[:1],.25*G[:-2]+.5*G[1:-1]+.25*G[2:],G[-1:]],0)
    return G.reshape(len(W),-1)
W=ring(W,60,12); D=Mesh.__new__(Mesh); D.X=V; D.T=np.zeros((0,3),int); D.UV=np.zeros((0,3,2)); D.W=W; D.quads=Q; D.quv=U
# hem turned up inside
hr=np.arange(ncol)+(H_-1)*ncol; inn=np.c_[-(V[hr][:,0]-cen[0]),-(V[hr][:,1]-cen[1]),np.zeros(ncol)]; inn/=np.linalg.norm(inn,axis=1)[:,None]; k1=D.add(V[hr]+inn*.0012,W[hr],[],[]); k2=D.add(V[hr]+inn*.0014+np.array([0,0,.018]),W[hr],[],[])
for a,b in((hr,np.arange(ncol)+k1),(np.arange(ncol)+k1,np.arange(ncol)+k2)):
    for c in range(ncol): d=(c+1)%ncol; D.quads.append((int(a[c]),int(a[d]),int(b[d]),int(b[c]))); D.quv.append([(.3+.0002*c,.70),(.3+.0002*(c+1),.70),(.3+.0002*(c+1),.704),(.3+.0002*c,.704)])
# waistband
n=180; a=np.linspace(0,2*np.pi,n,endpoint=False)-np.pi/2; r0=[np.interp(a%(2*np.pi),aa,cover(rad(z)),period=2*np.pi) for z in(WB,1.178,WT)]; top0=np.interp(a%(2*np.pi),aa,prof[0],period=2*np.pi)
rows=[(top0+.0010,WB-.002,0),(top0+.0034,WB+.003,.1),(np.maximum(r0[1]+.0078,top0*.6),1.178,.5),(r0[2]+.0072,WT-.003,.93),(r0[2]+.0056,WT,1),(r0[2]+.0036,WT-.002,1),(r0[1]+.0040,1.176,.5)]; pt=lambda r,z:np.c_[cen[0]+r*np.cos(a),cen[1]+r*np.sin(a),np.full(n,z)]; bw=body_weights(pt(rows[2][0]*.9,1.175)); bw[:,arm_]=0; bw/=bw.sum(1)[:,None]; bw=cyc(bw,10); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt(rows[2][0],0)[np.r_[np.arange(n),0]],axis=0),axis=1))]; ks=[]
for r,z,v in rows: ks.append((D.add(pt(cyc(r[:,None],4)[:,0],z),bw,[],[])+np.arange(n),v))
for (p,v0),(q,v1) in zip(ks,ks[1:]):
    for i in range(n): j=(i+1)%n; D.quads.append((int(p[i]),int(p[j]),int(q[j]),int(q[i]))); D.quv.append([(x/1.04,(.44+.04*v)/1.04) for x,v in((s_[i],v0),(s_[i+1],v0),(s_[i+1],v1),(s_[i],v1))])
sk=D.build("AR_tenis_Etek",me_); objs.append(sk)
bev=sk.data.attributes.new("sharp_edge","BOOLEAN","EDGE") if not sk.data.attributes.get("sharp_edge") else sk.data.attributes["sharp_edge"]; cs=ncol*H_
for e in sk.data.edges:
    x,y=e.vertices
    if x<cs and y<cs and x%ncol==y%ncol and (x%m) in(4,5): bev.data[e.index].value=True
for o in objs:
    bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
if os.path.exists(HERE+"/ayakkabi.py"): exec(open(HERE+"/ayakkabi.py").read())
# ---- the first outfit stays in giydir.blend; here it goes
for o in list(sc.objects):
    if o.name.startswith("AR_giysi_") and not (o.name.startswith(("AR_giysi_Ayak","AR_giysi_Taban")) and not os.path.exists(HERE+"/ayakkabi.py")): bpy.data.objects.remove(o)
# ---- the sitting clip with the hands on the lap, from the first outfit
old=bpy.data.actions["AR_oturma"]; old.name="eski_oturma"
with bpy.data.libraries.load(Y+"giydir.blend") as (f_,t_): t_.actions=["AR_oturma"]
bpy.data.actions.remove(old); t_.actions[0].name="AR_oturma"; t_.actions[0].use_fake_user=True
# ---- hidden skin
f2=wall_of(S.X,S.T)[0]; N=wall[3]; cov=np.zeros(len(BP),bool)
for i,(p,q) in enumerate(zip(BP.tolist(),N.tolist())): cov[i]=f2.ray_cast((p[0]-q[0]*.004,p[1]-q[1]*.004,p[2]-q[2]*.004),q,.07)[0] is not None
cov&=BP[:,2]>1.265; rim=np.vstack(croprims); cov&=np.linalg.norm(BP[:,None]-rim[None,::3],axis=2).min(1)>.020; cov|=(BP[:,2]<ZS-.018)&~isarm; cov|=(BP[:,2]>ZH+.018)&(BP[:,2]<ZT-.012)&~isarm
mm=next(x for x in body.modifiers if x.type=="MASK"); vg=body.vertex_groups[mm.vertex_group]; ids=np.arange(len(BP)); vg.remove(ids.tolist()); vg.add(ids[cov if mm.invert_vertex_group else ~cov].tolist(),1,"REPLACE"); print("GI hidden",cov.sum())
bpy.ops.wm.save_as_mainfile(filepath=Y+"tenis.blend",copy=True); print("GI done",round(time.time()-t0,1))
