"""The strands: one sheet for every hairstyle. 8 columns (0-2 dense, 3-4 medium, 5-6 thin, 7 single hairs), left to right; lower half tapering ends, upper half blunt ends; the root is at the bottom of each half.
Grey, so that any colour can be laid over it. -> sac_renk.png, sac_alfa.png"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import boya; from boya import *
def main(res=4096):
    boya.R=res; r=np.random.default_rng(9); col=np.zeros((res,res),np.float32)+.30; al=np.zeros((res,res),np.float32); cw=res//8; hh=res//2; N=[150,130,120,58,48,17,13,4]; v=np.arange(hh)/hh
    for half in(0,1):
        for c in range(8):
            n=N[c]; order=np.linspace(.26,1.,n); nc_=[15,12,17,9,8,5,4,3][c]; cb=np.sort(r.uniform(.02,.98,nc_)); cv=r.uniform(.55,1.10,nc_)   # locks: neighbouring strands share a place and a shade, which is what one sees from afar
            for k in range(n):
                cl=r.uniform(-1,1); base=(r.uniform(.035,.965) if c<5 else r.uniform(.12,.88)); kc=r.integers(0,nc_); base=(.50*base+.50*(cb[kc]+r.normal(0,.012))) if c<5 else base; w0=r.uniform(.006,.030)*(1 if c<3 else 1.6 if c<5 else 3.2 if c<7 else 5.)
                x=base+w0*np.sin(v*r.uniform(2,7)+r.uniform(0,6.3))+.4*w0*np.sin(v*r.uniform(8,17)+r.uniform(0,6.3)); x=np.clip(x,.012,.988)*cw+c*cw
                e=(r.uniform(.70,1.) if c<5 else r.uniform(.55,1.))**.8 if half==0 else r.uniform(.90,.996); s0=r.uniform(0,.075) if c<3 else r.uniform(0,.15) if c<5 else r.uniform(0,.22); wd=r.uniform(1.2,2.9)*np.clip((e-v)/(.22 if half==0 else .05),0,1)**.5; on=(v>s0)&(v<e); b=order[k]*cv[kc]*r.uniform(.80,1.12)*(1+.07*np.sin(v*r.uniform(5,15)+r.uniform(0,6)))
                yy=np.arange(hh)[on]+half*hh; xx=x[on]; wo=wd[on]; bo=b[on]; x0=np.floor(xx).astype(int)
                for d in(-3,-2,-1,0,1,2,3):
                    xi=x0+d; cov=np.clip(wo+.5-np.abs(xi+.5-xx),0,1); m=(xi>=c*cw)&(xi<(c+1)*cw); y_,x_,q=yy[m],xi[m],cov[m]; col[y_,x_]=col[y_,x_]*(1-q)+bo[m]*(1-.25*abs(d)/2)*q; al[y_,x_]=np.maximum(al[y_,x_],q)
    V=np.mod(np.arange(res),hh)[:,None]/hh; col*=(.62+.38*np.clip(V/.10,0,1)); col=np.clip(col,0,1)
    # colour bleeds out into the empty part, so that no dark edge shows
    m=al; f=col*m; 
    for s in(3,9,27): g=blur(f,s,s)/np.maximum(blur(m,s,s),1e-4); col=np.where(al>.04,col,g); 
    save("sac_renk",np.repeat(np.clip(col,0,1)[...,None],3,2),"sRGB"); save("sac_alfa",np.repeat(np.clip(al*1.0,0,1)[...,None],3,2),"Non-Color"); print("SD",[round(float(al[:hh,c*cw:(c+1)*cw][hh//5:hh//2].mean()),2) for c in range(8)])
main()
