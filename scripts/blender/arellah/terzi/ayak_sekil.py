"""The shape of the sneaker (left, metres, on the foot as it stands): one skin stretched between the sole's outline and the edge of the opening."""
import numpy as np
O_=np.array([(.078,.071),(.0985,.0635),(.1115,.042),(.1145,.008),(.1155,-.030),(.121,-.070),(.1275,-.112),(.1235,-.152),(.104,-.184),(.073,-.198),(.0445,-.182),(.0325,-.146),(.0350,-.105),(.0435,-.060),(.0445,-.015),(.0435,.018),(.0465,.045),(.0585,.0640)])
I_=np.array([(.078,.056,.092),(.0935,.051,.088),(.1065,.033,.075),(.1100,.005,.066),(.1040,-.021,.074),(.0955,-.040,.087),(.0925,-.066,.0775),(.0900,-.094,.0645),(.0860,-.115,.0565),(.0785,-.123,.0540),(.0710,-.115,.0565),(.0670,-.094,.0645),(.0640,-.066,.0775),(.0600,-.040,.087),(.0510,-.021,.074),(.0455,.005,.066),(.0495,.033,.075),(.0625,.051,.088)])
F_=np.array([0,0,0,0,.12,.45,.8,1,1,1,1,1,.8,.45,.12,0,0,0.]); M=len(O_); ZT=.011
def per(P,q):
    """periodic smooth curve through the points, q in points"""
    P=np.asarray(P,float); P=P[:,None] if P.ndim==1 else P; i=np.floor(q).astype(int); t=(q-i)[...,None]; a,b,c,d=[P[(i+k)%M] for k in(-1,0,1,2)]; return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def lift(y): t=np.clip((-y-.135)/.063,0,1); return .008*t*t
def outline(q,off=0.):
    p=per(O_,q); e=1e-3; t=per(O_,q+e)-per(O_,q-e); t/=np.linalg.norm(t,axis=-1,keepdims=True); n=np.stack([-t[...,1],t[...,0]],-1); c=O_.mean(0); s=np.sign(((p-c)*n).sum(-1,keepdims=True).mean()); return p+n*s*off,n*s
def upper(q,v):
    """q round the shoe (0..18, heel=0, outer side first), v from the sole (0) to the opening (1)"""
    o,n=outline(q); i=per(I_,q); f=np.clip(per(F_,q)[...,0],0,1)[...,None]; z=np.zeros(q.shape+(1,)); A=np.concatenate([o,z+ZT],-1); up=np.array([0,0,1.]); n3=np.concatenate([n,z],-1); h=i[...,2:3]-ZT
    P1=A+up*(h*.42*(1-f)+.031*f)+n3*(.0055*(1-f)+.0010*f); P2=(i-up*h*.34+n3*(.0045))*(1-f)+(i+np.concatenate([(o-i[...,:2])*.50,z-.0005],-1))*f; v=v[...,None]; p=(1-v)**3*A+3*(1-v)**2*v*P1+3*(1-v)*v*v*P2+v**3*i; p[...,2]+=lift(p[...,1]); return p
TON=np.array([(-.126,.0500),(-.098,.0600),(-.068,.0735),(-.042,.0835),(-.027,.0960),(-.020,.1085)])
SZ=.80; UU=.76; UV0=.02; VH=.11   # the sheet: metres, where the strip of the upper lies on it
