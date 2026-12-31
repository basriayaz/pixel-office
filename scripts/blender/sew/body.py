# the woman's body, its landmarks and a few girths, saved for the sewing room
import os,sys,numpy as np
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"build_people.py"); src=open(ROOT).read().split("\n"); end=next(i for i,l in enumerate(src) if "wardrobe.py" in l and l.startswith("exec(")); __file__=ROOT
exec("\n".join(src[:end])); Jm = lambda n, s="m": B.joint(M[s], n); OUT=os.environ["SEW"]
exec(compile(open(os.path.dirname(ROOT)+"/fit.py").read(),"fit.py","exec"))
SEX=os.environ.get("SEX","f"); v=M[SEX]; print("NB",NBODY,v.shape,"y",v[:NBODY].min(0),v[:NBODY].max(0))
J={}
for n in ("neck","head","pelvis","spine-1","spine-2","spine-3","spine-4","l-shoulder","l-elbow","l-hand","l-upper-leg","l-knee","l-clavicle","l-ankle"):
    try: J[n]=[float(q) for q in Jm(n,SEX)]
    except Exception as e: print("no",n,e)
for k,q in J.items(): print(k,[round(x,3) for x in q])
arm=W[:,ARM_B].sum(1)
np.savez(OUT+f"/body_{SEX}.npz",v=v,faces=np.array([list(f) for f in skin_faces if len(f)==4]),arm=arm,head=W[:,BONES.index("head")],hand=W[:,HAND_B].sum(1),leg=W[:,LEG_B].sum(1),**{"J_"+k.replace("-","_"):np.array(q) for k,q in J.items()})
F=fig(SEX)
for y in np.arange(F.J("pelvis")[1]-.08,F.J("neck")[1]+.03,.03):
    r=F.level(y); print("y %.3f front %.3f side %.3f back %.3f"%(y,r[0],r[18],r[36]))
