"""Shared by the outfits: weights from the body, meshes in the rest pose, turned hems, materials. Run with exec inside Blender (Arellah.blend open)."""
import bpy,os,sys,time,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/")
from kumas import *
import kirisik
t0=time.time(); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; body=sc.objects["CC_Base_Body"]
B=np.load(Y+"beden.npz"); BP=B["X"][8]; BT=B["T"]; BW=B["W"]; BM=B["M"][8]; bones=[str(b) for b in B["bones"]]; wall=wall_of(BP,BT)
def bary(X,W=wall):
    b,V_,T,N=W; r=[b.find_nearest(x) for x in X.tolist()]; P=np.array([q[0][:] for q in r]); t=T[[q[2] for q in r]]; A,B_,C=V_[t[:,0]],V_[t[:,1]],V_[t[:,2]]; e,g,h=B_-A,C-A,P-A; d=lambda a,b:(a*b).sum(1); a1,a2,a3,a4,a5=d(e,e),d(e,g),d(g,g),d(h,e),d(h,g); D=a1*a3-a2*a2+1e-20; v=(a3*a4-a2*a5)/D; w=(a1*a5-a2*a4)/D; b_=np.c_[1-v-w,v,w].clip(0,1); return t,b_/b_.sum(1)[:,None]
def smooth_w(W,T,n):
    E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); deg=np.bincount(E.ravel(),minlength=len(W))[:,None]+1e-9
    for _ in range(n): A=np.zeros_like(W); np.add.at(A,E[:,0],W[E[:,1]]); np.add.at(A,E[:,1],W[E[:,0]]); W=.5*W+.5*A/deg
    return W
def body_weights(X): t,b=bary(X); return np.einsum("ij,ijk->ik",b,BW[t])
def vnorm(X,T):
    a=X[T]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); N=np.zeros_like(X)
    for k in range(3): np.add.at(N,T[:,k],f)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
class Mesh:
    def __init__(s,X,T,UV,W): s.X=X; s.T=T; s.UV=UV; s.W=W; s.N=vnorm(X,T); s.quads=[]; s.quv=[]
    def add(s,P,W,Q,UV): k=len(s.X)+0; s.X=np.vstack([s.X,P]); s.W=np.vstack([s.W,W]); s.quads+=[tuple(int(i) for i in q) for q in Q]; s.quv+=UV; return k
    def build(s,name,mat):
        W=s.W.copy(); W[W<.004]=0; o=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,o,0,1); W/=W.sum(1)[:,None]; M=np.einsum("ij,jkl->ikl",W,BM); R=np.linalg.solve(M,np.c_[s.X,np.ones(len(s.X))][...,None])[:,:3,0]
        me=bpy.data.meshes.new(name); F=[tuple(t) for t in s.T.tolist()]+s.quads; me.from_pydata(R.tolist(),[],F); uv=me.uv_layers.new(name="UVMap"); U=np.vstack([s.UV.reshape(-1,2)]+[np.array(q) for q in s.quv]) if s.quv else s.UV.reshape(-1,2); uv.data.foreach_set("uv",U.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.materials.append(mat); me.validate()
        old=sc.objects.get(name)
        if old: bpy.data.objects.remove(old)
        ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
        for j,b in enumerate(bones):
            q=np.where(W[:,j]>0)[0]
            if len(q):
                g=ob.vertex_groups.new(name=b)
                for i in q: g.add([int(i)],float(W[i,j]),"REPLACE")
        m=ob.modifiers.new("Iskelet","ARMATURE"); m.object=arm; print("GI",name,len(me.vertices),"verts",len(me.polygons),"faces",flush=True); return ob
def cloth(name,rough,sheen):
    m=bpy.data.materials.get("AR_"+name) or bpy.data.materials.new("AR_"+name); m.use_nodes=True; t=m.node_tree; [t.nodes.remove(x) for x in list(t.nodes)]; N=lambda k:t.nodes.new("ShaderNode"+k); b=N("BsdfPrincipled"); o=N("OutputMaterial"); t.links.new(b.outputs[0],o.inputs[0])
    def img(k,cs): i=N("TexImage"); i.image=bpy.data.images.load(Y+"%s_%s.png"%(name,k),check_existing=True); i.image.name="%s_%s"%(name,k); i.image.colorspace_settings.name=cs; return i.outputs[0]
    t.links.new(img("renk","sRGB"),b.inputs["Base Color"]); n=N("NormalMap"); t.links.new(img("normal","Non-Color"),n.inputs["Color"]); t.links.new(n.outputs[0],b.inputs["Normal"]); b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=.25; b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=.45; return m
def chain(E):
    nb={}; [ (nb.setdefault(a,[]).append(b),nb.setdefault(b,[]).append(a)) for a,b in E]; seen=set(); L=[]
    for s in nb:
        if s in seen: continue
        l=[s]; seen.add(s)
        while True:
            q=[x for x in nb[l[-1]] if x not in seen]
            if not q: break
            l.append(q[0]); seen.add(q[0])
        L.append(l)
    return L
def rims(T,n):
    S=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); k,c=np.unique(S[:,0]*n+S[:,1],return_counts=True); return chain([(int(i//n),int(i%n)) for i in k[c==1]])
def cyc(v,n):
    for _ in range(n): v=.25*np.roll(v,1,0)+.5*v+.25*np.roll(v,-1,0)
    return v
def turned(m,l,uvc,deep,thick,inward):
    """the cloth folded over at an opening: an edge with thickness and a strip inside"""
    l=np.array(l); n=len(l); P=m.X[l]; N=cyc(m.N[l],3); N/=np.linalg.norm(N,axis=1)[:,None]; r=[P+N*thick*.3+inward*-.0004,P-N*thick*.8+inward*.0004,P-N*thick*1.4+inward*deep]; k=[l]+[m.add(q,m.W[l],[],[])+np.arange(n) for q in r]
    fl=np.sum(np.cross(P,np.roll(P,-1,0)),0)
    for a,b,v in((k[0],k[2],0),(k[2],k[3],1)):
        for i in range(n): j=(i+1)%n; m.quads.append((int(a[i]),int(a[j]),int(b[j]),int(b[i]))); m.quv.append([(uvc[0]+uvc[2]*i/n,uvc[1]),(uvc[0]+uvc[2]*(i+1)/n,uvc[1]),(uvc[0]+uvc[2]*(i+1)/n,uvc[1]+.004),(uvc[0]+uvc[2]*i/n,uvc[1]+.004)])
def load(n):
    Z=np.load(Y+n+".npz"); k=int(Z["n1"]); X,T,C,TP=Z["X"][:k],Z["T1"].copy(),Z["C1"].copy(),Z["TP1"]; a=X[T]; f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); b,V_,_,_=wall
    for i in range(TP.max()+1):   # every panel faces out
        m=np.where(TP==i)[0]; o=np.mean([f[j]@(a[j].mean(0)-np.array(b.find_nearest(a[j].mean(0))[0])) >0 for j in m[::23]])
        if o<.5: T[m]=T[m][:,::-1]; C[m]=C[m][:,::-1]
        print("GI",n,Z["names"][i],"faced out",round(float(o),2))
    return Z,X,T,C,TP
