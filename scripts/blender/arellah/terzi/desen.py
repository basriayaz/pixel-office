"""Paints a garment's cloth from its pattern file: blender -b -P desen.py -- GARMENT PICTURE. Fabrics and colours are listed here."""
import sys,os,pickle,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import boya; from boya import *
Y=boya.Y; t0=time.time()
#  picture: (garment, fabric, dark, light, thread, size in px)
D=dict(gomlek=("gomlek","poplin","#c9ccd2","#fbfbfc","#eceef1",4096),kalem=("kalem","yun","#0b0b0d","#26262a","#141416",2048))
def sheet(name):
    g,fab,dk,lt,th_,res=D[name]; d=pickle.load(open(Y+"d_%s.pkl"%g,"rb")); boya.R=res; S=d["size"]; F=d["free"]; s=Sheet(S); s.px=S/res; s.h=np.zeros((res,res),np.float32); s.k=np.zeros((res,res),np.float32); s.th=np.zeros((res,res),np.float32); px=s.px; sh=(res,res); N=lambda a,b:noise(a,b,sh)
    fine=.55e-3/px   # stitches are drawn a little thicker on coarse sheets
    ln,gp,rr=.0022,.0009,max(.00026,.6*px)
    for piece,P,kind,k in d["lines"]:
        P=np.asarray(P,float)+d["at"][piece]; m=.024+k.get("w",0); w,X,Z=s.win(*(np.maximum(P.min(0)-m,0)),*(np.minimum(P.max(0)+m,S-px))); Ds,L=field(X,Z,P); A=np.abs(Ds); H=np.zeros_like(X); K=np.zeros_like(X); rows=k.get("rows",())
        end=1-sm(A,.018,.021)
        if kind=="ek": H+=-.0005*ga(A,0,.0009)+.00016*ga(A,.0035,.0035); K+=-.32*ga(A,0,.0008)
        elif kind=="ek2": H+=.0008*sm(Ds,-.0003,.0004)*(1-sm(Ds,.010,.020)); K+=-.40*ga(Ds,-.0004,.0008)
        elif kind=="kat": H+=.0006*sm(Ds,-.0004,.0004)*(1-sm(Ds,.006,.018)); K+=-.38*ga(Ds,-.0003,.0008)
        elif kind=="pens": H+=-.00045*ga(A,0,.0008)+.0002*ga(A,.003,.003); K+=-.20*ga(A,0,.0007)
        elif kind=="etekucu": w_=k["w"]; H+=.00009*(1-sm(A,w_-.001,w_+.001)); K+=-.05*ga(A,w_,.0009)
        elif kind=="kirisik": H+=k["a"]*ga(A,0,k["b"]); K+=.08*ga(A,0,k["b"])
        elif kind=="serit": K+=0
        if kind=="cep": H+=.0009*sm(Ds,-.0004,.0005)*(1-sm(Ds,.012,.024)); K+=-.55*ga(Ds,-.0006,.0011)
        s.h[w]+=H; s.k[w]+=K
        for o in rows: s.stitch(w,A if k.get("both") else Ds,L,o,ln,gp,rr)
    # strips for bands, collars and cuffs, stitched along both edges
    for a,b in((.010,.060),(.068,.108)):
        w,X,Z=s.win(0,F+a,S-px,F+b); s.stitch(w,Z-F-a-.0045,X,0,ln,gp,rr); s.stitch(w,F+b-.0045-Z,X,0,ln,gp,rr); s.k[w]+=-.10*(ga(Z,F+a,.002)+ga(Z,F+b,.002))
    yy,xx=np.mgrid[0:res,0:res].astype(np.float32); f1=N(1.1,1.1); big=N(res/30,res/30); mm=.001/px; a,b=lin(dk),lin(lt); hh=0; amp=.10
    if fab=="poplin": tx=.6*N(.7,6)+.6*N(6,.7); v=.72+.05*tx+.03*big; hh=.000010*tx; wr=.045
    elif fab=="yun": tw=np.sin((xx+yy*1.1)*2*np.pi/max(3.2,1.1*mm)); mel=.6*N(1,4)+.5*N(3,1.2); v=.45+.09*tw+.11*mel+.05*big; hh=.000018*tw+.000012*mel
    elif fab=="flanel": mel=.7*N(1.2,5)+.6*N(4,1.4)+.4*f1; v=.50+.10*mel+.05*big; hh=.000020*mel
    elif fab=="krep": p_=N(.9*mm/2+.6,.9*mm/2+.6); v=.50+.06*p_+.04*f1+.04*big; hh=.000022*p_
    elif fab=="saten": st=N(.6,14); v=.60+.025*st+.05*big; hh=.000004*st
    elif fab=="triko": c_=np.cos(xx*2*np.pi/(1.9*mm)); rb=np.sign(c_)*np.abs(c_)**.7; v=.48+.10*rb+.05*N(1.2,2.5)+.03*big; hh=.00012*rb
    elif fab=="cizgi": tw=np.sin((xx+yy*1.1)*2*np.pi/max(3.2,1.1*mm)); mel=.6*N(1,4)+.5*N(3,1.2); v=.42+.06*tw+.10*mel+.04*big; hh=.000016*tw
    elif fab=="dokuma": tx=.6*N(.8,5)+.6*N(5,.8); v=.62+.07*tx+.03*big; hh=.000016*tx
    v=v+s.k*.62; v=np.clip(v,0,1)[...,None]; col=a+(b-a)*v
    if fab=="cizgi":
        for p,at in d["at"].items():
            Q=np.vstack([q for _,q in d["sides"][p]])+at; w,X,Z=s.win(*np.maximum(Q.min(0)-.012,0),*np.minimum(Q.max(0)+.012,S-px)); x=X-at[0]; st=1-sm(np.abs(np.mod(x+.0075,.015)-.0075),.00025,.0008); col[w]=col[w]*(1-.42*st[...,None])+lin("#b9bcc4")*(.42*st*(.8+.2*np.sin(Z*2*np.pi/.0016)))[...,None]
    th=(s.th*.85)[...,None]; col=col*(1-th)+lin(th_)*th
    save("%s_renk"%name,srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("%s_normal"%name,normal(s.h+hh,px).astype(np.float32),"Non-Color"); print("DE",name,res,round(time.time()-t0,1),flush=True)
def leather(name,c,c2,sole,gloss=1.):
    """shoe leather on the 1 x 1 sheet of topuk.Shoe"""
    res=1024; boya.R=res; s=Sheet(1.); s.px=1/res; s.h=np.zeros((res,res),np.float32); yy,xx=np.mgrid[0:res,0:res].astype(np.float32)/res; g=noise(1.6,1.6,(res,res)); b=noise(40,40,(res,res)); col=(lin(c)*(1+.05*g[...,None]*(1-gloss)+.04*b[...,None])).astype(np.float32); m=(yy>.485)&(yy<.99); col[(yy>.495)&(yy<.555)]=lin(sole)*.6; so=(yy>=.555)&(yy<.94)&(xx<.45); col[so]=lin(sole); ins=(yy>.59)&(yy<.66)&(xx>.5)&(xx<.6); col[ins]=lin(c2); col[(yy>.41)&(yy<.49)]=lin(c2); s.h=(.00002*(1-gloss)*g).astype(np.float32); n=normal(s.h,.35/res)
    save("%s_renk"%name,srgb(np.clip(col,0,1)).astype(np.float32),"sRGB"); save("%s_normal"%name,n.astype(np.float32),"Non-Color"); print("DE",name)
SHOE=dict(stiletto_siyah=("#08080a","#8d6a4f","#1a1412"),stiletto_ten=("#d9ab8c","#e3c3ab","#b98a6c"),stiletto_lacivert=("#141c38","#8d6a4f","#1a1412"),stiletto_altin=("#c9a769","#e3cda5","#8d6a4f"),bant_siyah=("#08080a","#2a2022","#120e0e"),cizme_siyah=("#0a0a0b","#241c1a","#0d0c0c"))
if __name__=="__main__":
    if os.path.exists(HERE+"/desen2.py"): exec(open(HERE+"/desen2.py").read())
    for n in sys.argv[sys.argv.index("--")+1:]: leather(n,*SHOE[n],gloss=.3 if "cizme" in n else 1.) if n in SHOE else sheet(n)
