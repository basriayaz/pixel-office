"""Puts the draped clothes on Arellah: low mesh with pattern UVs, waistband, loops, collar, turned hems; back to the rest pose with bone weights. -> giydir.blend"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+"/ortak_giysi.py").read())
# ---- jeans
Z,X,T,C,TP=load("kot"); size=1.6; UV=np.empty_like(C)
for i,(c,sg) in enumerate(((.085,1),(.085,-1),(.125,1),(.125,-1))): m=TP==i; UV[m]=C[m]; UV[m,:,0]=.40*i+(C[m][...,0]+c if sg>0 else C[m][...,0]+.40-c)
pk=np.array([(.070,1.050),(.200,1.062),(.197,.955),(.137,.925),(.078,.943)]); cx=C[:,:,0]*np.where(TP%2==0,1,-1)[:,None]; ins=inside(np.c_[cx.ravel(),C[:,:,1].ravel()],pk).reshape(-1,3)&(TP>1)[:,None]; pc=np.zeros(len(X)); np.maximum.at(pc,T.ravel(),ins.ravel().astype(float))
# the last 15 cm: a clean tube down to the shoe (the drape sagged over its own hem there)
src=open(os.path.dirname(os.path.abspath(__file__))+"/kot.py").read(); K={}; HEM=float(src.split("HEM=")[1].split()[0].rstrip(";")); HZ=float(src.split("HZ=")[1].split()[0]); exec(src[src.index("def panel"):src.index("HZ=")],dict(curve=curve,np=np,WA=1.155,HEM=HEM),K)
q=np.zeros((len(X),3)); q[T.ravel()]=np.c_[C[...,0].ravel()*np.repeat(np.where(TP%2==0,1,-1),3),C[...,1].ravel(),np.repeat(TP,3)]; XF=X.copy(); y0,y1=.225,.165
for sd in(0,1):
    ph=np.zeros(len(X)); me_=np.zeros(len(X),bool)
    for fr in(True,False):
        P_=dict(K["panel"](fr)); m=(q[:,2]==(0 if fr else 2)+sd); o,n_=P_["out"],P_["ins"][::-1]; ox=np.interp(q[m,1],o[:,1],o[:,0]); ix=np.interp(q[m,1],n_[:,1],n_[:,0]); s=np.clip(2*(q[m,0]-ix)/(ox-ix)-1,-1,1)*np.pi/2; ph[m]=s if fr else np.pi-s; me_|=m
    F_=lambda p:np.stack([np.ones_like(p)]+[f(k*p) for k in(1,2,3) for f in(np.cos,np.sin)],1)
    r_=me_&(abs(q[:,1]-y0)<.02); co=np.linalg.lstsq(F_(ph[r_]),X[r_][:,:2],rcond=None)[0]; z0=X[r_][:,2].mean(); sh=B["SX"]; sh=sh[(np.sign(sh[:,0])==(1 if sd==0 else -1))&(sh[:,2]>.080)]; cs=(sh.max(0)+sh.min(0))[:2]/2; half=(sh.max(0)-sh.min(0))[:2]/2+.006
    d=np.where(me_&(q[:,1]<y0))[0]; u=(y0-q[d,1])/(y0-HEM); ring=F_(ph[d])@co; c0=co[0]; e=ring-c0; e2=e*np.maximum(1,half/np.abs(F_(np.linspace(0,2*np.pi,90))@co-c0).max(0)); k=(u*u*(3-2*u))[:,None]; xy=(c0*(1-k)+cs*k)+e*(1-k)+e2*k
    t=np.clip((y0-q[d,1])/(y0-y1),0,1); t=(t*t*(3-2*t))[:,None]; tgt=np.c_[xy,z0-(z0-HZ)*u-.006*np.clip(xy[:,1]-cs[1],-.05,.05)/.05*u]; XF[d]=X[d]*(1-t)+tgt*t; print("GI hem",sd,"section z",z0.round(3),"shoe half",half.round(3),"cloth half",np.abs(e).max(0).round(3))
X=XF
W=body_weights(X)
for sd in "LR":   # the leg of the jeans hangs from the shin: it does not follow the foot
    ft=[i for i,b in enumerate(bones) if "_%s_"%sd in b and any(k in b for k in("Foot","Toe"))]; to_=bones.index("CC_Base_%s_CalfTwist02"%sd) if "CC_Base_%s_CalfTwist02"%sd in bones else bones.index("CC_Base_%s_Calf"%sd); W[:,to_]+=W[:,ft].sum(1); W[:,ft]=0
    print("GI",sd,"foot weight moved to",bones[to_],[bones[i] for i in ft][:4])
W=smooth_w(W,T,14); J=Mesh(X.copy(),T,UV/size,W); J.X+=J.N*(pc*.0012)[:,None]
sf=np.zeros(len(X)); cn=np.zeros(len(X)); cr=np.zeros(C.shape[:2])   # creases stand on the mesh, fading out at the seams
for i in range(4): m=TP==i; cr[m]=kirisik.field(cx[m],C[m][...,1],i<2,1 if i%2==0 else -1)
np.add.at(sf,T.ravel(),cr.ravel()); np.add.at(cn,T.ravel(),1); J.X+=J.N*(sf/np.maximum(cn,1))[:,None]; print("GI creases mm",round(sf.max()*1000/6,1))
R=rims(T,len(X)); R.sort(key=lambda l:-X[l][:,2].mean()); print("GI jeans rims",[(len(l),X[l][:,2].mean().round(3)) for l in R])
for l in R[1:]: turned(J,l,(.1/size,.10/size,.34/size),.018,.0016,np.array([0,0,1.]))
# waistband: follows the body, standing free of the tucked tee
WA=1.155; n=168; a=np.linspace(0,2*np.pi,n,endpoint=False)-np.pi/2; cen=np.array([0,.01]); zz=np.array([WA-.004,WA+.004,WA+.018,WA+.031,WA+.0375])
def radius(z,off): return np.array([ (lambda h:(np.hypot(h[0]-cen[0],h[1]-cen[1]) if h is not None else .1))(wall[0].ray_cast((cen[0],cen[1],z),(math.cos(t),math.sin(t),0))[0]) for t in a])+off
top=np.array(R[0]); tr=X[top][:,:2]-cen; ta=np.arctan2(tr[:,1],tr[:,0]); o=np.argsort(ta); rj=np.interp((a+np.pi)%(2*np.pi)-np.pi,ta[o],np.hypot(*tr[o].T),period=2*np.pi)
rad=[radius(z,0) for z in zz]; base=cyc(np.maximum(rj,rad[0]+.0072)[:,None],8)[:,0]; pts=lambda r,z:np.c_[cen[0]+r*np.cos(a),cen[1]+r*np.sin(a),np.full(n,z)]
rows=[]; off=[.0022,.0036,.0036,.0034,.0022]
for r,z,q in zip(rad,zz,off): u=(z-WA)/.0375; k=cyc(np.maximum(r+.0072,base*(1-u*1.0)+ (r+.0072)*u)[:,None],6)[:,0]; rows.append((k+q,z,min(max((z-WA)/.0375,0),1)))
inner=[(rows[-1][0]-.0030,WA+.0372,1),(rows[2][0]-.0042,WA+.012,.3)]
s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts(rows[2][0],0)[np.r_[np.arange(n),0]],axis=0),axis=1))]; wt=None; ks=[]
bw=cyc(body_weights(pts(rows[2][0],WA+.005)),10)
for r,z,v in rows+inner: ks.append((J.add(pts(r,z),bw,[],[])+np.arange(n),v))
for (p,v0),(q,v1) in zip(ks,ks[1:]):
    for i in range(n): j=(i+1)%n; J.quads.append((int(p[i]),int(p[j]),int(q[j]),int(q[i]))); J.quv.append([(x/size,(1.25+.04*v)/size) for x,v in((s_[i],v0),(s_[i+1],v0),(s_[i+1],v1),(s_[i],v1))])
def bandpoint(t,z): t=(t+np.pi/2)%(2*np.pi)-np.pi/2; r=[np.interp(t,a,q[0]) for q in rows]; return np.array([cen[0]+math.cos(t)*np.interp(z,zz,r),cen[1]+math.sin(t)*np.interp(z,zz,r),z])
for i,t in enumerate((-2.35,-.80,.62,2.52,1.57)):   # belt loops
    d=np.array([-math.sin(t),math.cos(t),0]); nn=np.array([math.cos(t),math.sin(t),0]); L=[]; zs=[(WA-.008,.0010),(WA-.003,.0030),(WA+.005,.0046),(WA+.018,.0050),(WA+.031,.0046),(WA+.038,.0026),(WA+.0375,-.0015)]; w0=bw[int(((t+np.pi/2)%(2*np.pi))/(2*np.pi)*n)%n]
    for z,h in zs:
        p=bandpoint(t,min(max(z,WA-.004),WA+.0375)); p[2]=z
        for u,hh in((-.0056,h-.0022),(-.0050,h),(.0050,h),(.0056,h-.0022)): L.append(p+d*u+nn*hh)
    k=J.add(np.array(L),np.tile(w0,(len(L),1)),[],[]); ux=(0,.001,.010,.011)
    for r in range(len(zs)-1):
        for c in range(3): J.quads.append((k+r*4+c,k+r*4+c+1,k+r*4+c+5,k+r*4+c+4)); J.quv.append([((.02*i+ux[q])/size,(1.345+.05*(r+v)/6)/size) for q,v in((c,0),(c+1,0),(c+1,1),(c,1))])
# button, part of the jeans
bp=bandpoint(-np.pi/2,WA+.018); prof=[(0,.0074),(.0045,.0074),(.0056,.0080),(.0074,.0080),(.0084,.0070),(.0084,.0)]; q=28; vs=[];ub=[]
for r,h in prof:
    for x in np.linspace(0,2*np.pi,q,endpoint=False): vs.append(bp+np.array([r*math.cos(x),-h,r*math.sin(x)])); ub.append(((1.36+5*(r+(.0074-h if h<.002 else 0))*math.cos(x))/size,(1.40+5*r*math.sin(x))/size))
k=J.add(np.array(vs),np.tile(bw[0],(len(vs),1)),[],[])
for r in range(len(prof)-1):
    for i in range(q): f=(r*q+i,(r+1)*q+i,(r+1)*q+(i+1)%q,r*q+(i+1)%q)[::-1]; J.quads.append(tuple(k+v for v in f)); J.quv.append([ub[v] for v in f])
jo=J.build("AR_giysi_Kot",cloth("kot",.86,.05))
# ---- tee
Z,X,T,C,TP=load("tisort"); size=1.04; UV=C.copy()
for i in range(4):
    m=TP==i; UV[m]=C[m]+((.52*i+.26,.44-1.06) if i<2 else (.32*(i-2)+.16,.20))
W=smooth_w(body_weights(X),T,14); S=Mesh(X.copy(),T,UV/size,W); R=rims(T,len(X)); print("GI tee rims",[(len(l),X[l].mean(0).round(3)) for l in R]); nk=max(R,key=lambda l:X[l][:,2].mean()-9*abs(X[l][:,0].mean())); hm=min(R,key=lambda l:X[l][:,2].mean())
for l in R:
    if l is nk or l is hm: continue
    sg=np.sign(X[l][:,0].mean()); c=X[l].mean(0); far=X[(np.sign(X[:,0])==sg)&(np.linalg.norm(X-c,axis=1)<.075)].mean(0)-c; turned(S,l,(.0,.036/size,.27/size),.016,.0012,far/np.linalg.norm(far))
l=np.array(nk); n=len(l); P=cyc(X[l],6); S.X[l]=P; nn=cyc(S.N[l],10); nn/=np.linalg.norm(nn,axis=1)[:,None]; tg=np.roll(P,-1,0)-np.roll(P,1,0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=np.cross(nn,tg); cc=P.mean(0); up*=np.sign(((cc-P)*up).sum(1).mean()); up=cyc(up,10); up/=np.linalg.norm(up,axis=1)[:,None]
ks=[(l,0)]; bwn=cyc(W[l],6); s_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]
for h,q,v in((-.0010,.0013,.0),(.0020,.0021,.18),(.0075,.0021,.5),(.0130,.0014,.85),(.0143,.0002,1),(.0125,-.0012,1.1),(.002,-.0016,1.6)): ks.append((S.add(P+up*h+nn*q,bwn,[],[])+np.arange(n),v))
for (p,v0),(q,v1) in zip(ks,ks[1:]):
    for i in range(n): j=(i+1)%n; S.quads.append((int(p[i]),int(p[j]),int(q[j]),int(q[i]))); S.quv.append([((.665+(x*.7)%.36)/size,(.05+.02*v)/size) for x,v in((s_[i],v0),(s_[i]+(s_[i+1]-s_[i]),v0),(s_[i]+(s_[i+1]-s_[i]),v1),(s_[i],v1))])
to=S.build("AR_giysi_Tisort",cloth("tisort",.92,.12))
for o in(jo,to):
    me=o.data; bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
for n_ in("AR_giysi_Dugme","AR_giysi_Kopru","AR_giysi_Dikis_tisort","AR_giysi_Dikis_kot","AR_giysi_Dikis_kopru"):
    o=sc.objects.get(n_)
    if o: bpy.data.objects.remove(o)
# ---- the skin that stays hidden: everything the cloth covers, with a margin at the openings
f1=wall_of(J.X,np.array([q[:3] for q in J.quads]+[(q[0],q[2],q[3]) for q in J.quads]+J.T.tolist()))[0]; f2=wall_of(S.X,S.T)[0]; N=wall[3]; cov=np.zeros(len(BP),bool)
for i,(p,q) in enumerate(zip(BP.tolist(),N.tolist())):
    o=(p[0]-q[0]*.004,p[1]-q[1]*.004,p[2]-q[2]*.004); cov[i]=(f1.ray_cast(o,q,.09)[0] is not None and p[2]<1.19) or f2.ray_cast(o,q,.07)[0] is not None
E=np.unique(np.sort(np.vstack([BT[:,[0,1]],BT[:,[1,2]],BT[:,[2,0]]]),1),axis=0); near_=lambda x:np.linalg.norm(BP[:,None]-x[None,::3],axis=2).min(1)
rim=np.vstack([S.X[np.array(l)] for l in R if l is not hm]+[J.X[np.array(l)] for l in rims(J.T,int(J.T.max())+1) if J.X[l][:,2].mean()<.5]); cov&=near_(rim)>.022
g=body.vertex_groups.get("Giysi_maske") ; mm=next(m for m in body.modifiers if m.type=="MASK"); print("GI mask",mm.name,mm.vertex_group,mm.invert_vertex_group,cov.sum())
vg=body.vertex_groups[mm.vertex_group]; shoe=np.zeros(len(BP),bool)
for v in body.data.vertices:
    was=any(q.group==vg.index and q.weight>.5 for q in v.groups); hid=was if mm.invert_vertex_group else not was; shoe[v.index]=hid and BP[v.index,2]<.10
hide=cov|shoe; ids=np.arange(len(BP)); vg.remove(ids.tolist()); vg.add(ids[hide if mm.invert_vertex_group else ~hide].tolist(),1,"REPLACE")
bpy.ops.wm.save_as_mainfile(filepath=Y+"giydir.blend",copy=True); print("GI done",round(time.time()-t0,1))
