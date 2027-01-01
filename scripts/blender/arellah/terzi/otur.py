"""A skirt or dress while she sits with her knees together, draped over lap and seat by the cloth solver: shape key Otur. blender -b kombin_N.blend -P otur.py"""
import bpy,os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+"/etek_otur.py").read(); sc=bpy.data.scenes["Arellah"]; info=eval(sc["etek"]) if sc["etek"] else None
if info:
    def r(a,b,n=1):
        global src; assert src.count(a)==n,(a,src.count(a)); src=src.replace(a,b)
    r('sc.objects["AR_tenis_Etek"]','sc.objects[info[0]]'); r('bpy.data.actions["AR_oturma"]','bpy.data.actions["AR_oturma_e"]'); r('"Etek_otur"','"Otur"',2); r("pin=np.where(S[:,2]>1.128)[0]","pin=np.where((S[:,2]>1.128)|(np.abs(S[:,0])>.30))[0]"); r("BT[(BW[:,arm_].sum(1)<.3)[BT].all(1)]","BT[(BW[:,arm_].sum(1)<.3)[BT].all(1)]"); r("th=.0065,every=1","th=.0050,every=1"); r("th=.0065,every=2","th=.0050,every=2"); r("kt=1,kc=.6,kb=.10","kt=.92,kc=.6,kb=.12"); r("kt=1,kc=.6,kb=.12","kt=.92,kc=.6,kb=.16"); r("F=G.X@Q;","""_nb=np.zeros((n,3)); _dg=np.bincount(G.E.ravel(),minlength=n)[:,None]+1e-9; _w=np.clip((S[:,2].min()+.16-S[:,2])/.10,.12,1)[:,None]; _w[pin]=0
for _ in range(14):   # the crumpled edge is smoothed
    _nb[:]=0; np.add.at(_nb,G.E[:,0],G.X[G.E[:,1]]); np.add.at(_nb,G.E[:,1],G.X[G.E[:,0]]); G.X=G.X+(_nb/_dg-G.X)*.5*_w
F=G.X@Q;"""); exec(compile(src,"otur","exec"))
