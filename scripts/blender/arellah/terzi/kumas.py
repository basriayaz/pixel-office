"""A small tailor: flat pattern pieces -> triangulated, sewn together, draped on the body (position based cloth, numpy).
Every triangle corner keeps its place on the flat pattern (metres): it gives the rest lengths, the grain and the UVs."""
import numpy as np, math, time
from mathutils import Vector as V, geometry
from mathutils.bvhtree import BVHTree
def curve(P,n):
    """n+1 points, evenly spaced, on a smooth curve through P (a straight line for two points)"""
    P=np.array(P,float)
    if len(P)>2:
        Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
        for i in range(1,len(Q)-2):
            for t in np.linspace(0,1,24,endpoint=False):
                a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        P=np.array(o+[P[-1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,s[-1],n+1); return np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
def inside(p,poly):
    x,y=p.T; c=np.zeros(len(p),bool); q=np.roll(poly,-1,0)
    for (x0,y0),(x1,y1) in zip(poly,q): c^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/((y1-y0) or 1e-12)+x0)
    return c
def segdist(p,poly):
    q=np.roll(poly,-1,0); D=np.full(len(p),9.)
    for a,b in zip(poly,q): d=b-a; t=np.clip(((p-a)@d)/max(d@d,1e-12),0,1); D=np.minimum(D,np.linalg.norm(p-a-t[:,None]*d,axis=1))
    return D
class Garment:
    def __init__(s): s.uv=[]; s.X=[]; s.T=[]; s.TP=[]; s.n=0; s.edge={}; s.names=[]
    def piece(s,name,sides,h,place):
        """sides: [(side name, points)] around the outline; place(uv)->3D start position"""
        poly=np.vstack([p[:-1] for _,p in sides]); lo,hi=poly.min(0),poly.max(0); ym=np.arange(lo[1],hi[1],h*.866); G=[]
        cx=(lo[0]+hi[0])/2; k=int((hi[0]-lo[0])/h)+2
        for i,y in enumerate(ym): G+=[(cx+(j+.5*(i%2))*h,y) for j in range(-k,k)]
        G=np.array(G); G=G[inside(G,poly)]; G=G[segdist(G,poly)>.55*h]; P=np.vstack([poly,G]); m=len(poly)
        r=geometry.delaunay_2d_cdt([V(p) for p in P],[(i,(i+1)%m) for i in range(m)],[],0,1e-7); vv=np.array([v[:] for v in r[0]]); org=[o[0] if o else -1 for o in r[3]]
        F=np.array([f for f in r[2] if len(f)==3]); c=vv[F].mean(1); F=F[inside(c,poly)]; mp=np.array(org); assert (mp[np.unique(F)]>=0).all(),name; F=mp[F]
        a=P[F]; ar=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); F[ar<0]=F[ar<0][:,::-1]
        k0=s.n; s.uv.append(P); s.X.append(place(P)); s.T.append(F+k0); s.TP.append(np.full(len(F),len(s.names))); s.names.append(name); i=0
        for nm,p in sides: s.edge[(name,nm)]=[k0+(i+j)%m for j in range(len(p))]; i+=len(p)-1
        s.n+=len(P)
    def sew(s,pairs):
        """pairs of sides, joined point by point; b is walked backwards when flip"""
        s.uv=np.vstack(s.uv); X=np.vstack(s.X); T=np.vstack(s.T); s.TP=np.concatenate(s.TP); par=np.arange(s.n)
        def f(i):
            while par[i]!=i: i=par[i]
            return i
        for a,b,flip in pairs:
            A=a if isinstance(a,list) else s.edge[a]; B=b if isinstance(b,list) else s.edge[b]; B=B[::-1] if flip else B; assert len(A)==len(B),(a if not isinstance(a,list) else "",len(A),len(B))
            for i,j in zip(A,B): i,j=f(i),f(j); par[max(i,j)]=min(i,j)
        root=np.array([f(i) for i in range(s.n)]); u,inv=np.unique(root,return_inverse=True); s.C=s.uv[T]; s.T=inv[T]; s.map=inv; s.X=np.zeros((len(u),3)); np.add.at(s.X,inv,X); s.X/=np.bincount(inv)[:,None]; s.v=np.zeros_like(s.X); s.scale=lambda P,uv:np.ones(len(uv)); s.topo()
        s.side={k:[int(inv[i]) for i in l] for k,l in s.edge.items()}
    def topo(s):
        T=s.T; m=len(T); E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); d=np.vstack([s.C[:,1]-s.C[:,0],s.C[:,2]-s.C[:,1],s.C[:,0]-s.C[:,2]]); mid=np.vstack([s.C[:,1]+s.C[:,0],s.C[:,2]+s.C[:,1],s.C[:,0]+s.C[:,2]])/2; op=np.r_[T[:,2],T[:,0],T[:,1]]; tp=np.tile(s.TP,3)
        d=d*np.c_[s.scale(tp,mid),np.ones(len(d))]; L=np.linalg.norm(d,axis=1); A=np.abs(np.cross(s.C[:,1]-s.C[:,0],s.C[:,2]-s.C[:,0])); alt=np.tile(A,3)/L
        # where along the edge the opposite corner stands
        o2=np.vstack([s.C[:,2]-s.C[:,0],s.C[:,0]-s.C[:,1],s.C[:,1]-s.C[:,2]]); al=(o2*d).sum(1)/L
        S=np.sort(E,1); key=S[:,0]*len(s.X)+S[:,1]; al=np.where(E[:,0]==S[:,0],al,L-al); od=np.argsort(key,kind="stable"); k=key[od]; first=np.r_[True,k[1:]!=k[:-1]]; idx=np.where(first)[0]; cnt=np.diff(np.r_[idx,len(k)])
        s.E=S[od[idx]]; s.L=np.add.reduceat(L[od],idx)/cnt; p=idx[cnt==2]; a,b=od[p],od[p+1]; s.B=np.c_[op[a],op[b]]; s.BL=np.hypot(alt[a]+alt[b],al[a]-al[b]); s.bE=s.E[cnt==2]; s.rim=s.E[cnt==1]
        s.col=[s.color(s.E),s.color(s.B)]
    def color(s,E):
        used=[0]*len(s.X); c=np.empty(len(E),int)
        for i,(a,b) in enumerate(E.tolist()):
            m=used[a]|used[b]; k=(~m&(m+1)).bit_length()-1; c[i]=k; used[a]|=1<<k; used[b]|=1<<k
        return [np.where(c==k)[0] for k in range(c.max()+1)]
    def finer(s):
        n=len(s.X); T=s.T; S=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); key=S[:,0]*n+S[:,1]; u,ix,inv=np.unique(key,return_index=True,return_inverse=True); m=len(T); M=(inv+n).reshape(3,m).T; s.X=np.vstack([s.X,s.X[S[ix]].mean(1)]); s.v=np.vstack([s.v,s.v[S[ix]].mean(1)])
        old={(int(a),int(b)):int(n+i) for i,(a,b) in enumerate(S[ix])}
        for k,l in s.side.items():
            o=[l[0]]
            for a,b in zip(l,l[1:]):
                q=old.get((min(a,b),max(a,b)))
                o+=[q,b] if q else [b]
            s.side[k]=o
        a,b,c=T.T; x,y,z=M.T; s.T=np.vstack([np.c_[a,x,z],np.c_[x,b,y],np.c_[z,y,c],np.c_[x,y,z]]); A,B,C=s.C[:,0],s.C[:,1],s.C[:,2]; xx,yy,zz=(A+B)/2,(B+C)/2,(C+A)/2; s.C=np.vstack([np.stack(q,1) for q in((A,xx,zz),(xx,B,yy),(zz,yy,C),(xx,yy,zz))]); s.TP=np.tile(s.TP,4); s.topo()
    def vuv(s):
        q=np.zeros((len(s.X),2)); q[s.T.ravel()]=s.C.reshape(-1,2); p=np.zeros(len(s.X),int); p[s.T.ravel()]=np.repeat(s.TP,3); return p,q
    def drape(s,steps,wall,kt=1.,kc=.5,kb=.05,it=3,sub=5,g=9.8,damp=.97,th=.003,mu=.5,extra=None,dt=1/60,every=2,log=20,name=""):
        """wall(step)->BVH function giving the nearest points and normals for all vertices"""
        t0=time.time(); X=s.X
        for f in range(steps):
            if f%every==0: Pn,Nn,ok=wall(f,X); s.Pn,s.Nn=Pn,Nn
            # small substeps instead of many iterations: the stretch under its own weight falls with the square of the step
            for q_ in range(sub):
                h_=dt/sub; s.v*=damp**(1/sub); s.v[:,2]-=g*h_; sp=np.linalg.norm(s.v,axis=1); s.v*=np.minimum(1,1.5/np.maximum(sp,1e-9))[:,None]; Y=X+s.v*h_
                for i in range(it):
                    for E,L,cols,bend in((s.E,s.L,s.col[0],False),(s.B,s.BL,s.col[1],True)):
                        if bend and (i or not kb): continue
                        for c in cols:
                            a,b=E[c,0],E[c,1]; d=Y[b]-Y[a]; l=np.sqrt((d*d).sum(1))+1e-12; q=(l-L[c])/l
                            q=q*np.where(q>0,0.,kb) if bend else q*np.where(q>0,kt,kc)
                            d*=(.5*q)[:,None]; Y[a]+=d; Y[b]-=d
                    if extra: extra(f,Y)
                h=((Y-Pn)*Nn).sum(1); w=np.where(ok&(h<th))[0]; Y[w]+=Nn[w]*np.minimum(th-h[w],.004)[:,None]
                if mu: m=Y[w]-X[w]; m-=Nn[w]*(m*Nn[w]).sum(1)[:,None]; Y[w]-=m*mu
                s.v=(Y-X)/h_; X=Y
            if (f+1)%log==0: e=np.linalg.norm(X[s.E[:,0]]-X[s.E[:,1]],axis=1)/s.L; print("DR",name,f+1,"verts",len(X),"speed %.4f"%np.linalg.norm(s.v,axis=1).mean(),"stretch",np.percentile(e,[1,50,99]).round(3),"t",round(time.time()-t0,1),flush=True)
        s.X=X
def wall_of(P,T,sel=None):
    t=T if sel is None else T[sel]; a=P[t]; n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,t[:,k],n)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; return BVHTree.FromPolygons(P.tolist(),t.tolist()),P,t,N
def near(W,X,reach=.25):
    """nearest points on the body seen as a smooth surface, not as flat triangles"""
    b,V_,T,N=W; f=b.find_nearest; ix=np.zeros(len(X),int); ok=np.zeros(len(X),bool); P=np.zeros_like(X)
    for i,x in enumerate(X.tolist()):
        p,_,k,_=f(x,reach)
        if p is not None: P[i]=p; ix[i]=k; ok[i]=True
    t=T[ix]; A,B,C=V_[t[:,0]],V_[t[:,1]],V_[t[:,2]]; e,g,h=B-A,C-A,P-A; d=lambda a,b:(a*b).sum(1); a1,a2,a3,a4,a5=d(e,e),d(e,g),d(g,g),d(h,e),d(h,g); D=a1*a3-a2*a2+1e-20
    v=(a3*a4-a2*a5)/D; w=(a1*a5-a2*a4)/D; b_=np.c_[1-v-w,v,w].clip(0,1); b_/=b_.sum(1)[:,None]; n=np.einsum("ij,ijk->ik",b_,N[t]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    q=np.zeros_like(P)
    for k in range(3): vn=N[t[:,k]]; q+=b_[:,k:k+1]*(P-vn*d(P-V_[t[:,k]],vn)[:,None])
    return P+.7*(q-P),n,ok
def underwear(P,T,done={}):
    """the surface the clothes rest on: smooth over the chest and the seat, as with underwear beneath.
    A blur by distance and area (not by mesh neighbours), done so that the volume stays"""
    a=P[T]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); N=np.zeros_like(P); ar=np.zeros(len(P)); fa=np.linalg.norm(f,axis=1)
    for k in range(3): np.add.at(N,T[:,k],f); np.add.at(ar,T[:,k],fa)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; st=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
    chest=st(z,1.24,1.30)*(1-st(z,1.44,1.50))*(1-st(x,.14,.18))*(1-st(y,-.05,-.01)); seat=st(z,.86,.92)*(1-st(z,1.06,1.14))*(1-st(x,.13,.18)); Q=P.copy()
    for w,sg in((chest,.024),(seat,.016)):
        I=np.where(w>0)[0]; J=np.where((z>z[I].min()-.08)&(z<z[I].max()+.08)&(x<.24))[0]
        d2=((P[I][:,None]-P[J][None])**2).sum(2); K=np.exp(-d2/(2*sg*sg))*np.clip(N[I]@N[J].T+.2,0,1)*ar[J]; K/=K.sum(1)[:,None]; G=K@P[J]; F=P.copy(); F[I]=G; GG=K@F[J]; Q[I]+=w[I][:,None]*((2*G-GG)-P[I])
    return Q
