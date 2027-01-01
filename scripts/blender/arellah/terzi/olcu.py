import numpy as np,os
B=np.load(os.path.expanduser("~/Documents/Arellah/yapim/terzi/beden.npz")); X,T=B["X"][0],B["T"]
def section(p,n,keep=None):
    n=np.array(n,float); n/=np.linalg.norm(n); d=(X-p)@n; s=[]
    for t in T:
        q=d[t]
        if (q>0).all() or (q<=0).all(): continue
        e=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if (d[a]>0)!=(d[b]>0): u=d[a]/(d[a]-d[b]); e.append(X[a]+(X[b]-X[a])*u)
        if len(e)==2: s.append(e)
    s=np.array(s); return s if keep is None else s[keep(s.mean(1))]
def hull(P):
    P=sorted(map(tuple,P.round(6)))
    def h(P):
        o=[]
        for p in P:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0])<=0:o.pop()
            o.append(p)
        return o[:-1]
    q=np.array(h(P)+h(P[::-1])); return np.linalg.norm(q-np.roll(q,1,0),axis=1).sum()
a=np.array([.151,.046,1.5]); d=np.array([.231,-.005,-.133]); L=np.linalg.norm(d); d/=L; e1=np.array([0,1.,0]); e1-=d*(e1@d); e1/=np.linalg.norm(e1); e2=np.cross(d,e1)
for t in(.06,.09,.12,.15,.18,.21): s=section(a+d*t,d,lambda c:(c[:,0]>.12)&(c[:,2]>1.2)).reshape(-1,3); q=np.c_[(s-a)@e1,(s-a)@e2]; print("arm",t,"girth",hull(q).round(3),"y",q[:,0].min().round(3),q[:,0].max().round(3),"up",q[:,1].min().round(3),q[:,1].max().round(3))
for x in(0,.03,.05,.065,.08,.1,.12,.14,.16,.18,.2,.22):
    s=section(np.array([x,0,0]),(1,0,0),lambda c:c[:,2]>1.0).reshape(-1,3); i=s[:,2].argmax(); m=s[(s[:,2]<1.56)]; f=m[m[:,2]>1.3]; print("x",x,"top",s[i].round(3),"front",f[f[:,1].argmin()].round(3),"back",f[f[:,1].argmax()].round(3),"underarm z",(s[(s[:,2]<1.47)&(s[:,2]>1.2)&(s[:,0]>.1)][:,2].max().round(3) if x>.12 and len(s[(s[:,2]<1.47)&(s[:,2]>1.2)]) else ""))
for z in(1.36,1.38,1.40,1.42,1.44,1.46,1.48,1.50,1.52,1.54,1.56,1.58):
    s=section(np.array([0,0,z]),(0,0,1)).reshape(-1,3); c=s[abs(s[:,0])<.03]; print("z",z,"front mid y",c[:,1].min().round(3),"back",c[:,1].max().round(3),"halfwidth",s[:,0].max().round(3),"neck hull",hull(s[abs(s[:,0])<.09][:,:2]).round(3) if z>1.53 else "","front y at x .05/.09/.13",[s[abs(s[:,0]-x)<.008][:,1].min().round(3) for x in(.05,.09,.13) if (abs(s[:,0]-x)<.008).any()])
