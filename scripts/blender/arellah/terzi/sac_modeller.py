_h=[]
def HULL_():
    if not _h: _h.append(hullwall())
    return _h[0]
def part(x0,x1=None,back=.060): x1=x0*.5 if x1 is None else x1; return [(x0,-.088,1.748),(x0,-.066,1.788),(x0*.97,-.020,1.815),(x1,back,1.810)]
WD=((.015,.021),(.009,.015),(.007,.012),(.005,.010)); LY=((.001,.004),(.003,.009),(.005,.013),(.006,.020)); MX=((1,0,0,0),(.75,.25,0,0),(.30,.50,.20,0),(0,.05,.60,.35))
def fall(H,pt,cut,L,n=(150,170,90,40),lay=LY,w=WD,blunt=1,steer=None,by=.22,arch=.10,grav=.16,jit=.007,mix=MX,var=(.86,1.04),shape=None,roots_=None,tip=None,npart=84,seg=None,**k):
    n=[int(x*f) for x,f in zip(n,(1.25,1.9,2.3,3.2))]
    """hair that hangs: four layers from the scalp out, plus a close row along the parting"""
    global SW; SW=HULL_() if "HULL_" in globals() else SW
    for q in range(6):
        if q==4: P,N=partline(pt,npart,span=.020); la=rng.uniform(.003,.012,len(P)); qq=1
        elif q==5: P,N=roots(190,.22,hi=.72); g=P[:,1]<.03; P,N=P[g],N[g]; la=rng.uniform(.0012,.004,len(P)); qq=2
        else:
            if not n[q]: continue
            P,N=(roots_ or roots)(n[q],.62 if q else .7); la=rng.uniform(*lay[q],len(P)); qq=q
        m=len(P); co=cols(m,mix[qq]) if q<5 else cols(m,(0,.35,.55,.1)); j=rng.normal(0,jit,m); LL=np.full(m,float(L)) if not callable(L) else L(P); LL=LL*(1 if blunt else rng.uniform(*var,m)); C=flow(P,N,pt,la,LL,cut=(lambda X,s,j=j:X[:,2]<cut(X)+j) if cut else None,steer=steer,by=by,grav=grav,**k); ww=rng.uniform(*w[qq],m) if q<5 else rng.uniform(.005,.010,m); rl=rng.normal(0,.12 if qq<3 else .4,m)
        for i,c in enumerate(C):
            if shape: c=shape(c,P[i],la[i],qq)
            H.card(c,ww[i],co[i],(1 if blunt and i%3 else 0) if qq<3 else 0,roll=rl[i],arch=arch,tip=tip or(.95 if blunt else .55),flip=i%2,seg=seg)
def inward(z0,z1,a):
    def f(X,D,s,i): k=sm3((z0-X[:,2])/(z0-z1))[:,None]; return D-axisn(X)*k*a
    return f
def shoulders(a=.085,split=-.004):
    """long hair goes before or behind the shoulder, not over it"""
    def f(X,D,s,i):
        if i==1: f.t=X[:,1]<split
        k=sm3((1.640-X[:,2])/.05)*sm3((X[:,2]-1.50)/.04); D=D.copy(); e=np.where(f.t,-.050-X[:,1],.105-X[:,1]); D[:,1]+=np.clip(e*5,-1,1)*a*2.2*k; k2=np.where(f.t,sm3((1.62-X[:,2])/.08),0); D[:,0]+=np.clip((np.sign(X[:,0])*.070-X[:,0])*4,-1,1)*a*1.3*k2; return D
    return f
# ---------------- hanging, straight
def kutkisa(H):
    pt=part(.034); tk=np.array([.0915,.040,1.690])
    def st(X,D,s,i):
        if i==1: st.t=(X[:,0]>.036)&(X[:,1]<.012)
        m=st.t&(X[:,1]<.034)&(X[:,2]>1.665); D=D.copy(); D[m]=nz(D[m]*.45+nz(tk-X[m])*.75); return inward(1.66,1.60,.10)(X,D,s,i)
    fall(H,pt,lambda X:1.600+.010*sm3((X[:,1]+.02)/.08),.34,steer=st,n=(170,190,100,24))
def lob(H): fall(H,part(.018),lambda X:1.552+.034*sm3((.066-np.abs(X[:,0]))/.02)*sm3((.05-X[:,1])/.03),.40,steer=inward(1.63,1.55,.085),n=(170,190,110,30))
def uzunduz(H): fall(H,part(0.),None,.60,blunt=0,steer=shoulders(),n=(170,190,120,50),lay=((.002,.005),(.005,.010),(.009,.015),(.008,.018)))
# ---------------- gathered
def gather(H,tie,pt=None,n=(170,150,60),lay=((.0015,.003),(.003,.005),(.004,.0065)),r=.013,first=.05,keep=None,wp=None,loose=0.,mix=((1,0,0,0),(.8,.2,0,0),(.1,.5,.4,0)),w=((.014,.020),(.009,.014),(.006,.011))):
    n=[int(x*f) for x,f in zip(n,(1.2,1.8,3.0))]
    """combed over the head to one point"""
    global SW; SW=TIGHT; tie=np.array(tie); wp=np.array([.0800,.022,1.722]) if wp is None else wp
    n=(*n,150); lay=(*lay,(.001,.003)); mix=(*mix,(0,.4,.5,.1)); w=(*w,(.005,.010))   # the last: fine hair along the hairline
    for q in range(len(n)):
        P,N=roots(n[q],.45 if q else .6) if q<len(n)-1 else roots(n[q],.20,hi=.70)
        if keep: g=keep(P); P,N=P[g],N[g]
        if pt is not None and q==1: a,b=partline(pt,60,span=.018); P,N=np.vstack([P,a]),np.vstack([N,b])
        m=len(P); wj=rng.normal(0,.003,(m,2)); la=rng.uniform(*lay[q],m); co=cols(m,mix[q]); sg=np.sign(P[:,0]+1e-6)
        def st(X,D,s,i):
            T=tie-X; ear=(X[:,1]<.030)&(X[:,2]<1.728)&(np.abs(X[:,0])>.045)&(tie[2]<1.76); W_=np.c_[sg*wp[0],wp[1]+wj[:,0],wp[2]-.012+.45*(P[:,2]-1.695).clip(0,.05)+wj[:,1]]-X; T=np.where(ear[:,None],W_,T); a=sm3(s/first) if pt is not None else 1.; p,nn,ok=near(SW,X,.30); T=nz(T); T=nz(T-nn*((T*nn).sum(1)*.85)[:,None]); return D*(1-.62*a)+T*.62*a
        C=flow(P,N,pt or [(0,-.09,1.70),(0,-.08,1.705)],la,np.full(m,.36),steer=st,by=.5,grav=.0 if pt is None else .03,face=0,stiff=.6,rootpush=.015,cut=lambda X,s:np.linalg.norm(X-tie,axis=1)<r+.004); ww=rng.uniform(*w[q],m)
        for i,c in enumerate(C):
            if np.linalg.norm(c[-1]-tie)>.05: continue
            c=np.vstack([c,tie+(c[-1]-tie)*.35]); H.card(c,ww[i],co[i],0,roll=rng.normal(0,.08),tip=.42,arch=.07,root=.85,flip=i%2)
def curve3(P,n=60):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for x in np.linspace(0,1,24,endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*x+(2*a-5*b+4*c-d)*x*x+(3*b-a-3*c+d)*x**3))
    o=np.array(o+[P[-1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,s[-1],n),s,o[:,k]) for k in range(3)],1)
def tail(H,path,rad,n=110,A=0.,lam=.10,w=(.008,.014),spread=.10,mix=(.45,.35,.17,.03),flat=.75,tie_z=None):
    """a bundle of cards along a path; rad(u) its radius"""
    n=int(n*1.7); c=curve3(path); tie_z=c[0,2]; T=nz(np.gradient(c,axis=0)); S_=nz(np.cross(T,np.array([0,1.,.02]))); B=np.cross(T,S_); u=np.linspace(0,1,len(c)); L=np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); co=cols(n,mix)
    for i in range(n):
        a=rng.uniform(0,2*np.pi); q=rng.uniform(.25,1)**.6; e=rng.uniform(1-spread*2.2,1); R=np.array([rad(x) for x in u])*q; tw=a+.25*np.sin(3*u+i); off=S_*(R*np.cos(tw))[:,None]+B*(R*flat*np.sin(tw))[:,None]; ph=.5*np.cos(a)+rng.normal(0,.25); g=A*sm3(u/.25); o=c+off+S_*(g*np.sin(2*np.pi*u*L/lam+ph))[:,None]+B*(g*.6*np.cos(2*np.pi*u*L/lam+ph))[:,None]; k=max(6,int(len(c)*e)); nr=nz(nz(off+1e-6)*(.7 if flat>.5 else .25)+axisn(c)*np.where(c[:,2:3]<tie_z-.02,1.,.3))[:k]; H.card(o[:k],rng.uniform(*w),co[i],0,nrm=nr,roll=rng.normal(0,.2),tip=.5,arch=.12,seg=22 if A else 16,flip=i%2)
def wrap(H,c,ax,r,n=9,h=.014,w=.009):
    """a strand wound round the tie"""
    ax=nz(np.array(ax,float)); a=nz(np.cross(ax,[1,.1,0])); b=np.cross(ax,a); c=np.array(c,float)
    for i in range(n): t=np.linspace(0,2*np.pi*1.08,28)+rng.uniform(0,6.3); z=(i/(n-1)-.5)*h; R=r*(1+rng.uniform(-.02,.05)); o=c+ax*z+(a*np.cos(t)[:,None]+b*np.sin(t)[:,None])*R; H.card(o,w,int(rng.integers(0,3)),1,own=.1,nrm=nz(o-c-ax*z),arch=.10,seg=20,tip=1,root=1)
def bun(H,c,ax,R,n=120,turns=.85,mess=0.,w=(.007,.012),th=(1.95,.30),mix=(.65,.30,.05,0)):
    """strands coiled over an egg shape; ax: where the middle of the coil looks"""
    n=int(n*1.7); c=np.array(c,float); ax=nz(np.array(ax,float)); a=nz(np.cross(ax,[0,0,1.])); b=np.cross(ax,a); R=np.array(R); co=cols(n,mix)
    for i in range(n):
        f0=rng.uniform(0,2*np.pi); t=np.linspace(0,1,26); t0=rng.uniform(.0,.55); t1=min(1,t0+rng.uniform(.45,.75)); x=t0+(t1-t0)*t; q=th[0]+(th[1]-th[0])*x; f=f0+2*np.pi*turns*x+(mess*rng.normal(0,.8)*np.sin(t*3+i)); k=rng.uniform(.93,1.03)+mess*rng.uniform(-.05,.16)*np.sin(np.pi*t); q=q+mess*.35*np.sin(t*rng.uniform(2,5)+i); d=np.c_[np.sin(q)*np.cos(f),np.sin(q)*np.sin(f),np.cos(q)]; o=c+(a*(d[:,0]*R[0])[:,None]+b*(d[:,1]*R[1])[:,None]+ax*(d[:,2]*R[2])[:,None])*k[:,None] if np.ndim(k) else c+(a*(d[:,0]*R[0])[:,None]+b*(d[:,1]*R[1])[:,None]+ax*(d[:,2]*R[2])[:,None])*k; H.card(o,rng.uniform(*w),co[i],1,nrm=nz(o-c),arch=.14,seg=18,tip=.8,root=.8,roll=rng.normal(0,.10+mess*.4),flip=i%2)
def wisps(H,P,L,n,pt,A=.006,lam=.09,w=(.004,.008),spread=.006,dirn=None,col=(5,8)):
    """a few loose strands from the given roots"""
    for p in P:
        q=np.array(p)+rng.normal(0,spread,(n,3))*[1,1,.6]; pp,nn,ok=near(wall,q,.1); C=flow(pp,nn,pt,rng.uniform(.004,.016,n),rng.uniform(.7,1.05,n)*L,by=-.1,grav=.22,face=.75,steer=dirn)
        for c in C: H.card(wave(c,A*rng.uniform(.5,1.4),lam*rng.uniform(.8,1.3),rng.uniform(0,6.3),.02,.06,lay=.004),rng.uniform(*w),int(rng.integers(*col)),0,tip=.5,roll=rng.normal(0,.5),seg=18)
def yuksekat(H):
    t=(0,.098,1.808); gather(H,t,n=(190,170,60)); wrap(H,(0,.108,1.818),(0,.75,.66),.0145,h=.016); tail(H,[(0,.100,1.812),(0,.128,1.832),(0,.160,1.812),(0,.172,1.755),(0,.166,1.66),(0,.158,1.56),(0,.154,1.46),(0,.150,1.385)],lambda u:np.interp(u,[0,.10,.3,.75,1],[.011,.023,.035,.037,.022]),n=150)
def alcakat(H):
    pt=part(0.); t=(0,.112,1.628); gather(H,t,pt,n=(180,160,60),lay=((.002,.004),(.004,.007),(.006,.010))); wrap(H,(0,.119,1.622),(0,.6,-.8),.0135,h=.013); tail(H,[(0,.113,1.630),(0,.127,1.606),(0,.136,1.56),(0,.142,1.50),(0,.146,1.43),(0,.146,1.36),(0,.142,1.30)],lambda u:np.interp(u,[0,.12,.4,.8,1],[.010,.022,.034,.030,.016]),n=120,A=.0085,lam=.105); wisps(H,[(.050,-.066,1.735),(-.050,-.066,1.735)],.24,5,pt,A=.007,lam=.12)
def alcaktopuz(H):
    pt=part(.030); t=(0,.108,1.632); gather(H,t,pt,n=(190,170,60),lay=((.002,.004),(.003,.006),(.005,.008))); bun(H,(0,.128,1.618),(0,.86,-.30),(.046,.036,.030),n=130,turns=.95)
# ---------------- long with body
def dalgali(H):
    pt=part(.040); sh=shoulders(.10)
    shape=lambda c,p,la,q:swell(c,.0165,.165,1.715,.12,ph=rng.normal(0,.16),lay=.010)
    fall(H,pt,None,lambda P:.50-.05*sm3((-P[:,1]-.03)/.04),blunt=0,steer=sh,n=(170,190,130,50),lay=((.004,.008),(.010,.017),(.016,.024),(.014,.026)),shape=shape,seg=17,lift=.35,var=(.84,1.04),grav=.15)
def yarimtoplu(H):
    pt=part(0.); up=lambda P:(P[:,2]>1.735)|((P[:,1]<-.030)&(P[:,2]>1.69)); t=(0,.128,1.742); gather(H,t,pt,n=(170,170,70),keep=up,lay=((.003,.006),(.006,.010),(.008,.012)),first=.06,wp=np.array([.082,.020,1.745])); wrap(H,(0,.134,1.738),(0,.9,-.4),.010,h=.010,w=.008,n=7)
    def low(n,thr,dens=None):
        P,N=roots(int(n*2.0),thr); g=~up(P); return P[g],N[g]
    ph=lambda c,p,la,q:swell(c,.0125,.125,1.690,.12,ph=rng.normal(0,.18),lay=.009)
    fall(H,pt,None,.46,blunt=0,steer=shoulders(.10,.012),n=(150,170,110,40),lay=((.003,.006),(.006,.011),(.010,.016),(.010,.018)),shape=ph,seg=17,roots_=low,npart=0 or 2)
    tail(H,[(0,.130,1.742),(0,.146,1.725),(0,.146,1.66),(0,.142,1.57),(0,.145,1.47),(0,.148,1.38),(0,.146,1.30)],lambda u:np.interp(u,[0,.08,.3,.7,1],[.008,.020,.050,.066,.050]),n=90,A=.010,lam=.115,flat=.32)
def perdekahkul(H):
    pt=part(0.); sh=shoulders(.10)
    def flip(z0): 
        def f(c,p,la,q):
            c=np.array(c); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k=sm3((d-d[-1]+.085)/.085); n=axisn(c); return c+n*(k**2*.020)[:,None]+np.array([0,.012,0])*(k**2)[:,None]
        return f
    def LL(P): e=rng.random(len(P)); top=sm3((P[:,2]-1.72)/.06); return np.where(e<.40*top+.10,rng.uniform(.27,.36,len(P)),np.where(e<.72,rng.uniform(.36,.46,len(P)),rng.uniform(.46,.55,len(P))))
    fall(H,pt,None,LL,blunt=0,steer=sh,n=(170,200,150,60),lay=((.003,.007),(.008,.014),(.013,.020),(.012,.022)),shape=flip(1),seg=15,lift=.25,var=(.95,1.03))
    # the curtain: from the parting out over the cheekbones
    P,N=partline(pt[:3],34,span=.020); m=len(P); g=P[:,1]<-.030; P,N=P[g],N[g]; m=len(P); sg=np.sign(P[:,0])
    def st(X,D,s,i): D=D.copy(); a=sm3((s-.02)/.05); D[:,0]+=sg*.13*a; D[:,1]+=np.where(s<.05,-.16,.07); D[:,2]-=.16; return D
    C=flow(P,N,pt,rng.uniform(.008,.017,m),rng.uniform(.19,.27,m),steer=st,by=-.05,grav=.26,face=1.,lift=.3)
    for i,c in enumerate(C): H.card(c+axisn(c)*(sm3(np.linspace(-.6,1,len(c)))**2*.018)[:,None],rng.uniform(.012,.019),int(rng.integers(0,5)),0,tip=.5,roll=rng.normal(0,.2),flip=i%2,seg=14)
# ---------------- short, messy, curly
def pixie(H):
    pt=part(.036,.020); X_=np.array([1.,0,0])
    def lay_(n,la,wd,mx,k):
        P,N=roots(n,.5); m=len(P); top=sm3((P[:,2]-1.745)/.035); fr=sm3((-P[:,1]-.02)/.04); L=.040+.058*top+.042*top*fr+rng.uniform(-.008,.012,m); L=np.where(P[:,2]<1.66,rng.uniform(.030,.046,m),L); L=np.where((P[:,1]<.012)&(P[:,2]<1.745),rng.uniform(.046,.062,m),L)
        def st(X,D,s,i): D=D.copy(); D[:,1]+=np.where((X[:,1]<-.02)&(P[:,0]<.036)&(X[:,2]>1.72),-.13,.10); D[:,2]-=.17; D[:,0]+=np.where((P[:,0]<.036)&(top>.4),-.16,0); return D+rng.normal(0,.05,D.shape)
        C=flow(P,N,pt,rng.uniform(*la,m),L,step=.005,steer=st,by=.10,grav=.24,lift=.22*k,face=0.,rootpush=.022); co=cols(m,mx)
        for i,c in enumerate(C): H.card(c,rng.uniform(*wd),co[i],0,tip=.35,roll=rng.normal(0,.25),flip=i%2,seg=9,arch=.12)
    P,N=roots(130,.22,hi=.7); C=flow(P,N,pt,rng.uniform(.001,.003,len(P)),rng.uniform(.030,.055,len(P)),step=.005,by=.35,grav=.10,face=0.,steer=lambda X,D,s,i:D+[0,.25,-.05]); [H.card(c,rng.uniform(.005,.009),int(rng.integers(3,7)),0,tip=.3,seg=7) for c in C]
    lay_(260,(.002,.005),(.014,.020),(1,0,0,0),.6); lay_(300,(.006,.012),(.011,.017),(.6,.4,0,0),1.); lay_(170,(.008,.013),(.008,.013),(.1,.6,.3,0),1.3); P,N=partline(pt,16); C=flow(P,N,pt,rng.uniform(.007,.012,len(P)),rng.uniform(.10,.15,len(P)),by=-.10,grav=.22,lift=.3,face=.0,steer=lambda X,D,s,i:D+[-.10,-.04,-.05]); [H.card(c,rng.uniform(.011,.017),int(rng.integers(0,5)),0,tip=.4,flip=i%2,seg=11) for i,c in enumerate(C)]
def dagiktopuz(H):
    pt=part(0.); t=(0,.078,1.822); gather(H,t,None,n=(190,170,90),lay=((.003,.006),(.006,.011),(.009,.016)),mix=((1,0,0,0),(.8,.2,0,0),(.1,.6,.3,0)),r=.022); c=(0,.086,1.858); bun(H,c,(.1,.45,.9),(.042,.040,.030),n=90,turns=.8,mess=.5)
    for ax in((1,.3,.6),(-.8,.6,.5),(.2,1,.2),(-.3,-.6,.8),(.6,-.5,.7)): bun(H,np.array(c)+rng.normal(0,.006,3),ax,(.044,.036,.030),n=26,turns=.7,mess=1.,w=(.009,.015),mix=(.5,.4,.1,0))
    wisps(H,[(.046,-.070,1.738),(-.046,-.070,1.738),(.068,-.020,1.690),(-.068,-.020,1.690)],.17,7,pt,A=.007,lam=.075); wisps(H,[(.030,.088,1.610),(-.030,.088,1.610),(0,.098,1.592)],.075,7,pt,A=.004,lam=.05); wisps(H,[(0,.09,1.87),(.03,.07,1.86),(-.03,.08,1.86)],.05,6,pt,A=.006,lam=.05,dirn=lambda X,D,s,i:D+rng.normal(0,.25,D.shape)+[0,0,.25])
def kivircik(H):
    pt=part(.034)
    def curl(c,p,la,q): 
        c=np.array(c); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; m=max(14,int(d[-1]/.0062)); u=np.linspace(0,d[-1],m); o=np.stack([np.interp(u,d,c[:,k]) for k in range(3)],1); T=nz(np.gradient(o,axis=0)); n=axisn(o); n=nz(n-T*(n*T).sum(1)[:,None]); S_=np.cross(T,n); R=rng.uniform(.0075,.0120)*sm3((u-.012)/.05); lam=rng.uniform(.034,.050); f=2*np.pi*u/lam+rng.uniform(0,6.3); f*=rng.choice([-1,1]); o=o+S_*(R*np.sin(f))[:,None]+n*(R*np.cos(f))[:,None]; p_,nn,ok=near(SW,o,.10); h=((o-p_)*nn).sum(1); k=ok&(h<.004)&(u>.01); o[k]+=nn[k]*(.004-h[k])[:,None]; return o
    fall(H,pt,None,lambda P:rng.uniform(.19,.245,len(P)),blunt=0,n=(120,125,105,18),w=((.011,.016),(.008,.012),(.006,.010),(.003,.006)),lay=((.003,.008),(.010,.018),(.018,.030),(.018,.032)),shape=curl,lift=.4,grav=.23,seg=24,var=(.85,1.05),mix=((1,0,0,0),(.8,.2,0,0),(.4,.5,.1,0),(0,0,.6,.4)),by=.10,face=1.,steer=lambda X,D,s,i:D+axisn(X)*(.035*sm3((s-.05)/.05)))
MODEL=dict(uzunduz=uzunduz,dalgali=dalgali,lob=lob,kutkisa=kutkisa,yuksekat=yuksekat,alcakat=alcakat,alcaktopuz=alcaktopuz,dagiktopuz=dagiktopuz,yarimtoplu=yarimtoplu,perdekahkul=perdekahkul,kivircik=kivircik,pixie=pixie)
