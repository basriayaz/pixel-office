# seams, pockets, stitches and cloth materials on the draped pieces (stage1.blend -> stage2.blend); no simulation here, so it is quick
import bpy, bmesh, math, time, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
t0=time.time(); S=(__import__("os").path.expanduser("~/Documents/Arellah/yapim/")+"arellah/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc
arm=sc.objects["Armature"]; Z=np.load(S+"rest.npz"); H=lambda n:arm.matrix_world@arm.data.bones["CC_Base_"+n].head_local
def lin(h): return tuple((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5))
class Piece:
    def __init__(s,name,key):
        s.o=sc.objects["AR_giysi_"+name]; s.me=s.o.data; n=len(s.me.vertices); s.D=Z[key]; s.F=np.empty(n*3); s.me.vertices.foreach_get("co",s.F); s.F=s.F.reshape(-1,3)
        s.me.calc_loop_triangles(); s.T=np.empty(len(s.me.loop_triangles)*3,np.int32); s.me.loop_triangles.foreach_get("vertices",s.T); s.T=s.T.reshape(-1,3); s.bvh=BVHTree.FromPolygons(s.D.tolist(),s.T.tolist()); s.norm()
        e=np.empty(len(s.me.edges)*2,np.int32); s.me.edges.foreach_get("vertices",e); s.E=e.reshape(-1,2)
    def norm(s):
        a,b,c=[s.F[s.T[:,i]] for i in range(3)]; f=np.cross(b-a,c-a); N=np.zeros_like(s.F); [np.add.at(N,s.T[:,i],f) for i in range(3)]; s.N=N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
    def near(s,p):
        q,_,i,_=s.bvh.find_nearest(V(p)); t=s.T[i]; a,b,c=s.D[t]; v0,v1,v2=b-a,c-a,np.array(q)-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; m=max(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/m; w=(d00*d21-d01*d20)/m; return t,np.array([1-v-w,v,w])
    def hit(s,o,d): return s.bvh.ray_cast(V(o),V(d))[0]
    def carry(s,p,off=0): t,w=s.near(p); n=w@s.N[t]; return w@s.F[t]+n*off,n/np.linalg.norm(n),t[int(np.argmax(w))]
    def dist(s,curves):
        pts=[p for c in curves for p in c]; k=KDTree(len(pts)); [k.insert(p,i) for i,p in enumerate(pts)]; k.balance(); return np.array([k.find(V(x))[2] for x in s.D])
    def attr(s,n,v): a=s.me.attributes.get(n) or s.me.attributes.new(n,"FLOAT","POINT"); a.data.foreach_set("value",np.asarray(v,np.float32))
    def done(s):
        s.me.vertices.foreach_set("co",s.F.ravel()); a=s.me.attributes.get("tasarim") or s.me.attributes.new("tasarim","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",s.D.astype(np.float32).ravel()); s.norm()
        L=np.zeros_like(s.F); c=np.zeros(len(s.F)); [ (np.add.at(L,s.E[:,i],s.F[s.E[:,1-i]]),np.add.at(c,s.E[:,i],1)) for i in (0,1)]; k=((s.F-L/np.maximum(c,1)[:,None])*s.N).sum(1)
        for _ in range(10): q=np.zeros_like(k); [np.add.at(q,s.E[:,i],k[s.E[:,1-i]]) for i in (0,1)]; k=(k+q/np.maximum(c,1))/2
        s.attr("kivrim",np.clip(k/2.0e-4,-1,1)); s.me.update()
def dense(P,step=.0012):
    P=[V(p) for p in P if p is not None]; out=[]
    for a,b in zip(P,P[1:]):
        if (a-b).length>.05: continue
        n=max(1,int((a-b).length/step)); out+=[a.lerp(b,i/n) for i in range(n)]
    return out+P[-1:]
def shift(piece,c,off): # a line beside a line, on the cloth
    out=[]
    for i,p in enumerate(c):
        t=(c[min(i+3,len(c)-1)]-c[max(i-3,0)]); 
        if t.length<1e-6: continue
        _,_,n,_=0,0,piece.bvh.find_nearest(p)[1],0; out.append(piece.bvh.find_nearest(p+t.normalized().cross(n)*off)[0])
    return out
def stitches(name,jobs,colr,L=.0030,gap=.0013,r=.00042,off=.0020):
    Vs=[];Fs=[];Wn=[]
    for piece,c in jobs:
        q=[piece.carry(p,off) for p in c]; X=np.array([a for a,_,_ in q]); acc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]); at=0
        while at+L<acc[-1]:
            i,j=np.searchsorted(acc,at),min(np.searchsorted(acc,at+L),len(X)-1)
            if j>i and np.linalg.norm(X[j]-X[i])<L*1.8:
                a,b=X[i],X[j]; t=(b-a)/np.linalg.norm(b-a); n=q[i][1]; sd=np.cross(t,n); k0=len(Vs)
                for u,k in ((0,.35),(.25,1),(.75,1),(1,.35)):
                    for h in range(6): g=h*math.pi/3; Vs.append(a+(b-a)*u+(sd*math.cos(g)*1.1+n*math.sin(g))*r*k); Wn.append((piece,q[i][2]))
                Fs+=[(k0+6*m+h,k0+6*m+(h+1)%6,k0+6*m+6+(h+1)%6,k0+6*m+6+h) for m in range(3) for h in range(6)]
            at+=L+gap
    old=sc.objects.get("AR_giysi_"+name)
    if old: bpy.data.objects.remove(old)
    me=bpy.data.meshes.new("AR_giysi_"+name); me.from_pydata([tuple(v) for v in Vs],[],Fs); me.polygons.foreach_set("use_smooth",[True]*len(Fs)); me.materials.append(plain("iplik_"+name,colr,.6)); return rig(me,name,Wn)
def rig(me,name,Wn):
    o=bpy.data.objects.new("AR_giysi_"+name,me); sc.collection.objects.link(o); src=jobs_piece=Wn[0][0].o; [o.vertex_groups.new(name=g.name) for g in src.vertex_groups]; by={}
    for i,(p,v) in enumerate(Wn):
        for g in p.me.vertices[int(v)].groups: by.setdefault((g.group,round(g.weight,3)),[]).append(i)
    for (g,w),l in by.items(): o.vertex_groups[g].add(l,w,"REPLACE")
    m=o.modifiers.new("Iskelet","ARMATURE"); m.object=arm; return o
# ---------- materials ----------
def new(n):
    m=bpy.data.materials.get("AR_"+n) or bpy.data.materials.new("AR_"+n); m.use_nodes=True; t=m.node_tree
    for x in [x for x in t.nodes if x.type not in("BSDF_PRINCIPLED","OUTPUT_MATERIAL")]: t.nodes.remove(x)
    return m,t,next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED")
def plain(n,c,r,metal=0): m,t,b=new(n); b.inputs["Base Color"].default_value=(*lin(c),1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=metal; return m
def weave(n,dark,light,kind):
    m,t,b=new(n); N=lambda k:t.nodes.new("ShaderNode"+k); K=t.links.new
    def at(name): a=N("Attribute"); a.attribute_name=name; return a
    def noise(sc_,det=2):
        mp=N("Mapping"); K(at("tasarim").outputs["Vector"],mp.inputs[0]); mp.inputs["Scale"].default_value=sc_; q=N("TexNoise"); q.inputs["Scale"].default_value=1; q.inputs["Detail"].default_value=det; K(mp.outputs[0],q.inputs["Vector"]); return q.outputs[0]
    def f(op,*a):
        x=N("Math"); x.operation=op
        for i,v in enumerate(a): (K(v,x.inputs[i]) if hasattr(v,"links") else setattr(x.inputs[i],"default_value",v))
        return x.outputs[0]
    if kind=="kot": warp=noise((1100,1100,42)); weft=noise((130,130,1300)); big=noise((14,14,9),4); fib=f("ADD",f("MULTIPLY",warp,.7),f("MULTIPLY",weft,.3))
    else: warp=noise((1500,1500,260)); weft=noise((320,320,1500)); big=noise((9,9,9),3); fib=f("ADD",f("MULTIPLY",warp,.6),f("MULTIPLY",weft,.4))
    ridge=at("kivrim").outputs["Fac"]; seam=at("dikis").outputs["Fac"]; wear=at("solma").outputs["Fac"]; amt=(1.0,.10,.42,.20) if kind=="kot" else (1.1,.0,.0,.0)
    k=f("ADD",f("MULTIPLY",f("SUBTRACT",fib,.5),amt[0]),.36); k=f("ADD",k,f("MULTIPLY",ridge,amt[1])); k=f("ADD",k,f("MULTIPLY",wear,amt[2])); k=f("ADD",k,f("MULTIPLY",f("MULTIPLY",seam,f("SUBTRACT",big,.38)),amt[3]*4)); k=f("ADD",k,f("MULTIPLY",f("SUBTRACT",big,.5),.22 if kind=="kot" else .12)); x=N("Clamp"); K(k,x.inputs[0])
    mx=N("Mix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(*lin(dark),1); mx.inputs[7].default_value=(*lin(light),1); K(x.outputs[0],mx.inputs[0]); K(mx.outputs[2],b.inputs["Base Color"])
    bp=N("Bump"); bp.inputs["Strength"].default_value=.55 if kind=="kot" else .35; bp.inputs["Distance"].default_value=.0006 if kind=="kot" else .0004; K(fib,bp.inputs["Height"]); K(bp.outputs[0],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=.88 if kind=="kot" else .93; b.inputs["Specular IOR Level"].default_value=.25; b.inputs["Sheen Weight"].default_value=.08 if kind=="kot" else .22; b.inputs["Sheen Roughness"].default_value=.5; return m
# ---------- jeans ----------
j=Piece("Kot","jeans"); zlo=float(j.D[:,2].min()); C0=V((0,.012,0)); s1=[]; TOP=1.0845
def ray(o,d): return j.hit(o,d)
def yc(s,z): a,b,c=H(s+"_Thigh"),H(s+"_Calf"),H(s+"_Foot"); return float(np.interp(z,[c.z,b.z,a.z],[c.y,b.y,a.y+.012]))
def leg_x(s,z): a,b,c=H(s+"_Thigh"),H(s+"_Calf"),H(s+"_Foot"); return float(np.interp(z,[c.z,b.z,a.z],[c.x,b.x,a.x]))
line=lambda a,b,n:np.linspace(a,b,n); seams={"out":[],"in":[],"pock":[],"fly":[],"yoke":[],"back":[],"band":[],"hem":[]}
for s,sg in (("L",1),("R",-1)):
    seams["out"].append(dense([ray((sg*.4,yc(s,z),z),(-sg,0,0)) for z in line(TOP,zlo+.002,160)])); seams["in"].append(dense([ray((sg*.0004,yc(s,z),z),(sg,0,0)) for z in line(.862,zlo+.002,130)]))
    pk=[(.066,1.0843),(.069,1.066),(.078,1.046),(.094,1.031),(.114,1.023),(.134,1.0195),(.150,1.019)]; c=[]
    for (x0,z0),(x1,z1) in zip(pk,pk[1:]): c+=[(x0+(x1-x0)*u,z0+(z1-z0)*u) for u in line(0,1,7)[:-1]]
    seams["pock"].append(dense([ray((sg*x,-.5,z),(0,1,0)) for x,z in c]))
    seams["yoke"].append(dense([ray((sg*x,.5,1.036+.030*(x/.15)),(0,-1,0)) for x in line(0,.146,40)]))
    P=[(.036,1.012),(.128,1.020),(.126,.925),(.080,.902),(.040,.920),(.036,1.012)]; c=[]
    for (x0,z0),(x1,z1) in zip(P,P[1:]): c+=[(x0+(x1-x0)*u,z0+(z1-z0)*u) for u in line(0,1,16)[:-1]]
    seams["back"].append(dense([ray((sg*x,.5,z),(0,-1,0)) for x,z in c+[P[0]]]))
seams["fly"]=[dense([ray((0,-.5,z),(0,1,0)) for z in line(TOP,.90,40)])]; J=[(.036,z) for z in line(TOP,1.005,20)]+[(.036*math.cos(a),1.005-.030*math.sin(a)) for a in line(0,math.pi/2,14)[1:]]; flyJ=dense([ray((x,-.5,z),(0,1,0)) for x,z in J]); seat=dense([ray((0,.5,z),(0,-1,0)) for z in line(1.036,.90,30)])
def around(z): return dense([ray((C0.x+.5*math.cos(a),C0.y+.5*math.sin(a),z),(-math.cos(a),-math.sin(a),0)) for a in line(0,2*math.pi,150)])
def hemline(s,z): c=V((leg_x(s,z),yc(s,z),z)); return dense([ray((c.x+.004*math.cos(a),c.y+.004*math.sin(a),z),(math.cos(a),math.sin(a),0)) for a in line(0,2*math.pi,60)])
allc=[c for k in("out","in","pock","fly","yoke","back") for c in seams[k]]+[seat]+[around(TOP)]; d=j.dist(allc); seam=np.exp(-(d/.0062)**2); dp=j.dist(seams["pock"]); 
j.attr("dikis",np.exp(-(d/.010)**2)); x,y,z=j.D.T; ax=abs(x)
# the patch of the back pocket and the waistband lie on top; the front pocket opens a little
from mathutils.geometry import intersect_point_tri_2d
poly=[(.036,1.012),(.128,1.020),(.126,.925),(.080,.902),(.040,.920)]
def inside(px,pz):
    c=np.zeros(len(px),bool)
    for (x0,z0),(x1,z1) in zip(poly,poly[1:]+poly[:1]): m=((z0>pz)!=(z1>pz)); c^=m&(px<(x1-x0)*(pz-z0)/((z1-z0) or 1e-9)+x0)
    return c
patch=(inside(ax,z)&(y>.02)).astype(float); j.F+=j.N*(.0007*seam+.0013*patch-.0016*np.exp(-(dp/.0028)**2))[:,None]
g=lambda v,m,w:np.exp(-((v-m)/w)**2); fr=(y<0).astype(float); lx=np.array([leg_x("L",q) for q in np.clip(z,.05,1.05)]); ce=g(ax,lx,.042); wh=fr*g(z,.985,.035)*g(ax,.085,.05)*np.clip(np.sin((z+ax*.55)*330),0,1)
j.attr("solma",np.clip(fr*ce*(.62*g(z,.78,.13)+.50*g(z,.56,.07))+(1-fr)*.45*g(z,.93,.06)*g(ax,.085,.05)+.55*wh-.15*g(ax,.0,.03),-.3,1))
kz=H("L_Calf").z; ly=np.array([yc("L",q) for q in np.clip(z,.05,1.05)]); bk=np.clip((y-ly)/.03,0,1)
j.F+=j.N*(.0013*fr*g(z,.965,.045)*g(ax,.075,.055)*np.sin((z+ax*.55)*300)+.0016*bk*g(z,kz+.005,.045)*np.sin(z*270+np.sin(ax*60)*1.3)+.0010*(1-fr)*g(z,.875,.022)*np.sin((z-ax*.35)*330))[:,None]
for s in "LR":
    so=sc.objects["AR_giysi_Ayakkabi_"+s]; sb=BVHTree.FromPolygons([v.co[:] for v in so.data.vertices],[tuple(p.vertices) for p in so.data.polygons])
    for i in np.where((j.F[:,2]<.13)&((x>0)==(s=="L")))[0]:
        q,n,_,dd=sb.find_nearest(V(j.F[i]),.03)
        if q is None: continue
        h=(V(j.F[i])-q).dot(n)
        if h<.0035: j.F[i]+=np.array(n)*(.0035-h)
j.norm(); jb=BVHTree.FromPolygons(j.F.tolist(),j.T.tolist())
for s in "LR":
    lo_=sc.objects["AR_giysi_Bagcik_"+s]; b=bmesh.new(); b.from_mesh(lo_.data); seen=set(); kill=[]
    for v in b.verts:
        if v in seen: continue
        st=[v]; isl=[]; seen.add(v)
        while st:
            u=st.pop(); isl.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w not in seen: seen.add(w); st.append(w)
        if min(jb.find_nearest(u.co)[3] for u in isl)<.007: kill+=isl
    print("lace",s,len(b.verts),len(kill)); bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(lo_.data); b.free()
j.done()
dn=weave("kot","#17233c","#8197b8","kot"); j.me.materials.clear(); j.me.materials.append(dn); j.me.polygons.foreach_set("material_index",[0]*len(j.me.polygons))
jobs=[]
for c in seams["pock"]: jobs+=[(j,shift(j,c,o)) for o in((.0035,.0100) if c[5].x>0 else (-.0035,-.0100))]
for c in seams["yoke"]+seams["in"]: jobs+=[(j,shift(j,c,o)) for o in(.0030,-.0030)]
for c in seams["back"]: jobs+=[(j,shift(j,c,o)) for o in((.0030,.0085) if c[5].x>0 else (-.0030,-.0085))]
jobs+=[(j,shift(j,seat,o)) for o in(.003,-.003)]+[(j,flyJ),(j,shift(j,flyJ,.0055)),(j,shift(j,seams["fly"][0],.002))]+[(j,around(q)) for q in(1.0875,1.1135)]+[(j,c[:int(.16/.0012)]) for c in [shift(j,c,.003) for c in seams["out"]]]+[(j,hemline(s,zlo+.013)) for s in "LR"]
stitches("Dikis_kot",jobs,"#b9803a")
Vs=[];Fs=[];Wn=[]
for x0,sd in ((.072,-1),(-.072,-1),(.098,1),(-.098,1),(0,1)):
    rows=[]
    for q in line(1.0785,1.1165,9):
        for u in(-.0052,.0052): p=ray((x0+u,.5*sd,q),(0,-sd,0)); X,n,v=j.carry(p,.0032); Vs.append(tuple(X)); Wn.append((j,v))
    k=len(Vs)-18; Fs+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(8)]
old=sc.objects.get("AR_giysi_Kopru")
if old: bpy.data.objects.remove(old)
me=bpy.data.meshes.new("AR_giysi_Kopru"); me.from_pydata(Vs,[],Fs); me.materials.append(dn); kp=rig(me,"Kopru",Wn); aa=me.attributes.new("tasarim","FLOAT_VECTOR","POINT"); aa.data.foreach_set("vector",np.array(Vs,np.float32).ravel()); aa=me.attributes.new("solma","FLOAT","POINT"); aa.data.foreach_set("value",[.16]*len(Vs))
stitches("Dikis_kopru",[(j,dense([ray((x0+u,.5*sd,q),(0,-sd,0)) for q in line(1.080,1.115,12)])) for x0,sd in ((.072,-1),(-.072,-1),(.098,1),(-.098,1),(0,1)) for u in(-.0034,.0034)],"#b9803a",off=.0047); so=kp.modifiers.new("k","SOLIDIFY"); so.thickness=.0022; so.offset=0
for o in (j.o,): 
    if "Kalinlik" not in o.modifiers: so=o.modifiers.new("Kalinlik","SOLIDIFY"); so.thickness=.0016; so.offset=1
# ---------- t-shirt ----------
t=Piece("Tisort","shirt"); nv=len(t.D); arms=[]; cuffs=[]; col_=np.zeros(nv); mi=np.empty(len(t.me.polygons),np.int32); t.me.polygons.foreach_get("material_index",mi)
for p in t.me.polygons:
    if mi[p.index]==1: col_[list(p.vertices)]=1
def ring(s,u): # around the sleeve, u along the upper arm
    a=H(s+"_Upperarm"); d=H(s+"_Forearm")-a; c=a+d*u; d.normalize(); e=d.cross(V((0,1,0))).normalized(); f=d.cross(e); return dense([t.hit(c,e*math.cos(q)+f*math.sin(q)) for q in line(0,2*math.pi,60)])
for s in "LR": arms.append(ring(s,.07)); cuffs+=[ring(s,.56-.075),ring(s,.56-.090)]
da=t.dist(arms); dc=t.dist([cuffs[0],cuffs[2]]); t.F+=t.N*(-.0011*np.exp(-(da/.0032)**2)-.0007*np.exp(-(dc/.003)**2)+.0007*col_-.0045*np.clip((1.134-t.D[:,2])/.016,0,1))[:,None]; t.attr("dikis",np.exp(-(da/.006)**2)); t.attr("solma",np.zeros(nv)); t.done()
t.me.materials.clear(); [t.me.materials.append(weave(n,a,b,"pamuk")) for n,a,b in(("pamuk","#6d757d","#b9bfc5"),("lastik","#666e76","#aab1b8"))]; t.me.polygons.foreach_set("material_index",mi)
nc=[]; # stitches just below the collar
B=[v for e in t.me.edges for v in e.vertices if col_[e.vertices[0]]!=col_[e.vertices[1]]]
stitches("Dikis_tisort",[(t,c) for c in cuffs],"#7d858d",.0026,.0012,.00032)
if "Kalinlik" not in t.o.modifiers: so=t.o.modifiers.new("Kalinlik","SOLIDIFY"); so.thickness=.0013; so.offset=1
b=bmesh.new(); b.from_mesh(t.me); b.verts.ensure_lookup_table(); low={v for v in b.verts if t.D[v.index][2]<1.128}; bmesh.ops.bisect_plane(b,geom=list(low)+[e for e in b.edges if all(v in low for v in e.verts)]+[f for f in b.faces if all(v in low for v in f.verts)],plane_co=(0,0,1.108),plane_no=(0,0,-1),clear_outer=True,dist=1e-6); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS"); b.to_mesh(t.me); b.free()
bpy.ops.wm.save_as_mainfile(filepath=S+"stage2.blend"); print("done",round(time.time()-t0,1),"stitch verts",len(sc.objects["AR_giysi_Dikis_kot"].data.vertices))
