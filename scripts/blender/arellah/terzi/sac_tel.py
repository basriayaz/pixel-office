"""Hair made of single strands for Unreal's groom: the locks of sac_modeller.py, each filled with its own hairs.
blender -b kombin_3.blend -P sac_tel.py -- NAME [strands] -> aktarim/Tel_NAME.abc"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); s_=open(HERE+"/sac.py").read(); i=s_.index("for o in list(sc.objects):\n    if o.name in(\"Bang\""); exec(compile(s_[:i].replace("os.path.abspath(__file__)","'%s/x'"%HERE),"sac","exec"))
TOTAL=int(A_[1]) if len(A_)>1 else 36000; NP=int(os.environ.get("NOKTA","26"))
class Tel(Sac):
    """collects the locks instead of making ribbons"""
    def __init__(s): s.L=[]
    def card(s,c,w,col,blunt=0,seg=None,roll=0.,arch=.10,nrm=None,tip=.75,root=.7,flip=0,own=1.):
        c=np.array(c,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        if d[-1]<.008: return
        u=np.linspace(0,1,NP); o=np.stack([np.interp(u*d[-1],d,c[:,k]) for k in range(3)],1)
        for _ in range(2): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
        if nrm is None: n=None
        else: nrm=np.asarray(nrm,float); n=np.stack([np.interp(u*d[-1],d,nrm[:,k]) for k in range(3)],1) if len(nrm)==len(c) else nrm*np.ones_like(o)
        s.L.append((o,w,int(col),blunt,d[-1],n,own))
    def strands(s,total):
        """fill the locks: denser ones get more hairs; every hair has its own place, length and small bends"""
        dn=np.array([[1.,.95,1.,.55,.45,.16,.12,.03][l[2]]*l[1] for l in s.L]); cnt=np.maximum(2,np.round(dn/dn.sum()*total)).astype(int); O=np.stack([l[0] for l in s.L]); T=nz(np.gradient(O,axis=1)); p,n1,ok=near(SW,O.reshape(-1,3),.30); n1=n1.reshape(O.shape); hd=sm3((O[...,2:3]-1.63)/.08); ax=axisn(O.reshape(-1,3)).reshape(O.shape); N=nz(n1*hd+ax*(1-hd))
        for k,l in enumerate(s.L):
            if l[5] is not None: N[k]=l[5]
        N=nz(N-T*(N*T).sum(2,keepdims=True)); S=np.cross(T,N); k=np.repeat(np.arange(len(s.L)),cnt); m=len(k); u=np.linspace(0,1,NP)[None]; W=np.array([l[1] for l in s.L])[k][:,None]; Ln=np.array([l[4] for l in s.L])[k][:,None]; bl=np.array([l[3] for l in s.L])[k]; own=np.array([l[6] for l in s.L])[k][:,None]
        a=rng.uniform(0,2*np.pi,(m,1)); r=np.sqrt(rng.random((m,1))); x=r*np.cos(a); y=r*np.sin(a); pr=.95-.45*sm3((u-.35)/.65)*rng.uniform(.4,1.,(m,1)); tw=rng.normal(0,.5,(m,1))*u; xx=x*np.cos(tw)-y*np.sin(tw); yy=x*np.sin(tw)+y*np.cos(tw)
        # small bends of its own, in two sizes; a few hairs stray further
        st=np.where(rng.random((m,1))<.055,rng.uniform(2.5,6.,(m,1)),1.)*own; g=sm3(u*Ln/.06); ph=rng.uniform(0,6.3,(m,4)); s1=u*Ln; w1=rng.uniform(.05,.13,(m,1)); w2=rng.uniform(.014,.035,(m,1)); b1=.0011*st*g; b2=.00022*st*g; fx=b1*np.sin(2*np.pi*s1/w1+ph[:,:1])+b2*np.sin(2*np.pi*s1/w2+ph[:,1:2]); fy=b1*np.sin(2*np.pi*s1/(w1*1.23)+ph[:,2:3])+b2*np.sin(2*np.pi*s1/(w2*.87)+ph[:,3:4])
        ox=xx*W*.72*pr+fx; oy=yy*W*.34*pr+fy; P=O[k]+S[k]*ox[...,None]+N[k]*oy[...,None]
        # each hair ends where it likes: blunt cuts almost together
        e=np.where(bl==1,rng.uniform(.955,1.,m),1-.30*rng.random(m)**2.2); q=np.linspace(0,1,NP)[None]*e[:,None]*(NP-1); j=np.minimum(q.astype(int),NP-2); f=(q-j)[...,None]; r_=np.arange(m)[:,None]; P=P[r_,j]*(1-f)+P[r_,j+1]*f
        # roots sit in the scalp
        p,nn,ok=near(wall,P[:,0],.05); on=ok&(np.linalg.norm(P[:,0]-p,axis=1)<.02); d0=(p-nn*.0006-P[:,0])*on[:,None]; P+=d0[:,None]*(1-sm3(u/.10))[...,None]
        # the first centimetres run over the skin, not under it
        for c in range(1,9): q_=P[:,c]; hi=np.where(q_[:,2]>1.60)[0]; p,nn,ok=near(wall,q_[hi],.05); h=((q_[hi]-p)*nn).sum(1); t=.0014+.0016*rng.random(len(hi))*min(1,c/3); k=ok&(h<t); q_[hi[k]]+=nn[k]*(t-h)[k][:,None]
        return P
def fill(P):
    """hair where bare scalp still shows (the front of the parting), and fine short hairs along the hairline"""
    from mathutils.kdtree import KDTree
    def tree(q):
        t=KDTree(len(q)); [t.insert(v,i) for i,v in enumerate(q)]; t.balance(); return t
    seen=tree(P[:,1:7].reshape(-1,3)[::2]); rt=tree(P[:,0]); G,_=roots(2600,thr=.42); bare=np.array([seen.find(g)[2]>.0040 for g in G]); G=G[bare]; out=[]; u=np.linspace(0,1,P.shape[1])
    if len(G):
        g=np.repeat(G,9,0)+rng.normal(0,.0011,(len(G)*9,3)); j=np.array([rt.find_n(v,14)[rng.integers(14)][1] for v in g]); Q=P[j].copy(); L=np.linalg.norm(np.diff(Q,axis=1),axis=2).sum(1)[:,None]; w=1-sm3(u[None]*L/rng.uniform(.035,.07,(len(g),1))); Q+=(g-Q[:,0])[:,None]*w[...,None]; out.append(Q)
    B,_=roots(1500,thr=.10,hi=.60); b=np.repeat(B,2,0)+rng.normal(0,.0009,(len(B)*2,3)); j=np.array([rt.find(v)[1] for v in b]); S=P[j]; d=np.linalg.norm(np.diff(S,axis=1),axis=2).sum(1); e=np.clip(rng.uniform(.007,.024,len(b))/d,0,1); q=u[None]*e[:,None]*(P.shape[1]-1); i=np.minimum(q.astype(int),P.shape[1]-2); t=(q-i)[...,None]; r=np.arange(len(b))[:,None]; Q=S[r,i]*(1-t)+S[r,i+1]*t; out.append(Q+(b-Q[:,0])[:,None]+rng.normal(0,.0016,(len(b),1,3))*(u**1.5)[None,:,None])
    N=np.concatenate(out)
    for c in range(P.shape[1]):   # over the skin, roots in it
        q_=N[:,c]; hi=np.where(q_[:,2]>1.60)[0]; p,nn,ok=near(wall,q_[hi],.05); h=((q_[hi]-p)*nn).sum(1); t=-.0004 if c==0 else .0006+.0018*min(1,c/6)*rng.random(len(hi)); k=ok&((h<t)|(c==0)); q_[hi[k]]+=nn[k]*(t-h)[k][:,None]
    print("SF bare",len(G),"added",len(N),flush=True); return np.concatenate([P,N]),2*len(B)
exec(open(HERE+"/sac_modeller.py").read()); H=Tel(); MODEL[NAME](H); P,FINE=fill(H.strands(TOTAL)); R=np.einsum("ij,mnj->mni",HI,np.concatenate([P,np.ones((*P.shape[:2],1))],2))[...,:3]; np.save(Y+"tel_%s.npy"%NAME,R.astype(np.float32)); print("ST",NAME,"locks",len(H.L),"strands",len(R),"points",R.shape[1],R.reshape(-1,3).min(0).round(3),R.reshape(-1,3).max(0).round(3),flush=True)
def write(R,name):
    bpy.ops.wm.read_factory_settings(use_empty=True); hc=bpy.data.hair_curves.new("Sac"); hc.add_curves([R.shape[1]]*len(R)); hc.attributes["position"].data.foreach_set("vector",R.astype(np.float32).ravel()); rad=hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT"); u=np.linspace(0,1,R.shape[1]); rad.data.foreach_set("value",np.tile((.000042*(1-.55*u**3)).astype(np.float32),len(R))); o=bpy.data.objects.new("Sac",hc); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active=o
    out=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/Tel_%s.abc"%name); bpy.ops.wm.alembic_export(filepath=out,selected=True,start=1,end=1,global_scale=100.); print("ST done",name,len(R),os.path.getsize(out)//1000000,"MB",round(time.time()-t0,1))
write(R[:-FINE],NAME); write(R[-FINE:],NAME+"_tuy")   # the fine hairs of the hairline never swing: a groom of their own
