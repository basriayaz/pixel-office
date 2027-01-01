"""Paints the cloth on the flat pattern, true to size: weave, seams, stitches, pockets, wear. Colour and normal pictures for the jeans and the tee."""
import bpy,os,sys,time,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/")
from kumas import curve
import kirisik
rng=np.random.default_rng(4); R=4096; t0=time.time()
src=open(os.path.dirname(os.path.abspath(__file__))+"/kot.py").read(); K={"curve":curve,"np":np}; exec(src[src.index("WA=")if 0 else src.index("def panel"):src.index("def place")],dict(curve=curve,np=np,WA=1.155,HEM=.084),K); panel=K["panel"]
def blur(a,sy,sx):
    f=np.fft.rfft2(a); fy=np.fft.fftfreq(a.shape[0])[:,None]; fx=np.fft.rfftfreq(a.shape[1])[None]; return np.fft.irfft2(f*np.exp(-2*np.pi**2*((fy*sy)**2+(fx*sx)**2)),a.shape).astype(np.float32)
def noise(sy,sx,shape=(R,R)): a=blur(rng.standard_normal(shape).astype(np.float32),sy,sx); return a/a.std()
def field(X,Y_,P):
    """distance to a line, the length along it and the side; found on a coarse grid and refined"""
    P=np.asarray(P,float); q=4; x=X[::q,::q]; y=Y_[::q,::q]; D=np.full(x.shape,9.,np.float32); L=np.zeros_like(D); S=np.zeros_like(D); s=0
    for a,b in zip(P,P[1:]):
        d=b-a; l=np.hypot(*d)+1e-9; d=d/l; u=(x-a[0])*d[0]+(y-a[1])*d[1]; v=(x-a[0])*-d[1]+(y-a[1])*d[0]; c=np.clip(u,0,l); r=np.hypot(u-c,v); m=r<D; D[m]=r[m]; L[m]=(s+c)[m]; S[m]=np.where(v[m]<0,-r[m],r[m]); s+=l
    def up(f):
        n,m=X.shape; i=np.minimum(np.arange(n)/q,f.shape[0]-1.001); j=np.minimum(np.arange(m)/q,f.shape[1]-1.001); i0=i.astype(int); j0=j.astype(int); a=(i-i0)[:,None]; b=(j-j0)[None]; return ((f[i0][:,j0]*(1-b)+f[i0][:,j0+1]*b)*(1-a)+(f[i0+1][:,j0]*(1-b)+f[i0+1][:,j0+1]*b)*a).astype(np.float32)
    return up(S),up(L)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); ga=lambda v,m,w:np.exp(-((v-m)/w)**2)
def lin(h): return np.array([(lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5)],np.float32)
def save(n,a,cs):
    im=bpy.data.images.new(n,a.shape[1],a.shape[0]); im.colorspace_settings.name=cs; o=np.ones((*a.shape[:2],4),np.float32); o[...,:3]=a; im.pixels.foreach_set(o.ravel()); im.filepath_raw=Y+n+".png"; im.file_format="PNG"; im.save(); bpy.data.images.remove(im)
def normal(h,px):
    gy,gx=np.gradient(h,px); n=np.stack([-gx,-gy,np.ones_like(h)],2); return n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)
class Sheet:
    def __init__(s,size): s.px=size/R; s.h=np.zeros((R,R),np.float32); s.k=np.zeros((R,R),np.float32); s.th=np.zeros((R,R),np.float32)
    def win(s,x0,y0,x1,y1): i=slice(int(y0/s.px),int(y1/s.px)); j=slice(int(x0/s.px),int(x1/s.px)); yy=(np.arange(i.start,i.stop)+.5)*s.px; xx=(np.arange(j.start,j.stop)+.5)*s.px; return (i,j),*np.meshgrid(xx,yy)
    def stitch(s,w,S,L,off,ln=.0031,gap=.0012,r=.00045):
        u=np.mod(L,ln+gap); a=np.clip(np.abs(u-ln/2)-(ln/2-r),0,None); d=np.hypot(a,S-off)/r; m=np.clip(1.5-d,0,1); s.th[w]=np.maximum(s.th[w],m); s.h[w]+=.00035*np.sqrt(np.clip(1-d*d*.6,0,1)); s.h[w]-=.00022*ga(S,off,.0011); s.k[w]-=.10*ga(S,off,.0013)
def jeans():
    s=Sheet(1.6); pk=curve([(.066,1.17),(.072,1.125),(.098,1.086),(.150,1.069),(.262,1.066)],80); fly=curve([(.036,1.17),(.036,1.10),(.034,1.05),(.020,1.018),(.0,1.004)],50); yoke=curve([(.008,1.078),(.262,1.108)],40); pat=np.array([(.070,1.050),(.200,1.062),(.197,.955),(.137,.925),(.078,.943),(.070,1.050)])
    rop=noise(9,9); big=noise(110,110); mid=noise(28,28)
    for n,(front,sg) in enumerate(((True,1),(True,-1),(False,1),(False,-1))):
        x0=.40*n; w,X,Z=s.win(x0,0,x0+.40,1.19); c=(.085 if front else .125); x=(X-x0-c); x=x if sg>0 else -(X-x0-(.40-c)); z=Z; S=dict(panel(front)); H=s.h[w]; k=s.k[w]
        def felled(P,raised,rows,rope=1.):
            D,L=field(x,z,P); D=D*sg*raised; H[:]+=.0006*sm(D,-.0004,.0006)*(1-sm(D,.0105,.0122)); q=ga(D,.006,.009); k[:]+=rope*q*(.07*rop[w]+.07)-.35*ga(D,0,.0009)-.18*ga(D,.0122,.0012)
            for o in rows: s.stitch(w,D,L,o)
            return D,L
        ed={e:field(x,z,p) for e,p in S.items()}
        for e,rows,ra in(("out",(),1),("ins",((.0022,.0085) if front else()),1),("cf",(()if front else(.0022,.0085) if sg>0 else()),1)):
            D=np.abs(ed[e][0]); q=ga(D,.004,.008); k+=q*(.06*rop[w]+.05)-.30*ga(D,0,.0010); H+=.0005*(1-sm(D,.0100,.0118))*(1 if rows else .4)
            for o in rows: s.stitch(w,D,ed[e][1],o)
        D,L=ed["hem"]; D=np.abs(D); H+=.0007*(1-sm(D,.0150,.0166)); k+=ga(D,.009,.011)*(.10*rop[w]+.12)+.35*ga(D,0,.0022)-.25*ga(D,.0166,.0014); s.stitch(w,D,L,.0135)
        if front:
            D,L=field(x,z,pk); D=-D if D[(np.abs(x-.2)+np.abs(z-1.12)).argmin()//D.shape[1],(np.abs(x-.2)+np.abs(z-1.12)).argmin()%D.shape[1]]>0 else D
            H+=.0014*sm(D,-.0006,.0008)*1.; k+=-.55*ga(D,-.0012,.0016)+.30*ga(D,.0012,.0016); [s.stitch(w,D,L,o) for o in(.0028,.0092)]
            if sg>0:
                D,L=field(x,z,fly); D=np.where(np.abs(D)<1,D,D); q=(z>1.0); [s.stitch(w,np.abs(D) if o else D,L,o) for o in(0,.0055)]; H+=.0005*sm(.036-x,0,.0012)*(z>1.01)
            wh=sum(ga(z+(x-.12)*(.35+.1*i)-(1.005-.026*i),0,.0045)*ga(x,.10,.075)*(1-.12*i) for i in range(5)); k+=.05*wh
            k+=.21*ga(x,.115,.060)*sm(z,.50,.70)*(1-sm(z,.86,1.02))+.13*ga(x,.108,.050)*ga(z,.52,.075)+.05*ga(x,.106,.04)*ga(z,.30,.14)
        else:
            felled(yoke,1,(.0022,.0085)); P=np.array(pat); D,L=field(x,z,P); from_in=np.zeros(x.shape,bool)
            for (a,b),(c_,d) in zip(P,P[1:]): from_in^=((b>z)!=(d>z))&(x<(c_-a)*(z-b)/((d-b) or 1e-9)+a)
            D=np.where(from_in,np.abs(D),-np.abs(D)); H+=.0013*sm(D,-.0005,.0007); k+=-.50*ga(D,-.0012,.0018)+ga(D,.0015,.004)*(.22+.10*rop[w]); s.stitch(w,D,L,.0025); s.stitch(w,D,L,.0085); D2=z-(1.050+(x-.07)*.092); s.stitch(w,np.where(from_in,-D2,9),x,.0135)
            k+=.14*ga(x,.135,.075)*ga(z,.965,.075)+.06*ga(x,.11,.06)*ga(z,.70,.16)-.06*ga(z,.52,.05); 
            for i in range(4): pass
        cr=kirisik.field(x,z,front,sg).astype(np.float32); H+=.45*cr; k+=np.clip(cr/.0026,-1,1.2)*.085; s.h[w]=H; s.k[w]=k
    w,X,Z=s.win(0,1.24,1.6,1.30)   # the waistband: u along, 1.25..1.29 across
    for o in(1.2525,1.2875): s.stitch(w,Z-o,X,0)
    s.k[w]+=.30*ga(Z,1.29,.003)+.20*ga(Z,1.25,.003)+.08*rop[w]
    w,X,Z=s.win(0,1.34,.2,1.41)    # belt loops
    for o in(.0025,.0085): s.stitch(w,np.mod(X,.02)-o,Z,0)
    s.k[w]+=.15+.12*rop[w]
    yy,xx=np.mgrid[0:R,0:R].astype(np.float32); warp=noise(14,.8); warp2=noise(90,1.6); weft=noise(.6,5); tw=np.sin((xx+yy*.62)*2*np.pi/3.1).astype(np.float32); fib=.50*warp+.10*warp2+.22*weft+.34*tw
    k=np.clip(.29+.095*fib+s.k*.80+.045*big+.03*mid,0,1)[...,None]; a,b,c=lin("#141d33"),lin("#344d74"),lin("#a9bbd2"); col=np.where(k<.5,a+(b-a)*k*2,b+(c-b)*(k*2-1)); th=s.th[...,None]; f=(.82+.10*noise(1,1.2))[...,None]; col=col*(1-th)+lin("#b87a35")*f*th
    w,X,Z=s.win(1.3,1.34,1.42,1.46); r_=np.hypot(X-1.36,Z-1.40); col[w]=lin("#a8854a")*(1-.55*ga(r_,.0390,.004)-.25*ga(r_,.052,.003))[...,None]; s.h[w]=0   # the brass button, five times its size
    save("kot_renk",srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); h=s.h+.000040*tw+.000028*warp+.00012*np.clip(rop,-2,2)*np.clip(np.abs(s.k),0,.3); save("kot_normal",normal(h,s.px).astype(np.float32),"Non-Color"); print("BO jeans",round(time.time()-t0),flush=True)
def tee(crop=False):
    s=Sheet(1.04); src=open(os.path.dirname(os.path.abspath(__file__))+"/tisort.py").read(); N={"sys":sys,"curve":curve,"np":np,"CROP":crop,"HEM":1.218 if crop else 1.105,"TOP":1.538,"__builtins__":__builtins__}; exec("mir=lambda p:p[::-1]*[-1,1]\n"+src[src.index("UP={"):src.index("def torso")],N)
    for n,front in enumerate((True,False)):
        x0=.52*n; w,X,Z=s.win(x0,.44,x0+.52,1.04); x=X-x0-.26; z=Z-.44+1.06; S=N["body_piece"](front)
        for e,p in S:
            if e=="hem":
                if crop: D,L=field(x,z,p); D=np.abs(D); s.h[w]+=.0005*(1-sm(D,.0185,.0205)); s.k[w]-=.10*ga(D,.0205,.0012); [s.stitch(w,D,L,o,.0028,.0007,.0003) for o in(.0140,.0172)]
                continue
            D,L=field(x,z,p); D=np.abs(D); s.h[w]+=-.0007*ga(D,0,.0011)+.00022*ga(D,.004,.004); s.k[w]-=.35*ga(D,0,.0009)
            if e[:4]=="neck": s.stitch(w,D,L,.0045,.0026,.0006,.0003); s.k[w]-=.05*ga(D,.0045,.001)
            if e[:2]=="sh": s.stitch(w,D,L,.0045,.0026,.0006,.0003)
    b_,cap,SL=.137,.088,.165
    for n in(0,1):
        x0=.32*n; w,X,Z=s.win(x0,.0,x0+.32,.24); x=X-x0-.16; z=Z-.20; D=np.abs(z+SL); s.h[w]+=.00045*(1-sm(D,.0185,.0205)); s.k[w]-=.12*ga(D,.0205,.0012); [s.stitch(w,D,x+1,o,.0028,.0007,.0003) for o in(.0155,.0185)]
        for q in(1,-1):
            c=curve([(0,0),(q*.0425,-.0095),(q*.079,-.040),(q*.108,-.0725),(q*b_,-cap)],16); D,L=field(x,z,c); D=np.abs(D); s.h[w]+=-.0007*ga(D,0,.0011)+.0002*ga(D,.004,.004); s.k[w]-=.35*ga(D,0,.0009)
    w,X,Z=s.win(.66,.0,1.04,.24); rib=np.cos(X*2*np.pi/.0024); s.h[w]+=.00028*rib; s.k[w]+=.05*rib   # ribbing for the collar
    yy,xx=np.mgrid[0:R,0:R].astype(np.float32); kn=np.cos(xx*2*np.pi/3.0)*(.6+.4*np.cos(yy*2*np.pi/3.4+np.pi*(np.floor(xx/3)%2))); kn=kn.astype(np.float32); mel=.55*noise(1.1,7)+.45*noise(2.5,2.5); big=noise(120,120)
    if crop:   # fine rib knit: soft round ribs with narrow valleys, running along the body and the sleeves
        p_=.0034/s.px; c_=np.cos(xx*2*np.pi/p_); rb=np.sign(c_)*np.abs(c_)**.6; loop=np.cos(yy*2*np.pi/3.6)*np.clip(c_,0,1); s.h+=(.00030*rb+.00003*loop).astype(np.float32); k=np.clip(.80+.055*rb+.03*mel+.02*loop+.012*big+s.k*.45,0,1)[...,None]; a,b=lin("#9c9a97"),lin("#f6f5f2"); col=a+(b-a)*k; th=s.th[...,None]*.6; col=col*(1-th)+lin("#efeeea")*th
        save("crop_renk",srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("crop_normal",normal(s.h,s.px).astype(np.float32),"Non-Color"); print("BO crop",round(time.time()-t0),flush=True); return
    k=np.clip(.55+.085*mel+.035*kn+.02*big+s.k*.6,0,1)[...,None]; a,b=lin("#7f858c"),lin("#dfe2e5"); col=a+(b-a)*k; th=s.th[...,None]*.7; col=col*(1-th)+lin("#d5d8dc")*th
    save("tisort_renk",srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("tisort_normal",normal(s.h+.000020*kn+.000012*mel,s.px).astype(np.float32),"Non-Color"); print("BO tee",round(time.time()-t0),flush=True)
def skirt():
    """navy sports twill: pleats side by side (8.5 cm of cloth each), hem at y=.02; waistband at y .44-.48; plain cloth above"""
    s=Sheet(1.04); yy,xx=np.mgrid[0:R,0:R].astype(np.float32); X=xx*s.px; Z=yy*s.px; w=(slice(0,R),slice(0,R)); pl=np.mod(X,.085); st=np.zeros((R,R),np.float32); low=Z<.41; v=Z-.02
    for a,b in((.016,.0215),(.0285,.034)): m=sm(v,a-.0003,a+.0003)*(1-sm(v,b-.0003,b+.0003))*low; st=np.maximum(st,m); s.h+=.00035*m
    s.stitch(w,np.where(low,v,9),X,.0085,.0026,.0009,.00028); s.th*=0; s.k-=.25*ga(v,.0095,.0010)*low
    s.stitch(w,np.where(low&(v>.30),pl-.0445,9),Z,0,.0026,.0009,.00030); s.k+=.30*ga(pl,.0465,.0012)*low; s.k-=.35*ga(pl,.0010,.0016)*low*(v>.0)
    for o in(.4425,.4775): s.stitch(w,np.where((Z>.435)&(Z<.485),Z-o,9),X,0,.0026,.0009,.00030)
    for o in(.60,): s.stitch(w,Z-o-.018,X,0,.0026,.0009,.0003); s.stitch(w,Z-o-.022,X,0,.0026,.0009,.0003)
    tw=np.sin((xx+yy)*2*np.pi/4.2).astype(np.float32); f=.5*noise(1.2,1.2)+.3*noise(1,8)+.3*noise(8,1); big=noise(140,140); k=np.clip(.42+.10*tw+.07*f+.05*big+s.k*.6,0,1)[...,None]; a,b=lin("#0d1428"),lin("#2b3a61"); col=a+(b-a)*k; th=s.th[...,None]; col=col*(1-th)+lin("#22305a")*th; wh=(lin("#d9d9d6")*(1+.05*tw+.04*f)[...,None]); col=col*(1-st[...,None])+wh*st[...,None]
    save("etek_renk",srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("etek_normal",normal(s.h+.000022*tw+.000010*f,s.px).astype(np.float32),"Non-Color"); print("BO skirt",round(time.time()-t0),flush=True)
def shoe():
    """white leather with overlays, navy suede heel, punched toe, stitched rubber sole; true to size through the shape itself"""
    import ayak_sekil as A
    s=Sheet(A.SZ); px=s.px; col=np.ones((R,R,3),np.float32)*lin("#e4e3df"); g1,g2,g3=noise(1.6,1.6),noise(4,4),noise(60,60)
    w,X,Z=s.win(A.UV0,A.UV0,A.UV0+A.UU,A.UV0+A.VH); q=(X-A.UV0)/A.UU*A.M; v=np.clip((Z-A.UV0)/A.VH,0,1); c=4; P=A.upper(q[::c,::c].astype(float),v[::c,::c].astype(float)); seg=np.linalg.norm(np.diff(P,axis=0),axis=2); up=np.vstack([np.zeros((1,seg.shape[1])),np.cumsum(seg,0)]); tot=up[-1:]
    def big_(f):
        n,m=X.shape; a=np.minimum(np.arange(n)/c,f.shape[0]-1.001); b=np.minimum(np.arange(m)/c,f.shape[1]-1.001); i0,j0=a.astype(int),b.astype(int); a=(a-i0)[:,None]; b=(b-j0)[None]; return ((f[i0][:,j0]*(1-b)+f[i0][:,j0+1]*b)*(1-a)+(f[i0+1][:,j0]*(1-b)+f[i0+1][:,j0+1]*b)*a).astype(np.float32)
    dO=big_(up); dI=big_(tot-up); wx,wy=big_(P[...,0]),big_(P[...,1]); H=np.zeros_like(X); K=np.zeros_like(X); qs=np.minimum(q,A.M-q)
    # length along the shoe at the height we are at, for the stitches
    al=np.linalg.norm(np.diff(P,axis=1),axis=2); al=np.hstack([np.zeros((al.shape[0],1)),np.cumsum(al,1)]); AL=big_(al)
    def seam(D,rows,where,depth=.0010):   # D: distance into the overlay from its edge
        H[where]+=(depth*sm(D,-.0003,.0004))[where]; K[where]+=(-2.6*ga(D,-.0005,.0007)-.5*ga(D,-.0012,.0016)+.25*ga(D,.0006,.0006))[where]
        for o in rows: s.stitch(w,np.where(where,D,9),AL,o,.0021,.0008,.00026)
    ey=(qs>4.3); De=.0165-dI; seam(De,(.0016,.0036),ey); seam(dI*0+np.where(ey,dI,9)-.0,(.0018,),ey&(dI<.006),0)
    hm=np.interp(qs,[0,2.4,3.6,4.6,5.6,6.6,7.6,9],[0,0,.0,.010,.030,.031,.0225,.0205]); mg=qs>4.2; seam(hm-dO,(.0016,.0036),mg&(dI>.0175))
    hc=(2.55-.9*(dO/np.maximum(dO+dI,1e-4))**1.5-qs)*.0225; seam(hc,(.0016,.0036),(qs<3.4)&(dI>.004)); col_=np.interp(qs,[0,.9,1.6,2.0,3],[.034,.034,.026,.014,.0]); ta=(qs<2.05); Dt=np.minimum(col_-dI,(2.0-qs)*.024); seam(Dt,(.0016,),ta,.0010); tab=sm(Dt,-.0002,.0002)*ta
    ln=sm(np.abs(dI-.0105),0,.0004)*0; H+=ln
    pit=np.zeros_like(X); sp=.0062; ux=(wx-.0765)/sp; uy=(wy+.150)/sp; ro=np.round(uy); cx_=np.round(ux-.5*(ro%2)); dx=(ux-.5*(ro%2)-cx_)*sp; dy=(uy-ro)*sp; ok=(((cx_+.5*(ro%2))*sp/.021)**2+((ro*sp)/.021)**2<1)&(qs>7.); r=np.hypot(dx,dy); pit=(1-sm(r,.0008,.00115))*ok; H-=.0009*pit; K-=1.4*pit
    cr=ga(wy,-.108,.010)*np.sin(wy*2200+3*np.sin(wx*90))*(qs>5.5)*(dI>.017); H+=.00010*cr
    grain=(.000030*g2+.000014*g1)[w]; H+=np.where(tab>.5,.00005*g1[w],grain); lea=lin("#e9e8e4")*(1+.10*K+.012*g3[w]+.010*g2[w])[...,None]; su=lin("#1f2f57")*(1+.22*g1[w]+.12*g2[w]+.10*g3[w]+.5*K)[...,None]; C=lea*(1-tab[...,None])+su*tab[...,None]; th=s.th[w][...,None]; C=C*(1-th)+lin("#c9c6bd")*th*(1-tab[...,None]*.75)+0; ao=(1-.35*ga(dO,0,.0025)-.12*ga(dI,0,.0012))[...,None]; col[w]=C*ao; s.h[w]+=H; s.th[w]=0
    w,X,Z=s.win(A.UV0,.150,A.UV0+A.UU,.187); v=(Z-.150)/.036; s.stitch(w,v-.86,X,0,.0040,.0014,.0000001); gr=ga(v,.84,.030); da=(np.mod(X,.0056)<.0040)*(1-sm(np.abs(v-.84),.012,.022)); s.h[w]+=-.0008*gr+.0006*da+.00004*(np.clip(g2[w],-1.5,1.5))*(v<.74)-.0005*ga(v,.74,.012)-.0004*ga(v,.16,.012); col[w]=lin("#dcd7c8")*(1+.02*g3[w]-.35*gr+.35*da-.18*ga(v,.74,.014)-.12*ga(v,.16,.014)+.018*g2[w])[...,None]
    w,X,Z=s.win(.05,.33,.21,.64); x=X-.05; y=Z-.55; hb=np.abs(np.mod((x+0*y)/.024,1)*2-1)*.010; z_=np.mod(y+hb,.0062)/.0062; ri=sm(np.abs(z_-.5),.12,.20); s.h[w]+=.0012*ri; col[w]=lin("#d3cdbb")*(.80+.22*ri)[...,None]
    w,X,Z=s.win(.29,.54,.36,.68); u=(X-.30)/.0024; s.h[w]+=grain[:X.shape[0],:X.shape[1]] if grain.shape[0]>=X.shape[0] else 0; [s.stitch(w,np.abs(u-e)*.0024,Z,0,.0021,.0008,.00026) for e in(1.2,8.8)]; col[w]=lin("#e6e5e1")*(1-.0*u)[...,None]
    w,X,Z=s.win(.49,.54,.60,.80); s.h[w]+=.00016*np.sin((X+Z*.8)*2*np.pi/.0011)*np.cos((X-Z*.8)*2*np.pi/.0011); col[w]=lin("#eeedea")*(1+.05*np.sin((X+Z*.8)*2*np.pi/.0011)*np.cos((X-Z*.8)*2*np.pi/.0011))[...,None]
    w,X,Z=s.win(.69,.59,.73,.63); col[w]=lin("#b9babd")
    w,X,Z=s.win(A.UV0,.210,A.UV0+A.UU,.255); col[w]=lin("#dddcd8")*(1+.03*g1[w])[...,None]; s.h[w]+=.00004*g1[w]
    save("ayakkabi_renk",srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("ayakkabi_normal",normal(s.h,px).astype(np.float32),"Non-Color"); print("BO shoe",round(time.time()-t0),flush=True)
if __name__=="__main__": dict(kot=jeans,tisort=tee,crop=lambda:tee(True),etek=skirt,ayakkabi=shoe)[sys.argv[-1]]()
