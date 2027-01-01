"""The skirt while she sits: draped over the thighs and the seat by the cloth solver, kept as a shape key (Etek_otur) on the skirt."""
import bpy,os,sys,time,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from kumas import *
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); t0=time.time(); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; body=sc.objects["CC_Base_Body"]; sk=sc.objects["AR_tenis_Etek"]
B=np.load(Y+"beden.npz"); BT=B["T"]; BW=B["W"].astype(float); bones=[str(b) for b in B["bones"]]; PB=[arm.pose.bones[b] for b in bones]; AM=arm.matrix_world.copy()
def grab(): bpy.context.view_layer.update(); return np.array([AM@p.matrix@p.bone.matrix_local.inverted()@AM.inverted() for p in PB])
act=bpy.data.actions["AR_oturma"]; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]; [setattr(t,"mute",True) for t in arm.animation_data.nla_tracks]; sc.frame_set(97); sit=[p.matrix_basis.copy() for p in arm.pose.bones]; Ms=grab()
arm.animation_data.action=None
for p in arm.pose.bones: p.matrix_basis.identity()
P={}
rest=[p.matrix_basis.copy() for p in arm.pose.bones]; hip=bones.index("CC_Base_Hip"); K=15; M=[]
for u in np.linspace(0,1,K):
    for p,a,b in zip(arm.pose.bones,rest,sit): p.matrix_basis=a.lerp(b,u)
    m=grab(); H=m[hip]; M.append(np.einsum("ij,bjk->bik",np.linalg.inv(H),m))   # everything as seen from the hips
M=np.array(M); g_dir=np.linalg.inv(Ms[hip])[:3,:3]@np.array([0,0,-1.]); print("SO gravity from the hips",g_dir.round(2))
me=body.data; R=np.empty(len(me.vertices)*3); (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get("co",R); W0=np.array(body.matrix_world); R=R.reshape(-1,3)@W0[:3,:3].T+W0[:3,3]
skin=lambda W,X,m:np.einsum("ij,jkl,il->ik",W,m[:,:3],np.c_[X,np.ones(len(X))],optimize=True)
arm_=np.array([any(k in b for k in("Upperarm","Forearm","Hand","Thumb","Index","Mid","Ring","Pinky","Clavicle","Elbow","Head","Neck","Jaw","Eye")) and "Toe" not in b for b in bones]); bt=BT[(BW[:,arm_].sum(1)<.3)[BT].all(1)]; BX=np.array([skin(BW,R,m) for m in M])
sm_=sk.data; n=len(sm_.vertices); S=np.empty(n*3); sm_.vertices.foreach_get("co",S); S=S.reshape(-1,3); SW=np.zeros((n,len(bones))); nm=[g.name for g in sk.vertex_groups]
for v in sm_.vertices:
    for g in v.groups: SW[v.index,bones.index(nm[g.group])]=g.weight
SW/=SW.sum(1)[:,None]; SX=np.array([skin(SW,S,m) for m in M])
sm_.calc_loop_triangles(); T=np.array([t.vertices[:] for t in sm_.loop_triangles]); G=Garment(); G.X=SX[0].copy(); G.v=np.zeros_like(G.X)
E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); op=np.r_[T[:,2],T[:,0],T[:,1]]; key=E[:,0]*n+E[:,1]; od=np.argsort(key,kind="stable"); k=key[od]; first=np.where(np.r_[True,k[1:]!=k[:-1]])[0]; cnt=np.diff(np.r_[first,len(k)]); X0=S
G.E=E[od[first]]; G.L=np.linalg.norm(X0[G.E[:,0]]-X0[G.E[:,1]],axis=1); p=first[cnt==2]; G.B=np.c_[op[od[p]],op[od[p+1]]]; G.B=G.B[G.B[:,0]!=G.B[:,1]]; G.BL=np.linalg.norm(X0[G.B[:,0]]-X0[G.B[:,1]],axis=1); G.col=[G.color(G.E),G.color(G.B)]
pin=np.where(S[:,2]>1.128)[0]; print("SO verts",n,"pinned",len(pin),flush=True)
TOT=70; END=60
def at(A,s): u=min(max(s/TOT,0),1)*(K-1); i=min(int(u),K-2); return A[i]+(A[i+1]-A[i])*(u-i)
fin=BX[-1]; low=fin[(np.abs(fin[:,0])<.2)&(BW[:,arm_].sum(1)<.3)&(((fin-BX[-1][:].mean(0))@g_dir)>-9)]; up=-g_dir; th=[i for i,b in enumerate(bones) if "Thigh" in b or b in("CC_Base_Hip","CC_Base_Pelvis")]; seat=(fin[BW[:,th].sum(1)>.7]@up).min()-.010; print("SO seat",seat.round(3))
def wall(s,X): return near(wall_of(at(BX,s),bt),X)
class St: s=0
def extra(f,Yy):
    s=St.b+f; Yy[pin]=at(SX,s)[pin]
    if s>TOT*.8: h=Yy@up; w=np.where(h<seat)[0]; Yy[w]+=up*np.minimum(seat-h[w],.003)[:,None]
import types
def drape(steps,**k): St.b=St.s; G.drape(steps,lambda f,X:wall(St.b+f,X),extra=extra,**k); St.s+=steps
_g=9.8
# gravity along the hips' down: turn the world so that the solver's z is up
z=up/np.linalg.norm(up); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); Q=np.array([x,y,z]); BX=BX@Q.T; SX=SX@Q.T; G.X=G.X@Q.T; up=np.array([0,0,1.]); M_=M
drape(TOT,kt=1,kc=.6,kb=.10,it=3,sub=6,mu=.12,th=.0065,every=1,damp=.94,log=35,name="etek")
drape(END,kt=1,kc=.6,kb=.12,it=3,sub=7,mu=.25,th=.0065,every=2,damp=.88,log=30,name="etek")
F=G.X@Q; Ms_=np.einsum("ij,jkl->ikl",SW,M[-1]); A=np.linalg.solve(Ms_,np.c_[F,np.ones(n)][...,None])[:,:3,0]
# the shape is smoothed a little over the mesh, as an offset
if not sm_.shape_keys: sk.shape_key_add(name="Basis",from_mix=False)
kb=sm_.shape_keys.key_blocks.get("Etek_otur") or sk.shape_key_add(name="Etek_otur",from_mix=False); kb.data.foreach_set("co",A.astype(np.float32).ravel()); kb.value=0
for p in arm.pose.bones: p.matrix_basis.identity()
arm.animation_data.action=act; bpy.ops.wm.save_mainfile(); print("SO done",round(time.time()-t0,1),"max offset",np.abs(A-S).max().round(3))
