"""Builds the sneakers from ayak_sekil.py; run inside tenis.py."""
from ayak_sekil import *
mat_s=cloth("ayakkabi",.50,.0)
def grid(P,close,uv,flip=False):
    """rows x cols points -> verts, quads, uvs; uv(r,c)->(x,y) metres on the sheet"""
    r,c=P.shape[:2]; Q=[];U=[]
    for i in range(r-1):
        for j in range(c if close else c-1): k=(j+1)%c; f=[(i,j,j),(i,k,j+1),(i+1,k,j+1),(i+1,j,j)]; f=f[::-1] if flip else f; Q.append([a*c+b for a,b,_ in f]); U.append([tuple(np.array(uv(a,d))/SZ) for a,_,d in f])
    return P.reshape(-1,3),Q,U
parts=[]
nc=M*8; q=np.arange(nc)/8.; nr=20; vv=np.linspace(0,1,nr); PU=upper(np.tile(q,(nr,1)),np.tile(vv[:,None],(1,nc))); parts.append(grid(PU,True,lambda r,c:(UV0+UU*c/nc,UV0+VH*vv[r])))
# padded collar and lining
e=PU[-1]; f=np.clip(per(F_,q)[:,0],0,1)[:,None]; cc=np.array([.078,0,0]); _,n2=outline(q); inw=np.c_[-n2,np.zeros(nc)]; pad=1-.75*f; rows=[e,e+np.array([0,0,.0022])*pad+inw*.0016,e+np.array([0,0,.0020])*pad+inw*.0042*pad+inw*.0008*(1-pad),e-np.array([0,0,.0040])+inw*.0062*pad,e-np.array([0,0,.022])+inw*.0050*pad]; parts.append(grid(np.array(rows),True,lambda r,c:(UV0+UU*c/nc,.215+.008*r)))
# cupsole
def sl(off,z,rk=1.): p,_=outline(q,off); return np.c_[p,z+lift(p[:,1])*rk]
sole=[(-.0030,.0135),(.0022,.0142),(.0036,.0130),(.0042,.0095),(.0042,.0000),(.0036,-.0095),(.0022,-.0145),(-.0010,-.0160)]; PS=np.array([sl(a,b) for a,b in sole]); parts.append(grid(PS,True,lambda r,c:(UV0+UU*c/nc,.150+.036*[1,.97,.92,.80,.48,.18,.05,0][r])))
bot=PS[-1]; mir_=bot[(-np.arange(nc))%nc]; ax=(bot+mir_)/2; PB=np.array([bot*(1-t)+ax*t for t in(0,.25,.5,.75,1)]); parts.append(grid(PB,True,lambda r,c:(.05+PB[r][c%nc][0],.55+PB[r][c%nc][1])))
upw=wall_of(PU.reshape(-1,3),np.array([[a,b,c] for a,b,c,d in parts[0][1]]+[[a,c,d] for a,b,c,d in parts[0][1]]))
if ((near(upw,np.array([[.078,-.15,.2]]))[1])[0][2])<0: upw=wall_of(PU.reshape(-1,3),upw[2][:,::-1])
# tongue
ty=curve([(a,b) for a,b in TON],16); xs=np.linspace(-1,1,11); cx=.0785; top=[];
for i,(y,z) in enumerate(ty): u=i/16; w=.0165+.0050*min(1,u*2.2)-.004*max(0,(u-.86)/.14)**2; top.append([(cx-.0005+x*w,y-(.002*abs(x)**2 if u>.8 else 0),z-.0060*x*x-.0018) for x in xs])
top=np.array(top); lo=top-np.array([0,-.0012,.0045]); ring_=np.concatenate([top,lo[:,::-1]],1); parts.append(grid(ring_,True,lambda r,c:(.30+.0024*c,.55+.0062*r))); capA=np.concatenate([top[-1:],lo[-1:]],0); parts.append(grid(capA,False,lambda r,c:(.30+.0024*c,.66+.003*r)))
# eyelets and laces
def frame(p): P_,N_,_=near(upw,p); return P_,N_
rowq=np.linspace(5.05,8.0,7); el=[];em=[]
for k in rowq:
    for side,L in((k,el),(18-k,em)):
        v=1.; s=upper(np.full(60,side),np.linspace(.5,1,60)); d=np.r_[np.cumsum(np.linalg.norm(np.diff(s,axis=0),axis=1)[::-1])[::-1],0]; L.append(s[np.argmin(abs(d-.0070))])
el,em=np.array(el),np.array(em)
def ringat(p,n):
    a=np.cross(n,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(n,a); G=[]
    for t in np.linspace(0,2*np.pi,14,endpoint=False): d=a*math.cos(t)+b*math.sin(t); G.append([p+d*r+n*h for r,h in((.0034,.0001),(.0031,.0009),(.0023,.0010),(.0017,.0001))])
    return np.array(G).transpose(1,0,2)
for L in(el,em):
    P_,N_=frame(L)
    for p,n in zip(P_,N_): parts.append(grid(ringat(p,n),True,lambda r,c:(.70+.001*r,.60+.001*c)))
def lace(C,nrm=None,n=26,w=.0036,t=.0010,clear=.0018,pin=0,u0=0.):
    C=np.array(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; from numpy import interp
    Q_=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]); o=[]
    for i in range(1,len(Q_)-2):
        for x in np.linspace(0,1,12,endpoint=False): a,b,c_,d=Q_[i-1:i+3]; o.append(.5*(2*b+(c_-a)*x+(2*a-5*b+4*c_-d)*x*x+(3*b-a-3*c_+d)*x**3))
    o=np.array(o+[C[-1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; o=np.stack([np.interp(np.linspace(0,s[-1],n),s,o[:,k]) for k in range(3)],1); P_,N_,_=near(upw,o); h=((o-P_)*N_).sum(1); hit=(h<clear)&(np.linalg.norm(o-P_,axis=1)<.012); o[hit]+=N_[hit]*(clear-h[hit])[:,None]
    T_=np.gradient(o,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; nn=N_ if nrm is None else np.tile(np.array(nrm,float),(n,1)); nn=nn-T_*(nn*T_).sum(1)[:,None]; nn=cyc(nn,0); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; B_=np.cross(T_,nn); G=[]
    for ang in np.linspace(0,2*np.pi,8,endpoint=False): c_,s_=math.cos(ang),math.sin(ang); G.append(o+B_*(w*np.sign(c_)*abs(c_)**.6)+nn*(t*np.sign(s_)*abs(s_)**.8))
    L_=s[-1]; parts.append(grid(np.array(G).transpose(1,0,2),True,lambda r,c:(.50+u0+.0016*c,.55+L_*r/n)))
tz=lambda y:np.interp(y,ty[:,0],ty[:,1])
def cross(a,b,hi):
    m=(a+b)/2; m[2]=tz(m[1])+hi; qa=a*.72+b*.28; qa[2]=max(qa[2],tz(qa[1])-.0004)+hi*.75; qb=a*.28+b*.72; qb[2]=max(qb[2],tz(qb[1])-.0004)+hi*.75; na,nb=frame(np.array([a,b]))[1]; lace([a-na*.0005,a*.90+b*.10+na*.0022,qa,m,qb,b*.90+a*.10+nb*.0022,b-nb*.0005])
cross(el[-1],em[-1],.0030)
for k in range(6): cross(el[k+1],em[k],.0034); cross(em[k+1],el[k],.0054)
kn=np.array([cx,(el[0]+em[0])[1]/2-.002,tz(el[0][1])+.0062]); cross(el[0],em[0],.0036)
G=[]
for a_ in np.linspace(.12,np.pi-.12,8): G.append([kn+np.array([.0062*math.cos(a_),.0046*math.sin(a_)*math.cos(b_),.0036*math.sin(a_)*math.sin(b_)]) for b_ in np.linspace(0,2*np.pi,12,endpoint=False)])
parts.append(grid(np.array(G),True,lambda r,c:(.50+.002*c,.60+.002*r)))
for s_ in(1,-1):
    d=lambda x,y,z:kn+np.array([s_*x,y,z]); lace([d(.002,0,.001),d(.014,-.001,.0065),d(.028,-.007,.0015),d(.037,-.016,-.012),d(.034,-.024,-.017),d(.024,-.019,-.007),d(.012,-.008,.001),d(.002,-.001,-.0005)],n=34,clear=.0025); lace([d(.001,-.002,0),d(.010,-.012,.001),d(.017,-.024,-.009),d(.0235,-.036,-.021),d(.027,-.046,-.030)],n=22,clear=.0022)
# ---- both feet
Vv=[];Qq=[];Uu=[];k=0
for v,q_,u_ in parts: Vv.append(v); Qq+=[tuple(k+a for a in f) for f in q_]; Uu+=u_; k+=len(v)
Vv=np.vstack(Vv)
for sd,sg in(("L",1),("R",-1)):
    D=Mesh.__new__(Mesh); D.X=Vv*np.array([sg,1,1]); D.T=np.zeros((0,3),int); D.UV=np.zeros((0,3,2)); D.quads=Qq if sg>0 else [f[::-1] for f in Qq]; D.quv=Uu if sg>0 else [u[::-1] for u in Uu]; W=np.zeros((k,len(bones))); t=np.clip((-Vv[:,1]-.092)/.045,0,1); t=t*t*(3-2*t); W[:,bones.index("CC_Base_%s_Foot"%sd)]=1-t; W[:,bones.index("CC_Base_%s_ToeBase"%sd)]=t; D.W=W; o=D.build("AR_tenis_Ayakkabi_"+sd,mat_s)
    bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.00002); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
print("GI shoe faces",len(Qq))
