"""Jeans: two fronts and two backs with a real crotch curve; high waist, slim straight leg, a little long so that the denim breaks at the shoe."""
import sys,os,time,numpy as np; Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kumas import *
B=np.load(Y+"beden.npz"); BX,BT=B["X"],B["T"]; X1=underwear(BX[8],BT); H0=.015; t0=time.time(); WA=1.155; HEM=.084
mid=X1[(np.abs(X1[:,0])<.006)&(X1[:,2]>.7)&(X1[:,2]<1.05)]; print("KO crotch z",mid[:,2].min().round(3),flush=True)
mir=lambda p:p[::-1]*[-1,1]
def panel(front):
    if front:
        cf=curve([(.006,WA),(.002,1.07),(.0,.99),(-.012,.938),(-.044,.913)],20); ins=curve([(-.044,.913),(-.018,.77),(.014,.5),(.020,.28),(.022,HEM)],56); hem=curve([(.022,HEM),(.190,HEM)],12)
        out=curve([(.190,HEM),(.192,.28),(.202,.5),(.238,.72),(.254,.86),(.254,.96),(.236,1.06),(.186,WA)],72); w=curve([(.186,WA),(.006,WA)],13)
    else:
        cf=curve([(.036,WA+.018),(.020,1.08),(.003,1.0),(-.020,.940),(-.100,.909)],24); ins=curve([(-.100,.909),(-.042,.77),(.008,.5),(.016,.28),(.018,HEM)],56); hem=curve([(.018,HEM),(.204,HEM)],13)
        out=curve([(.204,HEM),(.206,.28),(.218,.5),(.258,.72),(.276,.86),(.276,.96),(.262,1.06),(.216,WA)],72); w=curve([(.216,WA),(.036,WA+.018)],13)
    return [("cf",cf),("ins",ins),("hem",hem),("out",out),("bel",w)]
HZ=.088
def zmap(y):
    """the leg ends just over the shoe; a few spare millimetres are taken up behind the knee and at the ankle"""
    from math import erf
    F=lambda m,w:np.array([.5*(1+erf((v-m)/w)) for v in np.ravel(y)]).reshape(np.shape(y)); return y+(HZ-HEM)*(1-(.55*F(.50,.075)+.45*F(.16,.055)))
def place(front,sg):
    S=dict(panel(front)); o=S["out"]; n=S["ins"][::-1]; f=-1 if front else 1
    def q(P):
        x=P[:,0]*sg; y=P[:,1]; ox=np.interp(y,o[:,1],o[:,0]); ix=np.interp(y,n[:,1],n[:,0]); a=np.clip(x/ox,0,1)*np.pi/2
        w=np.interp(y,[.86,.97,1.07,WA],[.200,.200,.185,.150]); d=np.interp(y,[.86,.97,1.07,WA],[.135,.150,.135,.115]); cy=.02; U=np.c_[w*np.sin(a),cy+f*d*np.cos(a)]; neg=x<0; U[neg]=np.c_[np.full(neg.sum(),.002),cy+f*(d[neg]+x[neg]*(2.2 if front else 1.2))]
        s=(2*(x-ix)/(ox-ix)-1)*np.pi/2; ax=np.interp(y,[.057,.566,1.047],[.080,.089,.096]); ay=np.interp(y,[.057,.566,1.047],[.030,.010,.005]); r=np.interp(y,[.05,.5,.8],[.062,.066,.088]); G=np.c_[ax+r*np.sin(s),ay+f*r*np.cos(s)]
        k=np.clip((y-.83)/.085,0,1); k=(k*k*(3-2*k))[:,None]; R=G*(1-k)+U*k; return np.c_[R[:,0]*sg,R[:,1],zmap(y)]
    return q
g=Garment()
for f,nm in((True,"on"),(False,"arka")):
    g.piece(nm+"L",panel(f),H0,place(f,1)); g.piece(nm+"R",[(n,mir(p)) for n,p in panel(f)[::-1]],H0,place(f,-1))
P=[(("onL","cf"),("onR","cf"),True),(("arkaL","cf"),("arkaR","cf"),True)]+[(("on"+s,e),("arka"+s,e),False) for s in"LR" for e in("ins","out")]
g.sew(P); print("KO verts",len(g.X),"tris",len(g.T),"rim",len(g.rim),flush=True)
ft=BT[X1[BT][:,:,2].min(1)>.10]; bv=wall_of(np.vstack([X1,B["SX"]]),np.vstack([ft,B["ST"]+len(X1)])); wall=lambda st,X:near(bv,X)   # the shoes instead of the bare feet
N=[80,60,int(sys.argv[-1]) if sys.argv[-1].isdigit() else 0]
for lv,n in enumerate(N):
    if not n: continue
    if lv==2: low=(g.T,g.C,g.TP,len(g.X),{k:list(v) for k,v in g.side.items()})
    if lv: g.finer()
    W=np.array(sorted({i for p in("onL","onR","arkaL","arkaR") for i in g.side[(p,"bel")]})); E_=np.array(sorted({i for p in("onL","onR","arkaL","arkaR") for i in g.side[(p,"hem")]}))
    pc_,q_=g.vuv(); hb=np.where(q_[:,1]<HEM+.022)[0]; hz=HZ+(q_[hb,1]-HEM)-.006*np.where(pc_[hb]>1,1,-1)*0
    def f(st,Y): Y[W,2]=WA; h_=((Y[W]-g.Pn[W])*g.Nn[W]).sum(1); Y[W]-=g.Nn[W]*np.clip(h_-.008,0,.003)[:,None]; Y[hb,2]=hz   # the turned hem is double and stays straight
    g.drape(n,wall,kt=1,kc=.7,kb=[.35,.35,.35][lv],it=3,sub=[6,9,11][lv],mu=[.15,.2,.2][lv],th=.0065,extra=f,every=[1,3,4][lv],damp=[.93,.9,.85][lv],g=[9.8,9.8,2.5][lv],name="kot%d"%lv)
np.savez(Y+"kot.npz",X=g.X,T=g.T,C=g.C,TP=g.TP,names=np.array(g.names),body=X1,bt=BT,T1=low[0],C1=low[1],TP1=low[2],n1=low[3],**{"s_%s_%s"%k:np.array(v) for k,v in low[4].items()}); print("KO done",round(time.time()-t0,1),len(g.X))
