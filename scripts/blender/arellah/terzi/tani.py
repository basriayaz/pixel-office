import sys,os,numpy as np
Z=np.load(os.path.expanduser("~/Documents/Arellah/yapim/terzi/")+sys.argv[-1]+".npz"); X,T,C,TP=Z["X"],Z["T"],Z["C"],Z["TP"]; n=Z["names"]
r=[]
for i,j in((0,1),(1,2),(2,0)): r.append(np.linalg.norm(X[T[:,i]]-X[T[:,j]],axis=1)/np.linalg.norm(C[:,i]-C[:,j],axis=1))
r=np.array(r).max(0); c=C.mean(1)
for k,name in enumerate(n):
    m=TP==k; print("TA",name,"max-stretch pct50/90/99",np.percentile(r[m],[50,90,99]).round(2)); 
    lo,hi=c[m].min(0),c[m].max(0); gx=np.clip(((c[m]-lo)/(hi-lo)*[6,6]).astype(int),0,5); g=np.full((6,6),np.nan)
    for a in range(6):
        for b in range(6):
            q=r[m][(gx[:,0]==a)&(gx[:,1]==b)]
            if len(q): g[5-b,a]=np.median(q)
    print(g.round(2))
print("TA bounds",X.min(0).round(3),X.max(0).round(3))
