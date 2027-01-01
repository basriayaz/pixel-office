"""T-shirt: front, back and two set-in sleeves, sewn and draped while the arms come down."""
import sys,os,time,numpy as np; Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kumas import *
B=np.load(Y+"beden.npz"); BX,BT=B["X"],B["T"]; BX=np.array([underwear(x,BT) for x in BX]); H0=.011; t0=time.time()
mir=lambda p:p[::-1]*[-1,1]
# length over the body is longer than the height on it: the front goes over the bust, the back over the shoulder blades
UP={True:.055,False:.018}; LOW={True:.030,False:.0}
def lay(p,front):
    p=np.array(p,float); y=p[:,1].copy(); p[:,1]=np.where(y>1.377,1.377+(y-1.377)*(1+UP[front]/.161),y)
    k=np.clip((1.30-y)/(1.30-HEM),0,1)*np.clip(1-(p[:,0]/.18)**2,0,1); p[:,1]-=LOW[front]*k; return p
def unlay(z,front): return np.where(z>1.377,1.377+(z-1.377)/(1+UP[front]/.161),np.maximum(z,HEM))
# pattern, metres: x from the centre, y = height on the body
CROP="crop" in sys.argv; TOP=1.538; HEM=1.218 if CROP else 1.105   # crop: ends just over the waist, hanging free
def body_piece(front):
    neck=curve([(0,1.468),(.030,1.474),(.054,1.500),(.066,TOP)] if front else [(0,1.522),(.034,1.525),(.056,1.531),(.066,TOP)],12)
    sh=curve([(.066,TOP),(.168,1.514)],9); ah=curve([(.168,1.514),(.156,1.478),(.164,1.446),(.188,1.424),(.228,1.417)] if front else [(.168,1.514),(.162,1.478),(.169,1.446),(.190,1.424),(.220,1.417)],16)
    side=curve([(.228,1.417),(.238,1.377),(.226,1.31),(.200,1.235),(.190,1.19),(.188,HEM)] if front else [(.220,1.417),(.228,1.377),(.212,1.31),(.186,1.235),(.180,1.19),(.182,HEM)],28);
    if CROP: side=curve([(.228,1.417),(.234,1.377),(.210,1.31),(.174,1.255),(.162,HEM-.024)] if front else [(.220,1.417),(.224,1.377),(.198,1.31),(.166,1.255),(.156,HEM-.020)],21)
    hx=side[-1][0]; hem=lay(curve([(hx,side[-1][1]),(hx*.55,HEM-.007),(0,HEM)] if CROP else [(hx,HEM),(0,HEM)],17),front)
    neck,sh,ah,side,hem=(lay(neck,front),lay(sh,front),lay(ah,front),lay(side,front),hem)
    sh=sh+np.c_[np.zeros(len(sh)),.0015*np.sin(np.linspace(0,np.pi,len(sh)))]
    return [("neckL",neck),("shL",sh),("ahL",ah),("sideL",side),("hem",np.vstack([hem,mir(hem)[1:]])),("sideR",mir(side)),("ahR",mir(ah)),("shR",mir(sh)),("neckR",mir(neck))]
def torso(sg):
    def f(P):
        x,z=P.T; z=unlay(z,sg<0); w=np.interp(z,[1.10,1.19,1.24,1.31,1.38,1.54],[.185,.171,.174,.205,.227,.227]); s=np.clip(x/w,-1,1); d=np.interp(z,[1.10,1.25,1.38,1.46,1.54],[.13,.14,.17,.13,.07]); return np.c_[x*np.interp(z,[1.417,1.47],[.9,1]),.025+sg*d*np.sqrt(1-s*s*.98),z+np.interp(z,[1.377,1.47],[0,.055])]
    return f
g=Garment(); g.piece("on",body_piece(True),H0,torso(-1)); g.piece("arka",body_piece(False),H0,torso(1))
b_,cap,SL=.137,.088,.165   # half width, cap height, length at the centre
for s,sg in(("L",1),("R",-1)):
    a=np.array([sg*.151,.046,1.5]); d=np.array([sg*.231,-.005,-.133]); d/=np.linalg.norm(d); up=np.array([0,0,1.])-d*d[2]; up/=np.linalg.norm(up); fr=np.array([0,-1.,0]); fr-=d*(fr@d); fr/=np.linalg.norm(fr)
    capF=curve([(0,0),(.040,-.010),(.076,-.042),(.106,-.074),(b_,-cap)],16); capB=curve([(0,0),(.045,-.009),(.082,-.038),(.110,-.071),(b_,-cap)],16); un=curve([(b_,-cap),(b_-.008,-SL)],5); cu=curve([(b_-.008,-SL),(-b_+.008,-SL)],24)
    def place(P,a=a,d=d,up=up,fr=fr):
        q=P[:,0]/b_*np.pi*.97; r=.066; return a+np.array([0,0,.012])+np.outer(-P[:,1]+.018,d)+r*(np.outer(np.cos(q),up)+np.outer(np.sin(q),fr))
    g.piece("kol"+s,[("capF",capF),("unF",un),("cuff",cu),("unB",mir(un)),("capB",mir(capB))],H0,place)
P=[(("on","sh"+s),("arka","sh"+s),False) for s in"LR"]+[(("on","side"+s),("arka","side"+s),False) for s in"LR"]
for s in"LR":
    P+=[(("kol"+s,"unF"),("kol"+s,"unB"),True)]
    for pc,c,cf in(("on","capF",False),("arka","capB",True)): P+=[(("kol"+s,c),(pc,"ah"+s),cf if s=="L" else not cf)]
g.sew(P); print("TI verts",len(g.X),"tris",len(g.T),"rim",len(g.rim),flush=True)
N=[90,70,int(sys.argv[-1]) if sys.argv[-1].isdigit() else 0]; tot=80
def body(k): k=min(max(k,0),1)*8; i=min(int(k),7); return BX[i]+(BX[i+1]-BX[i])*(k-i)
cache={}
def wall(base):
    def f(st,X):
        k=min(1,max(0,(base+st-25)/tot)); k=round(k*20)/20
        if k not in cache: cache.clear(); cache[k]=wall_of(body(k),BT)
        return near(cache[k],X)
    return f
def hold():
    # the tail is tucked: the hem stays at its height; the neck points are held until the tee has settled
    h=np.array(sorted(set(g.side[("on","hem")]+g.side[("arka","hem")]))); nk=[g.side[("on","shL")][0],g.side[("on","shR")][-1]]; NP=np.array([[.066,.045,1.551],[-.066,.045,1.551]])
    def f(st,Y):
        if not CROP: Y[h,2]=np.maximum(Y[h,2],1.128) if lv==0 and st<25 else 1.128
        Y[nk]+=(NP-Y[nk])*.3
        if not CROP and (lv or st>25):  # tucked in: near the waistband the cloth comes in to the body
            z=Y[:,2]; w=np.where(z<1.25)[0]; h_=((Y[w]-g.Pn[w])*g.Nn[w]).sum(1); lim=.0035+np.clip(z[w]-1.194,0,1)*.7; o=np.clip(h_-lim,0,.004); Y[w]-=g.Nn[w]*o[:,None]
    return h,f
def rib():
    # ribbing: the neck edge is a little shorter than the opening it is sewn to
    ed=set(map(tuple,np.sort(np.array([(a,b) for p in("on","arka") for q in("neckL","neckR") for a,b in zip(g.side[(p,q)],g.side[(p,q)][1:])]),1).tolist())); m=np.array([tuple(e) in ed for e in g.E.tolist()]); g.L[m]*=.97; return m.sum()
base=0
for lv,n in enumerate(N):
    if not n: continue
    if lv==2: low=(g.T,g.C,g.TP,len(g.X),{k:list(v) for k,v in g.side.items()})
    if lv: g.finer()
    print("TI rib",rib(),flush=True); h,f=hold(); g.drape(n,wall(base),kt=.85,kc=.35,kb=[.10,.08,.08][lv],it=3,sub=[5,8,10][lv],mu=[.08,.1,.12][lv],th=.0032,extra=f,every=[2,3,4][lv],damp=[.95,.93,.85][lv],g=[9.8,9.8,2.5][lv],name="tee%d"%lv); base+=n
p,q=g.vuv(); np.savez(Y+("crop.npz" if CROP else "tisort.npz"),X=g.X,T=g.T,C=g.C,TP=g.TP,names=np.array(g.names),body=body(1),bt=BT,T1=low[0],C1=low[1],TP1=low[2],n1=low[3],**{"s_%s_%s"%k:np.array(v) for k,v in low[4].items()}); print("TI done",round(time.time()-t0,1),len(g.X))
