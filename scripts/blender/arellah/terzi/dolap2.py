def ribbon(C,w,t,off=.0010,n=60,wl=None):
    """a narrow band lying on her skin through the points C"""
    W_=wl or UW0; C=np.array(C,float); Q=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for x in np.linspace(0,1,14,endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*x+(2*a-5*b+4*c-d)*x*x+(3*b-a-3*c+d)*x**3))
    o=np.array(o+[C[-1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; o=np.stack([np.interp(np.linspace(0,s[-1],n),s,o[:,k]) for k in range(3)],1)
    for _ in range(3): p,nn,ok=near(W_,o); h=((o-p)*nn).sum(1); o[1:-1]+=(nn*(off+t-h)[:,None]*np.where(h<off+t,1,.6)[:,None])[1:-1]; o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    p,nn,ok=near(W_,o); T=nz(np.gradient(o,axis=0)); nn=nz(nn-T*(nn*T).sum(1)[:,None]); S_=np.cross(T,nn); R=np.array([o+S_*a*w+nn*b*t for a,b in((-1,-.6),(-1,.4),(-.7,1),(.7,1),(1,.4),(1,-.6))]).transpose(1,0,2); wt=body_weights(o); wt=np.repeat(wt[:,None],6,1); return R,wt
def lapel(G,ids,width,stand=.026,u0=.02,lift=.0032):
    """a tailored collar and lapels, turned over from the neck edge; width: [(place 1=front end .. 0=behind, metres)]"""
    P=G.M.X[ids]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=s_[-1]; m=150; u=np.linspace(0,L,m); ip=lambda A:np.stack([np.interp(u,s_,A[:,k]) for k in range(A.shape[1])],1); P=ip(P); N=ip(G.M.N[ids]); wi=np.clip(np.searchsorted(s_,u),0,len(ids)-1); W=G.M.W[ids][wi]
    def sm_(A,n):
        for _ in range(n): A[1:-1]=.25*A[:-2]+.5*A[1:-1]+.25*A[2:]
    sm_(P,3); sm_(N,14); sm_(W,8); N=nz(N); T=nz(np.gradient(P,axis=0)); U=nz(np.cross(N,T)); c=np.array([0,.045,1.60]); U*=np.sign(((c-P)*U).sum(1).mean()); x=np.abs(np.linspace(-1,1,m)); wd=np.interp(x,[a for a,_ in width][::-1],[b for _,b in width][::-1]); e=np.clip((.60-x)/.34,0,1); e=e*e*(3-2*e)
    neck=nz(np.c_[P[:,0],P[:,1]-.045,np.zeros(m)]); up=np.array([0,0,1.]); top=P+(up*.94-neck*.18)*(stand*e)[:,None]+N*.001; dn=nz((-up*.85+neck*.6)*e[:,None]+(-U+N*.05)*(1-e)[:,None]); sm_(dn,22); dn=nz(dn); sm_(top,4)
    R=[P-U*.012-N*.0012,P-N*.0010,P+(top-P)*.5,top,top+N*.0024+up*.0008*e[:,None]]
    for t in(.15,.4,.7,1.): R.append(top+N*.0040+dn*(wd*t)[:,None])
    R=np.array(R); w0=wall_of(G.X0,G.T); Q=R[5:].reshape(-1,3); ef=np.tile(1-e,4); rl=np.tile(1-0*e,4)
    for _ in range(6): p,n,ok=near(w0,Q,.06); h=((Q-p)*n).sum(1); k=ok&(h<lift); Q[k]+=n[k]*np.minimum(lift-h[k],.02)[:,None]; k=ok&(h>lift+.0022); Q[k]-=n[k]*((h[k]-lift-.0022)*.7*ef[k])[:,None]
    R[5:]=Q.reshape(-1,m,3); nn=nz(np.stack([near(w0,r_)[1] for r_ in R[5:]])); lo=(R[5:]-nn*.0020)[::-1]; A=np.concatenate([R,lo]); vv=[.0,.02,.05,.10,.16,.3,.5,.75,1,1,.75,.5,.3]; G.grid(A,np.tile(W,(len(A),1,1)),False,lambda i,j:(u0+(min(L,G.S-.05))*j/m,G.F+.010+.050*vv[i]))
def loops(G,angles,z0,z1,strip=(.010,.060)):
    a,cen,rows,w=G.bw
    for t in angles:
        t=(t+np.pi/2)%(2*np.pi)-np.pi/2; f=lambda zz:np.interp(zz,[q[1] for q in rows],[np.interp(t,a,q[0]) for q in rows]); nn=np.array([math.cos(t),math.sin(t),0]); d=np.array([-nn[1],nn[0],0]); R=[]
        for z,h in((z0-.010,.0008),(z0-.006,.0030),(z0+.004,.0060),((z0+z1)/2,.0066),(z1-.004,.0060),(z1+.0015,.0030),(z1+.0005,-.0015)): p=np.array([cen[0],cen[1],z])+nn*(f(min(max(z,rows[0][1]),rows[-1][1]))+h); R.append([p+d*u-nn*k for u,k in((-.0050,.0016),(-.0044,0),(.0044,0),(.0050,.0016))])
        i=int(((t+np.pi/2)%(2*np.pi))/(2*np.pi)*len(a))%len(a); G.grid(np.array(R),np.tile(w[i],(7,4,1)),False,lambda r,c:(.05+.003*c,G.F+strip[0]+.008*r))
def tube(G,y0,y1,cy,ell=1.10):
    """the end of a trouser leg as a clean tube of its own width, hanging round the shoe"""
    sd_=G.d["sides"]; q=np.zeros((len(G.X0),3)); q[G.T.ravel()]=np.c_[G.C[...,0].ravel(),G.C[...,1].ravel(),np.repeat(G.TP,3)]; X=G.X0.copy(); nm=G.d["names"]
    for s in "LR":
        sg=1 if s=="L" else -1; ph=np.zeros(len(X)); me=np.zeros(len(X),bool); wd=np.zeros(len(X))
        for p in("on","arka"):
            P=dict(sd_[p+s]); m=q[:,2]==nm.index(p+s); o=P["out"]*[sg,1]; n=P["ins"]*[sg,1]; o=o[np.argsort(o[:,1])]; n=n[np.argsort(n[:,1])]; ox=np.interp(q[m,1],o[:,1],o[:,0]); ix=np.interp(q[m,1],n[:,1],n[:,0]); a=np.clip(2*(q[m,0]*sg-ix)/(ox-ix)-1,-1,1)*np.pi/2; ph[m]=a if p=="on" else np.pi-a; me|=m
        w=lambda y:sum(np.interp(y,*(lambda e:(e[:,1],e[:,0]))((lambda e:e[np.argsort(e[:,1])])(dict(sd_[p+s])["out"]*[sg,1])))-np.interp(y,*(lambda e:(e[:,1],e[:,0]))((lambda e:e[np.argsort(e[:,1])])(dict(sd_[p+s])["ins"]*[sg,1]))) for p in("on","arka"))
        F=lambda p:np.stack([np.ones_like(p)]+[f(k*p) for k in(1,2,3) for f in(np.cos,np.sin)],1); r=me&(abs(q[:,1]-y0)<.02); co=np.linalg.lstsq(F(ph[r]),X[r][:,:2],rcond=None)[0]; z0=X[r][:,2].mean()-y0; d=np.where(me&(q[:,1]<y0))[0]; u=np.clip((y0-q[d,1])/(y0-.0),0,1.2); ring=F(ph[d])@co; R_=w(q[d,1])/(2*np.pi); rx=R_*2/(1+ell); ry=rx*ell; ax=np.interp(q[d,1],[0,.3],[.080,co[0,0]*sg]); ay=np.interp(q[d,1],[0,.3],[cy,co[0,1]]); el=np.c_[(ax+rx*np.sin(ph[d]))*sg,ay-ry*np.cos(ph[d])]; k=sm3(u)[:,None]; xy=ring*(1-k)+el*k; t=sm3((y0-q[d,1])/(y0-y1))[:,None]; X[d]=X[d]*(1-t)+np.c_[xy,q[d,1]+z0*(1-u.clip(0,1))]*t
    G.X0=X; G.M.X[:len(X)]=X; G.M.N[:len(X)]=vnorm(X,G.T)
def trousers(name,pic,rough=.9,sheen=.08,smooth=14):
    G=Giysi(name,pic,rough,sheen,smooth=smooth); tube(G,*dict(p_bol=(.34,.24,.012),p_duz=(.32,.22,.024),p_dar=(.27,.19,.014,1.22))[name])
    for sd in "LR":
        ft=[i for i,b in enumerate(bones) if "_%s_"%sd in b and("Foot" in b or "Toe" in b)]; to_=bones.index("CC_Base_%s_CalfTwist02"%sd); G.M.W[:,to_]+=G.M.W[:,ft].sum(1); G.M.W[:,ft]=0
    G.M.W=smooth_w(G.M.W,G.T,6)
    for l in G.R:
        if G.X0[l][:,2].mean()<.4: G.turn(l,.022,.0014)
    G.band(1.155,1.195); return G
def tail(G,test=lambda p:1.08<p[:,2].mean()<1.17): return [l for l in G.R if not test(G.X0[l])]
def k2():
    G=shirt(); T=trousers("p_bol","p_bej"); loops(T,(-2.2,-.94,.45,2.69,1.57),1.155,1.195); belt(T,1.175,name="kemer_kahve"); G.build(); T.build(); pumps("stiletto_ten",.22); return dict(covers=[G,T])
def k1():
    G=Giysi("askili","askili",.43,.0,smooth=10,spec=.38); l=G.ring(lambda p:p[:,2].mean()>1.3); G.turn(l,.010,.0010); T=trousers("p_dar","p_siyah"); G.build(); R=[]
    for sg in(1,-1):
        f=G.X0[G.side[("on","kolL" if sg>0 else "kolR")][0 if sg>0 else -1]]; b=G.X0[G.side[("arka","kolL" if sg>0 else "kolR")][0 if sg>0 else -1]]; R.append(ribbon([f-np.array([0,0,.004]),(sg*.094,-.030,1.495),(sg*.101,.020,1.535),(sg*.100,.060,1.545),(sg*.094,.098,1.500),(sg*.084,.112,1.430),b-np.array([0,0,.004])],.0030,.0010))
    solid("aski",R,flat("aski","#d8bb9e",.38)); T.build(); pumps("stiletto_siyah"); return dict(covers=[G,T],bare=2)
def k5():
    G=Giysi("tekkol","tekkol",.80,.05); G.cuff("R",L=.060,r=(.0290,.0275)); l=max((q for q in G.R if G.X0[q][:,2].mean()>1.3),key=len); G.turn(l,.012,.0012); T=trousers("p_dar","p_siyah"); G.build(); T.build(); pumps("stiletto_siyah"); return dict(covers=[G,T],bare=1)
def k9():
    G=Giysi("yelek","yelek",.88,.08); [G.turn(l,.014,.0016) for l in G.R]; T=trousers("p_duz","p_krem",.88)
    for i in range(5): G.button("on",(0,1.305-.052*i),.0062,.0026,"#d9cfbc")
    G.build(); T.build(); pumps("stiletto_altin",.24); return dict(covers=[G,T],reach=.05,bare=2)
def dress(name,pic,shoe,turnneck=.012,**k):
    G=Giysi(name,pic,.82,.05,smooth=40)
    for l in G.R: z=G.X0[l][:,2]; G.turn(l,.016 if z.min()<.7 else turnneck,.0013)
    G.build(); shorts(G.mat,G.S,(.05,G.F+.03)); return G,dict(skirt=("AR_d_"+name,.615),covers=[G],legs=.71,**k)
def k6(): G,i=dress("yirtmacli","yirtmacli","ten"); pumps("stiletto_ten",.22); return i
def k8(): G,i=dress("gogus","gogus","lacivert"); pumps("stiletto_lacivert",.22); return i
def k7():
    G,i=dress("sirt","sirt","siyah",closed=False); OUT[7:12]=[(.1185,-.090),(.1060,-.112),(.078,-.127),(.0540,-.117),(.0425,-.094)]; s=Shoe(wall); s.sole(); s.heel(); m=cloth("bant_siyah",.28,0); st=s.strap
    st([(.1225,-.066,-.060),(.1180,-.074,-.045),(.098,-.080,-.0315),(.076,-.082,-.030),(.052,-.077,-.038),(.0405,-.066,-.060)],w=.0060); st([(.1235,-.048,-.060),(.1200,-.056,-.038),(.098,-.062,-.0235),(.074,-.063,-.021),(.050,-.058,-.030),(.0395,-.048,-.060)],w=.0045)
    st([(.077+.036*math.cos(a),.026+.040*math.sin(a),.082+.004*math.sin(a)) for a in np.linspace(0,2*np.pi,12,endpoint=False)],w=.0036,close=True,n=48,clear=.0016)
    for sg,x in((1,.104),(-1,.050)): st([(x,.052,-.006),(x+.004*sg,.052,.020),(x+.002*sg,.050,.050),(x-.002*sg,.044,.080)],w=.0042)
    st([(.077,.084,.004),(.077,.094,.030),(.077,.090,.055),(.077,.072,.082)],w=.0060); objs.extend(s.build("AR_d_ayakkabi",m)); return i
def boots():
    s=Shoe(wall); nc=M_*6; q=np.arange(nc)/6.; ang=np.pi/2-q/M_*2*np.pi; an=np.array([(.077+.040*math.cos(a),.030+.050*math.sin(a),.066-.014*math.sin(a)) for a in np.pi/2-np.arange(M_)/M_*2*np.pi]); an[:,2]=np.where(an[:,1]<.0,.030+(an[:,1]+.02)*.6,an[:,2]); P=s.shell(top=an,nr=22); nq=len(s.Q)
    # the lining made for a pump is dropped; the shaft grows from the ankle
    k=(22-1)*nc; s.V=[s.V[0]]; s.Q=s.Q[:k]; s.U=s.U[:k]; s.k=22*nc; R=[P[-1]]; zs=np.r_[.085,.105,.13,.16,.20,.24,.28,.32,.36,.40,.43,.452]; legs=wall_of(BP,BT[(BP[BT][:,:,0].min(1)>0)&(BP[BT][:,:,2].max(1)<.7)])
    for i,z in enumerate(zs):
        c=np.array([np.interp(z,[.06,.3,.47],[.077,.083,.087]),np.interp(z,[.06,.13,.3,.47],[.026,.022,.030,.020])]); r=[]
        for t in ang: h=legs[0].ray_cast((c[0],c[1],z),(math.cos(t),math.sin(t),0))[0]; r.append(np.hypot(h[0]-c[0],h[1]-c[1]) if h is not None else np.nan)
        r=np.array(r); r=np.where(np.isfinite(r),r,np.nanmedian(r)); r=cyc(r[:,None],10)[:,0]+np.interp(z,[.08,.14,.25,.45],[.0045,.0070,.0050,.0062])+.0012*np.sin(3*ang+z*38)*np.interp(z,[.08,.12,.2,.3],[.3,1,.6,.1]); R.append(np.c_[c[0]+r*np.cos(ang),c[1]+r*np.sin(ang),np.full(nc,z)+.0025*np.sin(ang*2+z*30)*np.interp(z,[.08,.12,.2],[0,1,0])])
    R=np.concatenate([P[:-1],np.array(R)]); s.V=[]; s.Q=[]; s.U=[]; s.k=0; nl=P.shape[0]+4; f3=wall_of(BP,BT[(BP[BT][:,:,0].min(1)>0)&(BP[BT][:,:,2].max(1)<.7)])   # one skin from the sole to the knee, drawn smooth over the ankle
    for it in range(40):
        A_=R[4:nl]; A_[:]=.5*A_+.125*(R[3:nl-1]+R[5:nl+1])+.125*(np.roll(A_,1,1)+np.roll(A_,-1,1))
        if it%5==4: X_=A_.reshape(-1,3); p,n,ok=near(f3,X_,.05); h=((X_-p)*n).sum(1); k=ok&(h<.0030); X_[k]+=n[k]*(.0030-h[k])[:,None]; A_[:]=X_.reshape(A_.shape)
    e=R[-1]; c=e.mean(0); inw=nz(np.c_[c[:2]-e[:,:2],np.zeros(nc)]); s.grid(np.concatenate([R,[e+inw*.0008+[0,0,.0010],e+inw*.0020,e+inw*.0022-[0,0,.02]]]),True,lambda r_,c_:(c_/nc,.02+.36*min(r_/(len(R)+2),1))); s.sole(front=.0055); s.heel(tip=.0065,top=(.0235,.0245)); z=lambda V:V
    m=cloth("cizme_siyah",.36,0); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.45
    o_=s.build("AR_d_ayakkabi",m)
    for sd,o in zip("LR",o_):   # the shaft goes with the shin
        g1,g2,g3=[o.vertex_groups.get("CC_Base_%s_%s"%(sd,b)) or o.vertex_groups.new(name="CC_Base_%s_%s"%(sd,b)) for b in("Foot","CalfTwist02","CalfTwist01")]
        for v in o.data.vertices:
            z_=v.co.z if abs(o.matrix_world[2][3])<1e-6 else (o.matrix_world@v.co).z; a=float(sm3((z_-.070)/.055)); b=float(sm3((z_-.20)/.16)); g1.add([v.index],1-a,"REPLACE"); g2.add([v.index],a*(1-b),"REPLACE"); g3.add([v.index],a*b,"REPLACE")
    objs.extend(o_)
def necktube(G,ids,top=1.604):
    P=G.M.X[ids]; n=72; a=np.linspace(0,2*np.pi,n,endpoint=False); c=np.array([0,.045]); pa=np.arctan2(P[:,1]-c[1],P[:,0]-c[0]); o=np.argsort(pa); ip=lambda v:np.interp((a+np.pi)%(2*np.pi)-np.pi,pa[o],v[o],period=2*np.pi); base=np.c_[ip(P[:,0]),ip(P[:,1]),ip(P[:,2])]; neckonly=wall_of(BP,BT[(BP[BT][:,:,2].min(1)>1.50)&(BP[BT][:,:,2].max(1)<1.66)&(np.abs(BP[BT][:,:,0]).max(1)<.12)])
    def rg(z,off):
        r=[]
        for t in a: h=neckonly[0].ray_cast((c[0],c[1],z),(math.cos(t),math.sin(t),0))[0]; r.append(np.hypot(h[0]-c[0],h[1]-c[1]) if h is not None else np.nan)
        r=np.array(r); r=np.where(np.isfinite(r)&(r<.085),r,np.nan); r=np.where(np.isfinite(r),r,np.nanmedian(r)); r=cyc(r[:,None],6)[:,0]+off; return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(n,z)]
    m1=rg(1.560,.0040); R=[base+[0,0,-.001],base*.5+m1*.5+[0,0,.004],m1,rg(1.580,.0036),rg(top-.002,.0040),rg(top,.0058),rg(top-.002,.0082),rg(1.588,.0092),rg(1.572,.0098),rg(1.562,.0100),rg(1.560,.0086)]; R=np.array(R); w=np.stack([body_weights(r_) for r_ in R]); vv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=2).mean(1))]; G.grid(R,w,True,lambda i,j:(.03+.40*j/n,G.F+.012+.05*vv[i]/vv[-1]*1.6)); covers.append(1)
def k4():
    G=Giysi("bogazli","bogazli",.92,.15); necktube(G,neckring(G)[:-1]); [G.turn(l,.010,.0012) for l in G.R if .9<G.X0[l][:,2].mean()<1.07 and abs(G.X0[l][:,0].mean())>.2]
    K=Giysi("aline","aline",.93,.15,smooth=50,duz=(.90,6)); K.turn(K.ring(lambda p:p[:,2].mean()<.8),.03,.0016); K.band(1.155,1.195); loops(K,(-2.2,-.94,.45,2.69,1.57),1.155,1.195); belt(K,1.175,col=("#0c0c0e","#c9ccd2"),name="kemer_siyah"); G.build(); K.build(); shorts(K.mat,K.S,(.05,K.F+.03)); boots(); return dict(skirt=("AR_d_aline",.685),covers=[G,K],legs=.78,boots=.45)
def k10():
    G=Giysi("ceket","ceket",.92,.10); lapel(G,neckring(G),[(1.,.004),(.93,.022),(.80,.050),(.66,.074),(.625,.078),(.612,.040),(.600,.040),(.588,.058),(.50,.054),(0,.044)])
    for l in G.R:
        p=G.X0[l]
        if p[:,2].mean()<1.15: G.turn(l,.022,.0018)
    G.button("on",(0,1.222),.0095,.0036,"#1c1d20"); K=Giysi("kalem","kalem_c",.92,.10,smooth=50,duz=(1.02,70)); K.turn(K.ring(lambda p:p[:,2].mean()<.7),.03,.0015); K.band(1.155,1.195); G.build(); K.build(); shorts(K.mat,K.S,(.05,K.F+.03)); pumps("stiletto_siyah"); return dict(skirt=("AR_d_kalem",.52),covers=[G,K],legs=.62,reach=.05)
OUTFIT2={1:k1,2:k2,4:k4,5:k5,6:k6,7:k7,8:k8,9:k9,10:k10}
