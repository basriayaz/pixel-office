from topuk import bend
def inflate(X,z0,z1,t,soft=.03):
    """the collider thicker between two heights: what is worn beneath"""
    a=X[BT]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); N=np.zeros_like(X)
    for k in range(3): np.add.at(N,BT[:,k],f)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; w=np.clip((X[:,2]-z0)/soft,0,1)*np.clip((z1-X[:,2])/soft,0,1)*(np.abs(X[:,0])<.23); return X+N*(t*w)[:,None]
# ---------------- trousers
def pantolon(f,name,knee,hemw,HEM,thigh=(.238,.258),pleat=False,WA=1.155,slant=0.):
    s=Kalip(.0145); cx=lambda y:np.interp(y,[0,.5,.75],[.106,.108,.110])
    for fr,nm in((True,"on"),(False,"arka")):
        k,h,t=(knee[0],hemw[0],thigh[0]) if fr else (knee[1],hemw[1],thigh[1]); zk=.52
        if fr:
            cf=C_([(.006,WA),(.002,1.07),(.0,.99),(-.012,.938),(-.044,.913)],20); I=[(-.044,.913),(cx(.75)-t/2-.010,.75),(cx(zk)-k/2,zk),(cx(.2)-(h*.7+k*.3)/2,.22),(cx(0)-h/2,HEM)]; O=[(cx(0)+h/2,HEM),(cx(.2)+(h*.7+k*.3)/2,.22),(cx(zk)+k/2,zk),(cx(.75)+t/2+.012,.74),(.254,.88),(.254,.96),(.236,1.06),(.186,WA)]; w0=.006,WA
        else:
            cf=C_([(.036,WA+.018),(.020,1.08),(.003,1.0),(-.020,.940),(-.100,.909)],24); I=[(-.100,.909),(cx(.75)-t/2-.022,.75),(cx(zk)-k/2,zk),(cx(.2)-(h*.7+k*.3)/2,.22),(cx(0)-h/2,HEM)]; O=[(cx(0)+h/2,HEM),(cx(.2)+(h*.7+k*.3)/2,.22),(cx(zk)+k/2,zk),(cx(.75)+t/2+.024,.74),(.276,.88),(.276,.96),(.262,1.06),(.216,WA)]; w0=.036,WA+.018
        ni=int((.913-HEM)/s.h/.97); no=int((WA-HEM)/s.h/.97); o=C_(O,no); i=C_(I,ni); hm=C_([I[-1],(cx(0)-h*.22,HEM+slant*.85*(1 if fr else -1)),(cx(0)+h*.22,HEM+slant*.85*(1 if fr else -1)),O[0]] if slant else [I[-1],O[0]],max(10,int(h/s.h))); S=[("cf",cf),("ins",i),("hem",hm),("out",o),("bel",C_([O[-1],w0],13))]
        def place(sg,o=o,i=i,fr=fr):
            f_=-1 if fr else 1; n=i[::-1]
            def q(P):
                x=P[:,0]*sg; y=P[:,1]; ox=np.interp(y,o[:,1],o[:,0]); ix=np.interp(y,n[:,1],n[:,0]); a=np.clip(x/ox,0,1)*np.pi/2; w=np.interp(y,[.86,.97,1.07,WA],[.200,.200,.185,.150]); d=np.interp(y,[.86,.97,1.07,WA],[.135,.150,.135,.115]); U=np.c_[w*np.sin(a),.02+f_*d*np.cos(a)]; g_=x<0; U[g_]=np.c_[np.full(g_.sum(),.002),.02+f_*(d[g_]+x[g_]*(2.2 if fr else 1.2))]
                u=(2*(x-ix)/(ox-ix)-1)*np.pi/2; ax=np.interp(y,[.057,.566,1.047],[.080,.089,.096]); ay=np.interp(y,[-.05,.057,.566,1.047],[.0,.012,.010,.005]); r=np.maximum((ox-ix)/np.pi,np.interp(y,[.05,.5,.8],[.058,.066,.088])); rx=np.minimum(r,ax-.006); ry=np.minimum(2*r-rx,.13); G_=np.c_[ax+rx*np.sin(u),ay+f_*ry*np.cos(u)*np.interp(y,[-.05,.06,.2],[1.25,1.2,1.])]; k_=np.clip((y-.83)/.085,0,1); k_=(k_*k_*(3-2*k_))[:,None]; R=G_*(1-k_)+U*k_; return np.c_[R[:,0]*sg,R[:,1],y]
            return q
        s.pair(nm,S,place)
        for q_ in "LR":
            sg=1 if q_=="L" else -1; m=lambda L:np.array(L,float)*[sg,1]
            s.line(nm+q_,m([(cx(0),HEM),(cx(.5),.5),(cx(.75),.76),(.112 if fr else .118,.93)]),"kirisik",a=.0011,b=.0017); s.line(nm+q_,m([I[-1],O[0]]),"etekucu",w=.038)
            if fr:
                s.line("on"+q_,m([(.166,WA),(.205,1.085),(.250,.990)]),"cep",rows=(.0022,))
                if q_=="L": s.line("onL",[(.034,WA),(.034,1.05),(.026,1.018),(.001,.998)],"dikis",rows=(0,)); s.line("onL",[(.003,WA),(.001,1.0)],"ek2")
                if pleat:
                    for x_ in(.072,.108): s.line("on"+q_,m([(x_,WA),(x_+.006,1.06),(x_+.008,.985)]),"kat"); s.line("on"+q_,m([(x_+.006,1.06),(x_+.008,.97)]),"kirisik",a=.0016,b=.004)
            else: s.line("arka"+q_,m([(.080,1.062),(.196,1.070)]),"kat",rows=(.0022,-.0065)); s.line("arka"+q_,m([(.128,WA),(.134,1.070)]),"pens")
    s.sew(("onL","cf"),("onR","cf"),True); s.sew(("arkaL","cf"),("arkaR","cf"),True)
    for q in "LR": s.sew(("on"+q,"ins"),("arka"+q,"ins")); s.sew(("on"+q,"out"),("arka"+q,"out"))
    s.seams(); P=("onL","onR","arkaL","arkaR")
    def hemh(st,Yy): h=hemh.h; Yy[h,2]=np.maximum(Yy[h,2],HEM-.030)
    hemh.hem=P
    drape(s,name,(80,60,f),kt=1.,kc=.8,kb=(.35,.35,.35),mu=(.08,.12,.15),holds=[waistpin(s,[(p,"bel") for p in P]),hemh],th=.0065,arms=False,body=lambda X:(inflate(bend(X),-.2,.05,.0085),BTL),every=(1,3,4),sub=(6,9,11))
# ---------------- tops
def askili(f):
    s=Kalip(.0115); LOW[0]=.0
    F=dict(ust=C_([(0,1.482),(.060,1.474),(.120,1.462)],10),kol=C_([(.120,1.462),(.146,1.425),(.176,1.396),(.214,1.384)],10),side=C_([(.214,1.384),(.226,1.35),(.220,1.29),(.206,1.225),(.200,1.18),(.206,1.095)],25),hem=C_([(.206,1.095),(0,1.095)],18))
    A=dict(ust=C_([(0,1.352),(.045,1.353),(.082,1.360)],7),kol=C_([(.082,1.360),(.130,1.366),(.180,1.376),(.216,1.384)],13),side=C_([(.216,1.384),(.222,1.35),(.206,1.29),(.186,1.225),(.182,1.18),(.196,1.095)],25),hem=C_([(.196,1.095),(0,1.095)],17))
    for nm,D,fr in(("on",F,True),("arka",A,False)):
        E=[("ustL",D["ust"]),("kolL",D["kol"]),("sideL",D["side"])]; s.piece(nm,E+[("hem",np.vstack([D["hem"],mir(D["hem"])[1:]]))]+[(k[:-1]+"R",mir(p)) for k,p in E[::-1]],torso(-1 if fr else 1,fr))
        for q in E: s.line(nm,q[1],"kat") if q[0]!="sideL" else 0; s.line(nm,mir(q[1]),"kat") if q[0]!="sideL" else 0
    for q in "LR": s.sew(("on","side"+q),("arka","side"+q))
    s.seams(); EK=[(p,"kol"+q) for p in("on","arka") for q in "LR"]; EU=[("arka","ust"+q) for q in "LR"]; p=[(("on","kolL"),0,(.088,-.058,1.460)),(("on","kolR"),-1,(-.088,-.058,1.460)),(("arka","kolL"),0,(.076,.098,1.372)),(("arka","kolR"),-1,(-.076,.098,1.372))]
    drape(s,"askili",(90,70,f),kt=.95,kc=.6,kb=(.05,.04,.04),mu=(.03,.05,.06),holds=[yakin(s,EK[:2],pins=p+[(("on","kolL"),-1,(.152,.028,1.378)),(("on","kolR"),0,(-.152,.028,1.378))]),cizgi(s,EU+[("arka","kolL"),("arka","kolR")]),_tk(s)],th=.0036,damp=(.96,.95,.88),tape=[(EU+EK[2:],.84),(EK[:2],.86)])
def tekkol(f):
    s=Kalip(.0135); LOW[0]=.030
    for nm,fr in(("on",True),("arka",False)):
        nk=[(-.068,TOP),(-.030,1.522),(.050,1.476),(.140,1.424),(.226 if fr else .218,1.402)] if fr else [(-.068,TOP),(-.030,1.530),(.050,1.494),(.140,1.434),(.218,1.402)]; sd=[(.226 if fr else .218,1.402),(.236 if fr else .226,1.36),(.226 if fr else .212,1.29),(.206 if fr else .196,1.225),(.206 if fr else .198,1.10)]; sr=[(-.206 if fr else -.198,1.10),(-.210 if fr else -.200,1.20),(-.232 if fr else -.222,1.275)]; ah=[(-.232 if fr else -.222,1.275),(-.196,1.335),(-.172,1.42),(-.170,1.514)]
        E=[("neck",C_(nk,26)),("sideL",C_(sd,24)),("hem",C_([sd[-1],(0,1.10),sr[0]],30)),("sideR",C_(sr,14)),("ahR",C_(ah,20)),("shR",C_([(-.170,1.514),(-.068,TOP)],9))]; E=[(k,lay(p,fr)) for k,p in E]
        for i in range(len(E)): E[i][1][0]=E[i-1][1][-1]
        s.piece(nm,E,torso(-1 if fr else 1,fr)); s.line(nm,E[0][1],"kat")
        for i,(a,b) in enumerate(((.02,.030),(.09,.055),(.17,.075))): s.line(nm,lay([(-.150+i*.012,1.500-i*.012),(-.05+a,1.455-b),(.13+a*.5,1.40-b*1.4)],fr),"kirisik",a=.0016,b=.006)
    for q in("sideL","sideR","shR"): s.sew(("on",q),("arka",q))
    sleeve(s,"kol","R",.232,.105,.455,.165,puff=.050,n=20,flare=[(.236,.20),(.222,.32)]); set_in(s,"kol","R"); s.seams()
    T_=[("on","neck"),("arka","neck")]
    drape(s,"tekkol",(135,70,f),kt=.95,kc=.65,kb=(.08,.07,.07),mu=(.05,.07,.09),holds=[omuz(s,.070,sides="R"),yakin(s,T_,pins=[(("on","neck"),-1,(.158,.022,1.402))]),_tk(s),bilek(s,"R",r0=.040,tot=110)],th=.0036,tape=[(T_,.92)],every=(1,2,4),damp=(.86,.90,.85),tot=110)
def bogazli(f):
    s=Kalip(.0125); bodice(s,[(0,1.500),(.034,1.506),(.056,1.522),(.068,TOP)],[(0,1.524),(.034,1.526),(.056,1.532),(.068,TOP)],[(.226,.218,1.417),(.234,.224,1.377),(.212,.200,1.31),(.180,.170,1.235),(.176,.168,1.19),(.188,.182,1.105)],None)
    for q in "LR": sleeve(s,"kol",q,.137,.088,.500,.076); set_in(s,"kol",q)
    s.seams(); [s.line("kol"+q,dict(s.sides["kol"+q])["cuff"],"etekucu",w=.020) for q in "LR"]
    drape(s,"bogazli",(100,70,f),kt=.85,kc=.40,kb=(.10,.08,.08),holds=[omuz(s,.070),_tk(s)],th=.0036)
# ---------------- dresses: a tick above the knee
DS=[(.228,.220,1.417),(.236,.224,1.377),(.208,.192,1.31),(.168,.158,1.235),(.164,.156,1.20),(.184,.180,1.14),(.226,.232,1.05),(.246,.260,.97),(.246,.258,.89),(.236,.246,.78),(.222,.232,.615)]
def _dress(s,f,name,pins,**k): x,tp,el=pins; drape(s,name,(100,70,f),kt=.98,kc=.62,kb=(.25,.22,.22),mu=(.06,.09,.11),holds=[omuz(s,x),cizgi(s,el)],th=.0045,tape=[(NE,tp)],**k)
def elbise(f,name,nF,nB,sh,sl,extra,pins,slit=None):
    s=Kalip(.0140); S=DS; hemz=S[-1][2]; LOW[0]=.0; ns=62; D={}
    for fr,nm in((True,"on"),(False,"arka")):
        nk=lay(C_(nF if fr else nB,20),fr); shl=C_([(sh[0],sh[2]),(sh[1],1.514)],7); shl=lay(shl+np.c_[np.zeros(8),.0012*np.sin(np.linspace(0,np.pi,8))],fr); s0=(S[0][0 if fr else 1],S[0][2]); ah=lay(C_([(sh[1],1.514),(.157,1.478),(.165,1.446),(.188,1.424),s0] if fr else [(sh[1],1.514),(.163,1.478),(.170,1.446),(.190,1.424),s0],16),fr); sd=lay(C_([((a if fr else b),z) for a,b,z in S],ns),fr); sd[:,1]-=.0; he=C_([sd[-1],(0,sd[-1][1])],16); E=[("neckL",nk),("shL",shl),("ahL",ah),("sideL",sd)]
        for i in range(1,4): E[i][1][0]=E[i-1][1][-1]
        L=list(E); R=[(k_[:-1]+"R",mir(p)) for k_,p in E[::-1]]
        if slit: j=int(np.argmin(abs(sd[:,1]-slit))); L[-1:]=[("sideL",sd[:j+1]),("yirL",sd[j:])]
        s.piece(nm,L+[("hem",np.vstack([he,mir(he)[1:]]))]+R,torso(-1 if fr else 1,fr)); s.line(nm,np.vstack([he,mir(he)[1:]]),"etekucu",w=.030); s.line(nm,nk,"kat"); s.line(nm,mir(nk),"kat")
        for sg in(1,-1): s.line(nm,lay([(sg*.098,1.33 if fr else 1.40),(sg*.080,1.21),(sg*.094,1.07)],fr),"pens")
    for q in "LR": s.sew(("on","sh"+q),("arka","sh"+q)); s.sew(("on","side"+q),("arka","side"+q)); sleeve(s,"kol",q,*sl); set_in(s,"kol",q); s.line("kol"+q,dict(s.sides["kol"+q])["cuff"],"etekucu",w=.022)
    s.seams(); extra(s); _dress(s,f,name,pins)
def yirtmacli(f):
    elbise(f,"yirtmacli",[(0,1.440),(.050,1.440),(.074,1.441),(.081,1.449),(.084,1.480),(.088,TOP-.004)],[(0,1.500),(.045,1.504),(.074,1.518),(.088,TOP-.004)],(.088,.168,TOP-.004),(.140,.088,.190,.128),lambda s:[s.line(p,[(-.18,1.205),(0,1.203),(.18,1.205)],"ek") for p in("on","arka")]+[s.line("arka",[(0,1.48),(0,.615)],"ek")],(.090,.96,NE),slit=.83)
def sirt(f):
    elbise(f,"sirt",[(0,1.504),(.045,1.507),(.078,1.522),(.092,TOP-.006)],[(0,1.232),(.030,1.300),(.058,1.385),(.080,1.470),(.092,TOP-.006)],(.092,.168,TOP-.006),(.136,.088,.495,.076),lambda s:[s.line("arka",[(0,1.225),(0,.615)],"ek"),s.line("arka",[(0,.615),(0,.76)],"kat")],(.094,.93,NE))
def gogus(f):
    def ex(s):
        s.line("on",lay([(0,1.362),(-.050,1.300),(-.135,1.215)],True),"kat",rows=(.0022,)); s.line("on",[(-.135,1.200),(-.120,1.05),(-.070,.86),(-.040,.70),(-.030,.615)],"kat",rows=(.0022,))
        for i in range(6): s.line("on",lay([(-.140,1.215-.004*i),(-.02,1.262-.030*i+.012),(.175,1.33-.052*i)],True),"kirisik",a=.0024,b=.0062)
        for i in range(4): s.line("on",[(-.132,1.185-.010*i),(-.02,1.120-.045*i),(.10-.02*i,1.045-.070*i)],"kirisik",a=.0024,b=.0070)
    elbise(f,"gogus",[(0,1.362),(.028,1.408),(.056,1.462),(.074,1.508),(.084,TOP-.002)],[(0,1.508),(.045,1.512),(.070,1.524),(.084,TOP-.002)],(.084,.168,TOP-.002),(.140,.088,.375,.100),ex,(.086,.95,NE))
# ---------------- waistcoat, jacket, A-line skirt
def yelek(f):
    s=Kalip(.0135); S=[(.222,.214,1.392),(.232,.220,1.36),(.214,.198,1.30),(.180,.170,1.225),(.178,.172,1.19),(.206,.212,1.12),(.226,.236,1.085)]
    bodice(s,[(0,1.330),(.030,1.385),(.058,1.450),(.078,1.505),(.088,TOP-.004)],[(0,1.498),(.045,1.503),(.074,1.518),(.088,TOP-.004)],S,None,sh=(.088,.142),shz=(TOP-.004,1.522),low=.028,ahF=[(.142,1.522),(.132,1.478),(.140,1.436),(.170,1.405),(.222,1.392)],ahB=[(.142,1.522),(.140,1.478),(.150,1.436),(.178,1.405),(.214,1.392)],hemF=[(.226,1.085),(.130,1.066),(.072,1.040),(.048,1.040),(.0,1.082)],hemB=[(.236,1.085),(0,1.094)],n=(16,5,16))
    s.seams(); LOW[0]=.028; b=1.30; z0=lay([(0,1.33)],True)[0,1]; s.line("on",[(0,z0),(0,1.052)],"ek2",rows=(.0030,)); 
    for p in("on","arka"):
        d=dict(s.sides[p])
        for e in("neckL","neckR","ahL","ahR","hem"): s.line(p,d[e],"kat",rows=(.0050,-.0050)) if e!="hem" else s.line(p,d[e],"etekucu",w=.006)
    for sg in(1,-1): s.line("on",[(sg*.092,1.32),(sg*.080,1.205),(sg*.088,1.07)],"pens"); s.line("on",[(sg*.075,1.128),(sg*.165,1.140)],"kat",rows=(.0022,-.0100)); s.line("arka",[(sg*.090,1.40),(sg*.075,1.21),(sg*.095,1.09)],"pens")
    s.line("arka",[(0,1.50),(0,1.08)],"ek"); drape(s,"yelek",(80,70,f),kt=1.,kc=.8,kb=(.5,.45,.45),mu=(.08,.12,.15),holds=[omuz(s,.090),cizgi(s,NE,.0065),belotur(s,1.12,1.33,.013)],tape=[(NE,.96),([(p,"ah"+q) for p in("on","arka") for q in "LR"],.97)],th=.0060,body=lambda X:(inflate(X,1.03,1.205,.0105),BT))
def ceket(f):
    s=Kalip(.0140); S=[(.244,.234,1.405),(.250,.240,1.365),(.232,.218,1.30),(.200,.190,1.225),(.198,.192,1.19),(.228,.232,1.10),(.256,.268,1.01),(.262,.274,.985)]
    bodice(s,[(0,1.300),(.018,1.350),(.042,1.420),(.068,1.490),(.090,TOP)],[(0,1.512),(.045,1.516),(.074,1.526),(.090,TOP)],S,None,sh=(.090,.186),shz=(TOP,1.520),low=.030,ahF=[(.186,1.520),(.170,1.478),(.176,1.440),(.204,1.413),(.244,1.405)],ahB=[(.186,1.520),(.176,1.478),(.182,1.440),(.206,1.413),(.234,1.405)],hemF=[(.262,.985),(.12,.978),(.045,.982),(.010,1.02),(0,1.06)],hemB=[(.274,.985),(0,.982)],n=(18,9,16))
    for q in "LR": sleeve(s,"kol",q,.170,.108,.500,.112); set_in(s,"kol",q); s.line("kol"+q,dict(s.sides["kol"+q])["cuff"],"etekucu",w=.030)
    s.seams(); z0=lay([(0,1.300)],True)[0,1]; s.line("on",[(0,z0),(0,1.03)],"ek2",rows=(.0050,))
    for sg in(1,-1):
        s.line("on",[(sg*.098,1.34),(sg*.084,1.205),(sg*.096,1.10)],"pens"); s.line("arka",[(sg*.150,1.44),(sg*.092,1.32),(sg*.080,1.21),(sg*.110,1.05),(sg*.115,.985)],"ek"); K_=[(sg*.085,1.108),(sg*.200,1.122),(sg*.202,1.070),(sg*.088,1.056),(sg*.085,1.108)]; s.line("on",K_ if sg<0 else K_,"cep",rows=(.0045,)) if 0 else s.line("on",[(sg*.082,1.110),(sg*.202,1.124)],"kat",rows=(.0022,)); s.line("on",[(sg*.082,1.110),(sg*.085,1.060),(sg*.200,1.073),(sg*.202,1.124)],"ek",rows=(.0050,))
    s.line("arka",[(0,1.51),(0,.982)],"ek"); drape(s,"ceket",(100,70,f),kt=1.,kc=.85,kb=(.6,.55,.55),mu=(.08,.12,.15),holds=[omuz(s,.092,lift=.004),cizgi(s,NE,.010),belotur(s,1.12,1.33,.016)],tape=[(NE,.96)],th=.0075,body=lambda X:(inflate(X,.93,1.205,.0100),BT))
AK=[(.182,.182,1.155),(.217,.224,1.10),(.244,.256,1.03),(.258,.274,.97),(.270,.286,.90),(.284,.300,.80),(.300,.316,.685)]
G_.update(p_dar=lambda f:pantolon(f,"p_dar",(.172,.194),(.126,.146),.105),p_duz=lambda f:pantolon(f,"p_duz",(.196,.216),(.190,.212),.012,slant=.026),p_bol=lambda f:pantolon(f,"p_bol",(.262,.290),(.278,.306),-.008,thigh=(.262,.288),pleat=True,slant=.032),
    askili=askili,tekkol=tekkol,bogazli=bogazli,yirtmacli=yirtmacli,sirt=sirt,gogus=gogus,yelek=yelek,ceket=ceket,aline=lambda f:etek(f,"aline",AK,vent=0),kalem_c=lambda f:etek(f,"kalem",SK))
