"""The wardrobe's patterns. blender -b -P kalip.py -- NAME [fine steps]: cuts, sews and drapes one garment -> d_NAME.pkl (mesh, pattern place, what has to be drawn on it)."""
import sys,os,time,pickle,numpy as np,math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/")
from kumas import *
B=np.load(Y+"beden.npz"); BT=B["T"]; BX=np.array([underwear(x,BT) for x in B["X"]]); mir=lambda p:p[::-1]*[-1,1]; t0=time.time(); C_=curve
TOP=1.538
class Kalip:
    def __init__(s,h0=.012): s.g=Garment(); s.h=h0; s.P=[]; s.sides={}; s.lines=[]; s.sewn=[]; s.pin=[]; s.sg={}; s.ease=[]
    def piece(s,name,sides,place,h=None): s.g.piece(name,sides,h or s.h,place); s.sides[name]=sides
    def pair(s,name,sides,place,h=None):
        """left and right panels"""
        s.piece(name+"L",sides,place(1),h); s.piece(name+"R",[(n,mir(p)) for n,p in sides[::-1]],place(-1),h); s.sg[name+"R"]=-1
    def sew(s,a,b,flip=False): s.sewn.append((a,b,flip))
    def line(s,piece,P,kind,**k): s.lines.append((piece,np.asarray(P,float),kind,k))
    def seams(s,rows=(),skip=()):
        """a seam line along every sewn edge"""
        for a,b,_ in s.sewn:
            for p,e in(a,b): s.line(p,dict(s.sides[p])[e],"ek",rows=() if e in skip else rows)
def torso(sg,front):
    """where a front (sg=-1) or back panel starts, round the trunk"""
    def f(P):
        x,y=P.T; z=unlay(y,front); w=np.interp(z,[.45,.80,.97,1.05,1.15,1.21,1.25,1.31,1.38,1.54],[.235,.235,.215,.205,.172,.160,.172,.205,.227,.227]); s=np.clip(x/np.interp(z,[.45,.80,.97,1.05,1.15,1.21,1.25,1.31,1.38,1.54],[.235,.255,.262,.245,.185,.165,.178,.205,.227,.227]),-1,1); d=np.interp(z,[.45,.85,.97,1.05,1.15,1.25,1.38,1.46,1.54],[.12,.15,.165,.155,.135,.14,.17,.13,.07]); return np.c_[w*np.sin(s*np.pi/2)*np.interp(z,[1.417,1.47],[.92,1]) if False else x*np.interp(z,[1.417,1.47],[.9,1])*(w/np.interp(z,[.45,.80,.97,1.05,1.15,1.21,1.25,1.31,1.38,1.54],[.235,.255,.262,.245,.185,.165,.178,.205,.227,.227])),.02+sg*d*np.sqrt(1-s*s*.97),z+np.interp(z,[1.377,1.47],[0,.055])]
    return f
UP={True:.055,False:.018}; LOW=[.030]
def lay(p,front,low=None):
    p=np.array(p,float); y=p[:,1].copy(); p[:,1]=np.where(y>1.377,1.377+(y-1.377)*(1+UP[front]/.161),y)
    if front: k=np.clip((1.32-y)/.09,0,1); p[:,1]-=(LOW[0] if low is None else low)*k*np.clip(1-(p[:,0]/.20)**2,0,1)
    return p
def unlay(y,front):
    z=np.where(y>1.377,1.377+(y-1.377)/(1+UP[front]/.161),y); return np.where((z<1.25)&front,z+LOW[0]*np.clip((1.25-z)/.05,0,1)*.7,z) if front else z
ARM=lambda sg:(np.array([sg*.151,.046,1.5]),np.array([sg*.439,-.013,-.254]))
def sleeve(s,name,side,b,cap,L,cuff,puff=0.,n=16,drop=(.0,.0),caps=None,flare=None):
    """set-in sleeve: half width b at the armpit, cap height, length, half width at the wrist"""
    sg=1 if side=="L" else -1; a,d=ARM(sg); d=d/np.linalg.norm(d); up=np.array([0,0,1.])-d*d[2]; up/=np.linalg.norm(up); fr=np.array([0,-1.,0]); fr-=d*(fr@d); fr/=np.linalg.norm(fr)
    F,Bk=caps or ([(0,0),(.29*b,-.11*cap),(.555*b,-.48*cap),(.775*b,-.84*cap),(b,-cap)],[(0,0),(.33*b,-.10*cap),(.60*b,-.43*cap),(.80*b,-.81*cap),(b,-cap)]); m=max(5,int((L-cap)/s.h)); un=C_([(b,-cap)]+([(x,-y) for x,y in flare] if flare else [(b*.86+cuff*.14 if L>.35 else (b+cuff)/2,-(cap+(L-cap)*.35))])+[(cuff,-L)],m); cu=C_([(cuff,-L),(-cuff,-L)],max(8,int(2*cuff/s.h)))
    def place(P):
        w=np.interp(-P[:,1],-un[:,1][::1] if un[0,1]>un[-1,1] else -un[::-1,1],un[:,0] if un[0,1]>un[-1,1] else un[::-1,0]); q=P[:,0]/np.maximum(w,.01)*np.pi*.97; r=np.maximum(np.interp(-P[:,1],[0,.2,L],[.066,.060,max(.045,cuff/np.pi*1.02)]),w/np.pi*1.03 if puff else 0); return a+np.array([0,0,.012])+np.outer(-P[:,1]+.018,d)+r[:,None]*(np.outer(np.cos(q),up)+np.outer(np.sin(q),fr))
    s.piece(name+side,[("capF",C_(F,n)),("unF",un),("cuff",cu),("unB",mir(un)),("capB",mir(C_(Bk,n)))],place); s.sew((name+side,"unF"),(name+side,"unB"),True)
def set_in(s,name,side,on="on",ar="arka"):
    for pc,c,cf in((on,"capF",False),(ar,"capB",True)): s.sew((name+side,c),(pc,"ah"+side),cf if side=="L" else not cf)
def bodice(s,neckF,neckB,side,hem,sh=(.066,.168),shz=(TOP,1.514),ah=True,low=None,n=(12,9,16),ahF=None,ahB=None,hemF=None,hemB=None,names=("on","arka"),nside=None):
    """front and back of a top or a dress in one piece each; side: [(half width front, half width back, height)...]"""
    LOW[0]=.030 if low is None else low; ns=nside or max(10,int((side[0][2]-side[-1][2])/s.h/.95))
    for fr,nm in zip((True,False),names):
        neck=C_(neckF if fr else neckB,n[0]); shl=C_([(sh[0],shz[0]),(sh[1],shz[1])],n[1]); shl=shl+np.c_[np.zeros(len(shl)),.0015*np.sin(np.linspace(0,np.pi,len(shl)))]; S=[(f if fr else b_,z) for f,b_,z in side]
        a=C_((ahF or [(sh[1],shz[1]),(.156,1.478),(.164,1.446),(.188,1.424),S[0]]) if fr else (ahB or [(sh[1],shz[1]),(.162,1.478),(.169,1.446),(.190,1.424),S[0]]),n[2]); sd=C_(S,ns); hh=(hemF if fr else hemB) or [S[-1],(0,S[-1][1])]; he=C_(hh,max(8,int(S[-1][0]/s.h)))
        E=[("neckL",neck),("shL",shl),("ahL",a),("sideL",sd)]; E=[(k,lay(p,fr)) for k,p in E]; he=lay(he,fr); he[0]=E[-1][1][-1]
        s.piece(nm,E+[("hem",np.vstack([he,mir(he)[1:]]))]+[(k[:-1]+"R",mir(p)) for k,p in E[::-1]],torso(-1 if fr else 1,fr))
    for q in "LR": s.sew((names[0],"sh"+q),(names[1],"sh"+q)); s.sew((names[0],"side"+q),(names[1],"side"+q))
def neckhold(s,pts):
    """the neck points are held where the shoulders carry them"""
    nk=[s.g.side[(p,e)][i] for p,e,i,_ in pts]; NP=np.array([q for *_,q in pts])
    def f(st,Yy): Yy[nk]=NP
    return f
NK=lambda x=.066,y=.050,z=1.552,p="on",back=(0,.1005,1.536),b="arka":[(p,"shL",0,(x,y,z)),(p,"shR",-1,(-x,y,z))]+([(b,"neckL",0,back)] if back else [])
def omuz(s,xn=.070,frac=.8,sides="LR",y=.052,t=.0042,p="on",lift=0.):
    """the garment hangs from its shoulder seams, laid along the top of her shoulders"""
    def make():
        b=wall_of(BX[8],BT)[0]; I=[];Q=[]
        for q in sides:
            l=s.g.side[(p,"sh"+q)] if (p,"sh"+q) in s.g.side else s.g.side[(p,"sh")]; l=l if q=="L" else l[::-1]; uv=dict(s.sides[p])["sh"+q]; L=np.linalg.norm(np.diff(uv,axis=0),axis=1).sum(); sg=1 if q=="L" else -1; pos=np.array([xn,y,0.])
            for i,v in enumerate(l):
                f=i/(len(l)-1)
                if f>frac: break
                x=xn+.965*L*f; h=b.ray_cast((sg*x,y,1.60),(0,0,-1))[0]; I.append(v); Q.append((sg*x,y,(h[2] if h is not None else 1.53)+t+lift))
        I=np.array(I); Q=np.array(Q)
        def f(st,Yy): Yy[I]=Q
        return f
    make.make=1; return make
def yakin(s,edges,t=.0045,pins=()):
    """edges that lie on the skin (elastic): kept close to the body; pins: (edge, index, place) hold 1.5 cm of the edge round that point"""
    def make():
        W=np.array(sorted({i for e in edges for i in s.g.side[e]})) if edges else np.zeros(0,int); I=[];Q=[]
        for (pc,e),i,pos in pins:
            l=s.g.side[(pc,e)]; uv=dict(s.sides[pc])[e]; k=(len(l)-1)//(len(uv)-1); n=len(l); c=(i%len(uv))*k; u=np.array([np.interp(np.arange(n)/k,np.arange(len(uv)),uv[:,a]) for a in(0,1)]).T
            for j in range(n):
                if np.linalg.norm(u[j]-u[c])<.018: I.append(l[j]); Q.append(np.array(pos)+np.array([(u[j]-u[c])[0],0,(u[j]-u[c])[1]]))
        I=np.array(I,int); Q=np.array(Q)
        def f(st,Yy):
            if len(W) and st>12: h_=((Yy[W]-s.g.Pn[W])*s.g.Nn[W]).sum(1); Yy[W]-=s.g.Nn[W]*np.clip(h_-t,0,.0025)[:,None]
            if len(I): Yy[I]=Q
        return f
    make.make=1; return make
def cizgi(s,edges,t=.0045,z=None,skip=0.):
    """edges laid on the body where the pattern draws them: across by the pattern, height by the body, depth by the skin"""
    def make():
        b=wall_of(BX[8],BT)[0]; I=[];Q=[]
        for pc,e in edges:
            fr=pc.startswith("on"); l=s.g.side[(pc,e)]; uv=dict(s.sides[pc])[e]; k=(len(l)-1)//(len(uv)-1); n=len(l); u=np.array([np.interp(np.arange(n)/k,np.arange(len(uv)),uv[:,a]) for a in(0,1)]).T; zz=unlay0(u[:,1],fr); zz=zz if z is None else z(zz)
            for v,x,h in zip(l,u[:,0],zz):
                if h>1.53-skip or (abs(x)>.122 and e[:4]!='neck'): continue
                g=b.ray_cast((x,-.6 if fr else .6,h),(0,1 if fr else -1,0))
                if g[0] is not None: I.append(v); Q.append((x,g[0][1]+(-t if fr else t),h))
        I=np.array(I); Q=np.array(Q)
        def f(st,Yy): Yy[I]+=(Q-Yy[I])*(.5 if st>15 else .15)
        return f
    make.make=1; return make
def bilek(s,side,name="kol",r0=.040,at=None,tot=80):
    """the end of a sleeve goes with the wrist while the arm comes down (gathered to the cuff's size)"""
    def make():
        bn=[str(b) for b in B["bones"]]; i=bn.index("CC_Base_%s_Forearm"%side); Ms=B["M"][:,i]; sg=1 if side=="L" else -1; a,d=ARM(sg); L=-dict(s.sides[name+side])["cuff"][0,1]; elb=np.array([sg*.382,.041,1.367]); wr=np.array([sg*.590,.033,1.246]); ax=(wr-elb)/np.linalg.norm(wr-elb); c=elb+ax*((at if at else L)-.267); up=np.array([0,0,1.])-ax*ax[2]; up/=np.linalg.norm(up); fr=np.array([0,-1.,0]); fr-=ax*(fr@ax); fr/=np.linalg.norm(fr); l=s.g.side[(name+side,"cuff")]; uv=dict(s.sides[name+side])["cuff"]; u=np.interp(np.linspace(0,1,len(l)),np.linspace(0,1,len(uv)),uv[:,0]); q=u/abs(uv[0,0])*np.pi; Q0=np.c_[c+r0*(np.outer(np.cos(q),up)+np.outer(np.sin(q),fr)),np.ones(len(l))]; l=np.array(l)
        def f(st,Yy):
            k=min(max((st-25)/tot,0),1)*8; j=min(int(k),7); M=Ms[j]+(Ms[j+1]-Ms[j])*(k-j); Yy[l]=(Q0@M.T)[:,:3]
        return f
    make.make=1; return make
def belotur(s,z0,z1,lim,back=True):
    """taken in at the waist: the cloth there stays near the body"""
    def f(st,Yy):
        if st<30: return
        w=np.where((Yy[:,2]>z0)&(Yy[:,2]<z1)&s.trunk&((Yy[:,1]>0) if back else True))[0]; h_=((Yy[w]-s.g.Pn[w])*s.g.Nn[w]).sum(1); Yy[w]-=s.g.Nn[w]*np.clip(h_-lim,0,.002)[:,None]
    return f
def unlay0(y,front): return np.where(y>1.377,1.377+(y-1.377)/(1+UP[front]/.161),y+(LOW[0] if front else 0)*0)
def tuck(s,zt=1.194,hem=1.128,lim=.0035,slope=.7,pieces=("on","arka")):
    """the tail goes into the waistband"""
    def f(st,Yy):
        h=f.h
        Yy[h,2]=np.maximum(Yy[h,2],hem) if s.lv==0 and st<25 else hem
        if s.lv or st>25: z=Yy[:,2]; w=np.where((z<zt+.056)&s.trunk)[0]; h_=((Yy[w]-s.g.Pn[w])*s.g.Nn[w]).sum(1); l=lim+np.clip(z[w]-zt,0,1)*slope; o=np.clip(h_-l,0,.004); Yy[w]-=s.g.Nn[w]*o[:,None]
    f.hem=pieces; return f
def waistpin(s,edges,z=1.155,t=.008):
    """a waist edge kept at its height and close to the body"""
    def f(st,Yy): W=f.W; Yy[W,2]=z; h_=((Yy[W]-s.g.Pn[W])*s.g.Nn[W]).sum(1); Yy[W]-=s.g.Nn[W]*np.clip(h_-t,0,.003)[:,None]
    f.edges=edges; return f
_bn=[str(b) for b in B["bones"]]; _ar=np.array([any(k in b for k in("Upperarm","Forearm","Hand","Thumb","Index","Mid","Ring","Pinky","Elbow")) and "Toe" not in b for b in _bn]); BTL=BT[(B["W"][:,_ar].sum(1)<.35)[BT].all(1)]   # without the arms
def drape(s,name,N=(90,60,20),kt=.95,kc=.45,kb=(.12,.10,.10),mu=(.08,.1,.12),th=.0038,holds=(),arms=True,body=None,every=(2,3,4),sub=(5,8,10),g=(9.8,9.8,2.5),damp=(.95,.93,.85),scale=None,tot=80,relax=None,tape=()):
    """arms: they come down from the A-pose during the first part"""
    G=s.g
    if scale: G.scale=scale
    G.sew(s.sewn); print("KA",name,"verts",len(G.X),"rim",len(G.rim),flush=True)
    def bodyat(k):
        k=min(max(k,0),1)*8; i=min(int(k),7); return BX[i]+(BX[i+1]-BX[i])*(k-i)
    cache={}; st_=[0]
    def wall(f,X):
        k=min(1,max(0,(st_[0]+f-25)/tot)) if arms else 1; k=round(k*40)/40
        if k not in cache: cache.clear(); cache[k]=wall_of(*(body(bodyat(k)) if body else (bodyat(k),BT)))
        return near(cache[k],X)
    low=None
    for lv,n in enumerate(N):
        if not n: continue
        if lv==2: low=(G.T,G.C,G.TP,len(G.X),{k:list(v) for k,v in G.side.items()})
        if lv: G.finer()
        s.lv=lv; H=[]; s.trunk=np.zeros(len(G.X),bool); s.trunk[G.T[np.array([not G.names[i].startswith('kol') for i in range(len(G.names))])[G.TP]].ravel()]=True
        for es,fc in tape:   # stay tape and elastic: edges cut shorter than the cloth
            ed={tuple(sorted(q)) for e in es for q in zip(G.side[e],G.side[e][1:])}; m=np.array([tuple(e) in ed for e in G.E.tolist()]); G.L[m]*=fc
        for h in holds:
            h=h() if getattr(h,"make",0) else h
            if hasattr(h,"hem"): h.h=np.array(sorted({i for p in h.hem for i in G.side[(p,"hem")]}))
            if hasattr(h,"edges"): h.W=np.array(sorted({i for e in h.edges for i in G.side[e]}))
            H.append(h)
        b0=st_[0]; G.drape(n,wall,kt=kt,kc=kc,kb=kb[lv],it=3,sub=sub[lv],mu=mu[lv],th=th,extra=(lambda f,Yy:[h(b0+f,Yy) for h in H]),every=every[lv],damp=damp[lv],g=g[lv],log=max(n//2,1),name=name+str(lv)); st_[0]+=n
    if low is None: low=(G.T,G.C,G.TP,len(G.X),{k:list(v) for k,v in G.side.items()})
    # places on the sheet: shelves
    names=G.names; box={p:(np.vstack([q for _,q in s.sides[p]]).min(0),np.vstack([q for _,q in s.sides[p]]).max(0)) for p in names}; mg=.018
    def shelves(W):
        x=y=mg; h=0; at={}
        for p in sorted(names,key=lambda p:-(box[p][1]-box[p][0])[1]):
            w_,h_=box[p][1]-box[p][0]
            if x+w_+mg>W: x=mg; y+=h+mg; h=0
            at[p]=np.array([x,y])-box[p][0]; x+=w_+mg; h=max(h,h_)
        return at,y+h+mg
    W=.9
    while True:
        at,H_=shelves(W)
        if H_+.12<=W and all((box[p][1]-box[p][0])[0]+2*mg<W for p in names): break
        W+=.02
    n1=low[3]; pickle.dump(dict(X=G.X[:n1],T=low[0],C=low[1],TP=low[2],names=names,side=low[4],at=at,size=W,free=H_,lines=s.lines,sides=s.sides,body=bodyat(1),bt=BT,fine=(G.X,G.T)),open(Y+"d_%s.pkl"%name,"wb")); np.savez(Y+"d_%s.npz"%name,X=G.X,T=G.T,C=G.C,TP=G.TP,names=np.array(names),body=bodyat(1),bt=BT); print("KA done",name,round(time.time()-t0,1),"sheet",round(W,2),flush=True)
# ================= garments
W3=[(.236,.226,1.417),(.244,.236,1.377),(.232,.220,1.31),(.206,.196,1.235),(.198,.190,1.19),(.206,.200,1.105)]   # a shirt's sides: easy, taken in at the waist
def gomlek(f):
    s=Kalip(.0125); bodice(s,[(0,1.402),(.020,1.442),(.044,1.488),(.062,1.518),(.070,TOP)],[(0,1.520),(.036,1.523),(.060,1.530),(.070,TOP)],W3,None,sh=(.070,.176),shz=(TOP,1.512))
    for q in "LR": sleeve(s,"kol",q,.156,.098,.448,.098); set_in(s,"kol",q)
    s.seams(rows=(.0022,.0060)); fr=dict(s.sides["on"]); x0=0; zt=lay([(0,1.402)],True)[0,1]; zb=fr["hem"][:,1].min()
    for x in(-.0145,.0145): s.line("on",[(x,zt+.002),(x,zb)],"dikis",rows=(0,))
    s.line("on",[(.0165,zt+.004),(.0165,zb)],"kat"); s.line("on",[(0,zt+.004),(0,zb)],"ek2")
    for q in "LR": s.line("kol"+q,dict(s.sides["kol"+q])["cuff"],"kat",w=.004)
    for sg in(1,-1): s.line("arka",[(sg*.092,1.33),(sg*.082,1.24),(sg*.088,1.13)],"pens"); s.line("on",[(sg*.098,1.30),(sg*.086,1.215),(sg*.090,1.09)],"pens")
    s.line("arka",lay([(-.165,1.468),(0,1.462),(.165,1.468)],False),"ek",rows=(.0022,.0060))
    drape(s,"gomlek",(100,70,f),kt=1.,kc=.75,kb=(.30,.28,.25),mu=(.08,.12,.15),holds=[omuz(s,.072),_tk(s),bilek(s,"L",r0=.036),bilek(s,"R",r0=.036)],th=.0042,tape=[(NE,.97)])
NE=[(p,"neck"+q) for p in("on","arka") for q in "LR"]
def _nk(s,p):
    f=lambda:neckhold(s,p); f.make=1; return f
def _tk(s,**k): return tuck(s,**k)
SK=[(.182,.182,1.155),(.215,.222,1.10),(.238,.252,1.03),(.246,.264,.97),(.246,.262,.90),(.237,.248,.80),(.220,.230,.66),(.206,.214,.52)]
def etek(f,name="kalem",S=SK,vent=.17,arms=False,low=0.):
    """straight skirt: front and back, waist edge at the bottom of the band"""
    s=Kalip(.0135); n=int((S[0][2]-S[-1][2])/s.h/.95)
    for fr,nm in((True,"on"),(False,"arka")):
        sd=C_([((a if fr else b_),z) for a,b_,z in S],n); w=C_([(0,S[0][2]-(.006 if fr else .012)*0),sd[0]],13); h=C_([sd[-1],(0,S[-1][2])],15)
        def pl(P,sg=-1 if fr else 1,sd=sd):
            x,z=P.T; wx=np.interp(z,sd[::-1,1],sd[::-1,0]); a=np.clip(x/wx,-1,1)*np.pi/2; W_=np.interp(z,[.5,.8,.97,1.05,1.155],[.190,.200,.200,.188,.150])+.006; D=np.interp(z,[.5,.8,.97,1.05,1.155],[.110,.130,.150,.140,.115]); return np.c_[W_*np.sin(a),.02+sg*D*np.cos(a),z]
        s.piece(nm,[("belL",w),("sideL",sd),("hem",np.vstack([h,mir(h)[1:]])),("sideR",mir(sd)),("belR",mir(w))],pl)
    for q in "LR": s.sew(("on","side"+q),("arka","side"+q))
    s.seams(); z0=S[0][2]; zh=S[-1][2]
    for p in("on","arka"): s.line(p,dict(s.sides[p])["hem"],"etekucu",w=.030)
    s.line("arka",[(0,z0),(0,zh)],"ek")
    if vent: s.line("arka",[(.0,zh),(.0,zh+vent)],"kat"); s.line("arka",[(.0,zh+vent),(.030,zh+vent+.012)],"dikis",rows=(0,))
    for sg in(1,-1): s.line("on",[(sg*.080,z0),(sg*.092,z0-.085)],"pens"); s.line("arka",[(sg*.085,z0),(sg*.095,z0-.125)],"pens")
    drape(s,name,(70,60,f),kt=1.,kc=.8,kb=(.35,.35,.35),mu=(.05,.08,.1),holds=[waistpin(s,[(p,"bel"+q) for p in("on","arka") for q in "LR"])],th=.0068,arms=arms,body=lambda X:(X,BTL))
G_=dict(gomlek=gomlek,kalem=etek)
if __name__=="__main__":
    if os.path.exists(HERE+"/kalip2.py"): exec(open(HERE+"/kalip2.py").read())
    a=sys.argv[sys.argv.index("--")+1:]; G_[a[0]](int(a[1]) if len(a)>1 else 20)
