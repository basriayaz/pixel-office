"""High heels. The foot is bent into the shoe in the rest shape itself and hangs rigidly on the foot bone, so every motion made for flat feet still works:
in Unreal she only has to stand higher by LIFT. Run inside Blender after ortak_giysi.py. bend(X) moves body points; pump()/boot()/sandal() build the shoes."""
import numpy as np, math
TH=math.radians(37); AY,AZ=.030,.082      # the ankle: side-to-side axis
BY,BZ=-.098,.012                           # the ball, where the toes bend back
def rot(y,z,cy,cz,a): c,s=np.cos(a),np.sin(a); return cy+(y-cy)*c-(z-cz)*s,cz+(y-cy)*s+(z-cz)*c
sm3=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def bend(X):
    """flat foot -> foot in a heel; points above the ankle stay"""
    X=np.array(X,float); y,z=X[:,1].copy(),X[:,2].copy(); f=np.clip((AY+.012-y)/.07,0,1); w=sm3((AZ+.034+.030*f-z)/.062)     # how far below the ankle
    toe=sm3((BY+.012-y)/.024)*(z<.16); y1,z1=rot(y,z,BY,BZ,-TH*toe); y2,z2=rot(y1,z1,AY,AZ,TH*w); X[:,1]=y2; X[:,2]=z2; return X
b_=bend(np.array([[.08,BY,.0],[.08,-.17,.0],[.08,.05,.0]])); FLOOR=float(b_[:2,2].min())-.0045; LIFT=-FLOOR   # sole thickness under the ball
# ---- the body with the bent foot, and shoes as skins round it
M_=18
def per_(P,q):
    P=np.asarray(P,float); i=np.floor(q).astype(int); t=(q-i)[...,None]; a,b,c,d=[P[(i+k)%M_] for k in(-1,0,1,2)]; return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
OUT=np.array([(.077,.080),(.094,.073),(.1025,.052),(.1010,.022),(.1030,-.008),(.1130,-.038),(.1200,-.066),(.1135,-.098),(.0970,-.131),(.0805,-.161),(.0655,-.131),(.0485,-.098),(.0410,-.066),(.0430,-.038),(.0490,-.008),(.0515,.022),(.0515,.052),(.060,.073)])
TOP_=np.array([(.077,.097,.060),(.094,.089,.055),(.1070,.062,.036),(.1115,.030,.010),(.1175,-.002,-.016),(.1195,-.029,-.028),(.1130,-.048,-.0265),(.1010,-.057,-.0215),(.0905,-.061,-.0180),(.081,-.062,-.0165),(.0715,-.061,-.0160),(.0615,-.057,-.0155),(.0510,-.048,-.0155),(.0425,-.029,-.0140),(.0400,-.002,-.004),(.0425,.030,.017),(.0470,.062,.038),(.060,.089,.055)])
def zsole(y): return np.interp(y,[-.17,-.150,-.120,-.060,-.036,-.012,.018,.048,.085],[-.0585,-.0605,-.0628,-.0629,-.0612,-.0500,-.0265,-.0055,.0025])
def outl(q,off=0.):
    p=per_(OUT,q); e=1e-3; t=per_(OUT,q+e)-per_(OUT,q-e); t/=np.linalg.norm(t,axis=-1,keepdims=True); n=np.stack([-t[...,1],t[...,0]],-1); s=np.sign(((p-OUT.mean(0))*n).sum(-1,keepdims=True).mean()); return p+n*s*off,n*s
class Shoe:
    """parts of the left shoe, on its own sheet of 1 x 1: upper (0..1, 0..0.4), lining, sole, heel, trims"""
    def __init__(s,foot): s.V=[];s.Q=[];s.U=[];s.k=0; s.foot=foot
    def grid(s,P,close,uv):
        r,c=P.shape[:2]
        for i in range(r-1):
            for j in range(c if close else c-1): k=(j+1)%c; s.Q.append(tuple(s.k+a*c+b for a,b in((i,j),(i,k),(i+1,k),(i+1,j)))); s.U.append([uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)])
        s.V.append(P.reshape(-1,3)); s.k+=r*c
    def out(s,P,t):
        """keep the leather outside the foot"""
        X=P.reshape(-1,3).copy()
        for _ in range(3): p,n,ok=near(s.foot,X,.03); h=((X-p)*n).sum(1); m=ok&(h<t); X[m]+=n[m]*np.minimum(t-h[m],.012)[:,None]
        return X.reshape(P.shape)
    def shell(s,top=TOP_,nr=16,toe=.015,thick=.0016):
        nc=M_*6; q=np.arange(nc)/6.; o,n=outl(q); i=per_(top,q); f=np.interp(np.minimum(q,M_-q),[0,3,5,7,9],[0,0,.35,.9,1])[:,None]; z0=zsole(o[:,1]); A=np.c_[o,z0]; h=(i[:,2]-z0)[:,None]; n3=np.c_[n,np.zeros(nc)]; up=np.array([0,0,1.]); hv=np.interp(np.minimum(q,M_-q),[0,4,6,8,9],[.0,.022,.020,.016,.012])[:,None]
        P1=A+up*(h*.40*(1-f)+hv*f)+n3*.004; P2=(i-up*h*.30+n3*.002)*(1-f)+(i+np.c_[(o-i[:,:2])*.45,np.zeros(nc)-.0008])*f; v=np.linspace(0,1,nr)[:,None,None]; P=(1-v)**3*A+3*(1-v)**2*v*P1+3*(1-v)*v*v*P2+v**3*i; P=s.out(P,.0016)
        for _ in range(2): P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
        P=.25*np.roll(P,1,1)+.5*P+.25*np.roll(P,-1,1); P[:,54]=P[:,54]; P=s.out(P,.0012)
        for r_,k_ in((nr-1,1.),(nr-2,.75),(nr-3,.45),(nr-4,.2)): p_,n_,ok=near(s.foot,P[r_],.02); P[r_]=np.where(ok[:,None],P[r_]*(1-k_)+(p_+n_*.0016)*k_,P[r_]); P[r_]=cyc(P[r_],2)
        s.grid(P,True,lambda r,c:(c/nc,.40*r/(nr-1))); s.upper=P
        e=P[-1]; l=P[-2]-e; l/=np.linalg.norm(l,axis=1)[:,None]; g_=lambda R:near(s.foot,R,.05)[1]; s.grid(np.array([e,e-l*.0005-g_(e)*.0006,e-g_(e)*.0014,P[-2]-g_(P[-2])*.0013,P[-3]-g_(P[-3])*.0013]),True,lambda r,c:(c/nc,.42+.02*r)); return P
    def sole(s,front=.0045,arch=.0032):
        nc=M_*6; q=np.arange(nc)/6.; R=[]
        for off,dz in((-.0004,.0012),(.0014,.0008),(.0018,-.0010),(.0014,-1.),(-.0014,-1.15)): o,_=outl(q,off); t=np.interp(o[:,1],[-.05,-.01],[front,arch]); R.append(np.c_[o,zsole(o[:,1])+(dz if dz>-.5 else dz*t)])
        P=np.array(R); s.grid(P,True,lambda r,c:(c/nc,.50+.03*r/4)); b=P[-1]; ax=(b+b[(-np.arange(nc))%nc])/2; ax[:,2]=zsole(ax[:,1])-np.interp(ax[:,1],[-.05,-.01],[front,arch])*1.15; B_=np.array([b*(1-t)+ax*t for t in(0,.34,.67,1)]); s.grid(B_,True,lambda r,c:(.02+(B_[r][c%nc][0]-.03)*2,.56+(B_[r][c%nc][1]+.17)*1.2)); s.bottom=P[-1]
        # insole, seen over the edge
        I_=np.array([np.c_[outl(q,-.002)[0]*(1-t)+ax[:,:2]*t,zsole(outl(q,-.002)[0][:,1]*(1-t)+ax[:,1]*t)+.0012] for t in(0,.5,1)]); s.grid(I_[::-1],True,lambda r,c:(.55,.60+.02*r))
    def heel(s,tip=.0050,top=(.0225,.0235),cy=.0585,ty=.0740,p=2.7):
        a=np.linspace(0,2*np.pi,24,endpoint=False); R=[]
        for t in np.linspace(0,1,15): w=(1-t)**p; rx,ry=tip+(top[0]-tip)*w,tip+(top[1]-tip)*w; y=ty+(cy-ty)*(1-t)**1.6; X=.077+rx*np.cos(a); Yy=y+ry*np.sin(a); z0=zsole(Yy)-.0030; R.append(np.c_[X,Yy,z0*(1-t)+(FLOOR+.0030)*t])
        R+=[np.c_[.077+tip*1.04*np.cos(a),ty+tip*1.04*np.sin(a),np.full(24,FLOOR+.0028)],np.c_[.077+tip*1.04*np.cos(a),ty+tip*1.04*np.sin(a),np.full(24,FLOOR)],np.c_[np.full(24,.077),np.full(24,ty),np.full(24,FLOOR)]]; P=np.array(R); s.grid(P,True,lambda r,c:(.60+.38*c/24,.60+.30*min(r,14)/14 if r<15 else .93+.01*(r-15)))
    def strap(s,C,w=.0032,t=.0013,n=40,close=False,clear=.0004):
        """a leather strap over the skin through the points C"""
        C=np.array(C,float); L=[]; Q_=np.vstack([C[-1:],C,C[:2]]) if close else np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]])
        for i in range(1,len(Q_)-2):
            for x in np.linspace(0,1,14,endpoint=False): a,b,c,d=Q_[i-1:i+3]; L.append(.5*(2*b+(c-a)*x+(2*a-5*b+4*c-d)*x*x+(3*b-a-3*c+d)*x**3))
        L=np.array(L if close else L+[C[-1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([L,L[:1]]) if close else L,axis=0),axis=1))]; u=np.linspace(0,d[-1],n,endpoint=not close); LL=np.vstack([L,L[:1]]) if close else L; o=np.stack([np.interp(u,d,LL[:,k]) for k in range(3)],1)
        for _ in range(4):
            p_,nn,ok=near(s.foot,o,.03); hh=((o-p_)*nn).sum(1); o=np.where((ok&(hh<clear+t))[:,None],p_+nn*(clear+t),o)
            for _k in range(3): o=cyc(o,1) if close else np.vstack([o[:1],.25*o[:-2]+.5*o[1:-1]+.25*o[2:],o[-1:]])
        p_,nn,ok=near(s.foot,o,.03); T=np.roll(o,-1,0)-np.roll(o,1,0) if close else np.gradient(o,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; nn=nn-T*(nn*T).sum(1)[:,None]; nn/=np.linalg.norm(nn,axis=1)[:,None]; S_=np.cross(T,nn); R=np.array([o+S_*a*w+nn*b*t for a,b in((-1,-.6),(-1,.5),(-.8,1),(.8,1),(1,.5),(1,-.6))]); s.grid(R.transpose(1,0,2) if not close else np.vstack([R.transpose(1,0,2),R.transpose(1,0,2)[:1]]),True,lambda r,c:(.02+.9*r/n,.96+.006*c))
    def build(s,name,mat,grow=0):
        out=[]; V=np.vstack(s.V)
        for sd,sg in(("L",1),("R",-1)):
            D=Mesh.__new__(Mesh); D.X=V*np.array([sg,1,1]); D.T=np.zeros((0,3),int); D.UV=np.zeros((0,3,2)); D.quads=s.Q if sg>0 else [f[::-1] for f in s.Q]; D.quv=s.U if sg>0 else [u[::-1] for u in s.U]; W=np.zeros((len(V),len(bones))); up=sm3((V[:,2]-.088)/.05); W[:,bones.index("CC_Base_%s_Foot"%sd)]=1-up; W[:,bones.index("CC_Base_%s_CalfTwist02"%sd)]=up; D.W=W; o=D.build(name+"_"+sd,mat)
            bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.00002); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); out.append(o)
        return out
def heel_body():
    """her own foot in the heel shape, hung on the foot bone alone"""
    me=body.data; w=np.array(body.matrix_world); wi=np.linalg.inv(w); ks=list(me.shape_keys.key_blocks) if me.shape_keys else [me]; n=len(me.vertices); R=np.empty(n*3); (ks[0].data if me.shape_keys else me.vertices).foreach_get("co",R); G=R.reshape(-1,3)@w[:3,:3].T+w[:3,3]; m=G[:,2]<.17; N=G.copy(); N[m]=bend(G[m]); D=((N-G)@wi[:3,:3].T).ravel()
    for k in ks: d=k.data if me.shape_keys else me.vertices; X=np.empty(n*3); d.foreach_get("co",X); d.foreach_set("co",(X+D).astype(np.float32))
    if me.shape_keys: X=np.empty(n*3); ks[0].data.foreach_get("co",X); me.vertices.foreach_set("co",X)
    for sd,sg in(("L",1),("R",-1)):
        f=body.vertex_groups["CC_Base_%s_Foot"%sd]; T=[g for g in body.vertex_groups if "_%s_"%sd in g.name and "Toe" in g.name]; ids={g.index for g in T}; 
        for v in me.vertices:
            s_=sum(g.weight for g in v.groups if g.group in ids)
            if s_>0: f.add([v.index],s_,"ADD")
        for g in T: g.remove(range(n))
    global BP,wall; BP=BP.copy(); k=BP[:,2]<.17; BP[k]=bend(BP[k]); wall=wall_of(BP,BT); me.update(); return wall
