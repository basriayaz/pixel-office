import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix, geometry
sc=bpy.data.scenes["Arellah"]; arm=sc.objects["Armature"]; body=sc.objects["CC_Base_Body"]; NM=[g.name for g in body.vertex_groups]
for o in list(sc.objects):
    if o.name.startswith("AR_giysi_"): bpy.data.objects.remove(o,do_unlink=True)
arm.data.pose_position="REST"; bpy.context.view_layer.update(); W=body.matrix_world.copy()
H=lambda n:arm.matrix_world@arm.data.bones["CC_Base_"+n].head_local
ARMG={i for i,n in enumerate(NM) if any(k in n for k in ("arm","Elbow","Hand","Finger","Thumb","Index","Mid","Ring","Pinky"))}
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
# ---------- measures ----------
co=np.array([W@v.co for v in body.data.vertices]); aw=np.array([sum(g.weight for g in v.groups if g.group in ARMG) for v in body.data.vertices])
used=np.zeros(len(co),bool)
for p in body.data.polygons:
    if not body.data.materials[p.material_index].name.startswith(("Std_Nails","Std_Eyelash")): used[list(p.vertices)]=True
NT=96; ZS=np.arange(0,1.56,.01); C0=np.array([0,.012]); TH=np.arange(NT)*2*math.pi/NT
def hull(pts,c):
    r=np.full(NT,np.nan)
    if len(pts)<8: return r
    q=[V(p) for p in pts]; h=[q[i] for i in geometry.convex_hull_2d(q)]
    for k,a in enumerate(TH):
        d=V((math.cos(a),math.sin(a)))*2
        for i in range(len(h)):
            x=geometry.intersect_line_line_2d(V(c),V(c)+d,h[i-1],h[i])
            if x: r[k]=(x-V(c)).length; break
    return r
def table(sel,cen):
    R=np.array([hull(co[sel&(abs(co[:,2]-z)<.016)][:,:2],cen(z)) for z in ZS])
    for k in range(NT):
        ok=~np.isnan(R[:,k])
        if ok.sum()>2: R[:,k]=np.interp(ZS,ZS[ok],R[ok,k])
    return R
def blur(R,n):
    for _ in range(n):
        R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4; Q=R.copy(); Q[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4; R=Q
    return R
def look(R,a,z):
    f=(a%(2*math.pi))/(2*math.pi)*NT; i=int(f)%NT; u=f-int(f); g=min(len(ZS)-1.001,max(0,z/.01)); j=int(g); v=g-j
    return ((R[j,i]*(1-u)+R[j,(i+1)%NT]*u)*(1-v)+(R[j+1,i]*(1-u)+R[j+1,(i+1)%NT]*u)*v)
trunk=table(used&(aw<.3),lambda z:C0)
def legc(s): 
    P=[H(s+"_Thigh"),H(s+"_Calf"),H(s+"_Foot")]; z=[p.z for p in P][::-1]; return lambda t:np.array([np.interp(t,z,[p.x for p in P][::-1]),np.interp(t,z,[p.y for p in P][::-1])])
LC={s:legc(s) for s in "LR"}; LT={s:table(used&(aw<.1)&((co[:,0]>0) if s=="L" else (co[:,0]<0))&(co[:,2]<.95),LC[s]) for s in "LR"}
# ---------- a piece cut out of the body's own surface, with its weights ----------
def base():
    b=bmesh.new(); b.from_mesh(body.data); mats=[m.name for m in body.data.materials]
    b.verts.layers.shape and [b.verts.layers.shape.remove(l) for l in list(b.verts.layers.shape.values())]
    bmesh.ops.delete(b,geom=[f for f in b.faces if mats[f.material_index].startswith(("Std_Nails","Std_Eyelash"))],context="FACES"); b.transform(W); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-5); return b
def cut(b,p,n,drop):
    bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=p,plane_no=n,dist=1e-5); n=V(n); bmesh.ops.delete(b,geom=[f for f in b.faces if (f.calc_center_median()-V(p)).dot(n)>0 and drop(f.calc_center_median())],context="FACES"); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS")
def biggest(b):
    seen=set(); best=[]
    for v in b.verts:
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            x=st.pop(); c.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        if len(c)>len(best): best=c
    k=set(best); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in k],context="VERTS")
def finer(b): bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=1,use_grid_fill=True,smooth=0)
def even(b,n,f=.5):
    for _ in range(n): bmesh.ops.smooth_vert(b,verts=[v for v in b.verts if not v.is_boundary],factor=f,use_axis_x=True,use_axis_y=True,use_axis_z=True)
def loops(b):
    E={e for e in b.edges if e.is_boundary}; out=[]
    while E:
        e=E.pop(); l=[e.verts[0],e.verts[1]]
        while True:
            n=next((x for x in l[-1].link_edges if x in E),None)
            if not n: break
            E.remove(n); q=n.other_vert(l[-1])
            if q is l[0]: break
            l.append(q)
        out.append(l)
    return out
def lin(h): return tuple((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5))
def mat(n,c,r,bump=None,sheen=0):
    m=bpy.data.materials.get("AR_"+n) or bpy.data.materials.new("AR_"+n); m.use_nodes=True; t=m.node_tree
    for x in [x for x in t.nodes if x.type not in("BSDF_PRINCIPLED","OUTPUT_MATERIAL")]: t.nodes.remove(x)
    b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*lin(c),1); b.inputs["Roughness"].default_value=r; b.inputs["Sheen Weight"].default_value=sheen; m.diffuse_color=(*lin(c),1)
    if bump:
        tc=t.nodes.new("ShaderNodeTexCoord"); no=t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=bump[0]; no.inputs["Detail"].default_value=4; bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump[1]; bp.inputs["Distance"].default_value=.001
        t.links.new(tc.outputs["Object"],no.inputs["Vector"]); t.links.new(no.outputs[0],bp.inputs["Height"]); t.links.new(bp.outputs[0],b.inputs["Normal"])
        if len(bump)>2:
            mx=t.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(*lin(c),1); mx.inputs[7].default_value=(*lin(bump[2]),1); t.links.new(no.outputs[0],mx.inputs[0]); t.links.new(mx.outputs[2],b.inputs["Base Color"])
    return m
def make(name,b,m,groups=True):
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new("AR_giysi_"+name); b.to_mesh(me); b.free(); me.materials.clear(); [me.materials.append(x) for x in (m if isinstance(m,list) else [m])]; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if len(me.materials)==1: me.polygons.foreach_set("material_index",[0]*len(me.polygons))
    o=bpy.data.objects.new("AR_giysi_"+name,me); sc.collection.objects.link(o)
    if groups: [o.vertex_groups.new(name=n) for n in NM]
    return o
def armof(p):
    s="L" if p.x>0 else "R"; a=H(s+"_Upperarm"); d=H(s+"_Forearm")-a; t=(p-a).dot(d)/d.length_squared; return s,a,d,t
# ---------- t-shirt ----------
HEM=1.070; NP=V((0,-.045,1.487)); NN=V((0,-.073,.130)).normalized()
Rt=trunk+.006; j0=135
for j in range(j0-1,-1,-1): Rt[j]=np.maximum(Rt[j],Rt[j+1]-.0030)
Rt=np.maximum(blur(Rt,6),trunk+np.where(ZS<1.12,.001,.005)[:,None])
b=base()
for s in "LR":
    a=H(s+"_Upperarm"); d=H(s+"_Forearm")-a; sg=1 if s=="L" else -1; cut(b,a+d*.50,d,lambda c,sg=sg:c.x*sg>.1 and c.z>1.25)
cut(b,(0,0,HEM),(0,0,-1),lambda c:True); cut(b,NP,NN,lambda c:abs(c.x)<.105); biggest(b); finer(b); b.normal_update(); L=b.verts.layers.deform.verify()
for v in b.verts:
    p=v.co.copy(); n=v.normal; w=sum(x for i,x in v[L].items() if i in ARMG); s,a,d,t=armof(p); q=p+n*.005
    k=(1-ss(p.z,1.355,1.45))*(1-ss(w,.05,.5))
    if k>0:
        an=math.atan2(p.y-C0[1],p.x-C0[0]); r=look(Rt,an,p.z); q=q.lerp(V((C0[0]+r*math.cos(an),C0[1]+r*math.sin(an),p.z)),k)
    g=ss(t,.12,.45)*ss(w,.3,.8)
    if g>0: ax=a+d*t; e=p-ax; r=max(e.length+.006,.0525); q=q.lerp(ax+e.normalized()*r,g)
    v.co=q
even(b,6)
b.normal_update(); shirt=make("Tisort",b,mat("pamuk","#8f979f",.9,(900,.25),.2))
# ---------- trousers ----------
Rp=np.maximum(blur(trunk+.0075,3),trunk+.0065)
for s in "LR":
    T=LT[s]+.0045; T=np.maximum(T,np.interp(ZS,[.06,.45,.75,.90],[.041,.050,.0,.0])[:,None]); LT[s]=np.maximum(blur(T,4),LT[s]+.003)
b=base(); cut(b,(0,0,1.118),(0,0,1),lambda c:True); cut(b,(0,0,.080),(0,0,-1),lambda c:True)
bmesh.ops.delete(b,geom=[v for v in b.verts if abs(v.co.x)>.25],context="VERTS"); biggest(b); finer(b); b.normal_update()
for v in b.verts:
    p=v.co.copy(); q=p+v.normal*.0045; s="L" if p.x>0 else "R"; k=1-ss(p.z,.80,.885)
    if k>0:
        c=LC[s](p.z); an=math.atan2(p.y-c[1],p.x-c[0]); r=look(LT[s],an,p.z); q=q.lerp(V((c[0]+r*math.cos(an),c[1]+r*math.sin(an),p.z)),k)
    k=ss(p.z,.93,.99)
    if k>0: an=math.atan2(p.y-C0[1],p.x-C0[0]); r=look(Rp,an,p.z); q=q.lerp(V((r*math.cos(an),C0[1]+r*math.sin(an),p.z)),k)
    if p.z<.88: q.x=max(q.x,.003) if s=="L" else min(q.x,-.003)
    v.co=q
even(b,6); 
jm=[mat("kot","#1c2a42",.85,(420,.35,"#334a6d")),mat("kot_kemer","#17233a",.85,(420,.35,"#26395a"))]
bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,1.084),plane_no=(0,0,1),dist=1e-5)
b.normal_update(); band=[f for f in b.faces if f.calc_center_median().z>1.084]
for f in b.faces: f.material_index=0
for f in band: f.material_index=1
for v in {v for f in band for v in f.verts}:
    if v.co.z>1.0845: v.co+=V((v.normal.x,v.normal.y,0))*.0040
jeans=make("Kot",b,jm)
k=min((v for v in jeans.data.vertices if abs(v.co.x)<.012 and v.co.z>1.092),key=lambda v:v.co.y+abs(v.co.z-1.101)); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=10,radius=.0075,matrix=Matrix.Translation((0,k.co.y-.0022,1.101))@Matrix.Diagonal((1,.35,1,1))); btn=make("Dugme",b,mat("dugme","#a9874f",.35)); btn.vertex_groups["CC_Base_Pelvis"].add(range(len(btn.data.vertices)),1,"REPLACE")
# ---------- shoes ----------
shoes=[btn]; white=mat("ayakkabi","#ece9e2",.55); sole=mat("taban","#f7f5f0",.7); lace=mat("bagcik","#7f868e",.8)
for s in "LR":
    b=base(); cut(b,(0,0,.105),(0,0,1),lambda c:True); sg=1 if s=="L" else -1; bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.x*sg<0],context="VERTS"); biggest(b); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0); b.normal_update()
    foot=[v.co.copy() for v in b.verts]
    for v in b.verts: v.co+=v.normal*.007
    o=make("tmp",b,white,False); m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.0045; m=o.modifiers.new("s","SMOOTH"); m.factor=.5; m.iterations=22
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); b=bmesh.new(); b.from_mesh(me); b.normal_update()
    for v in b.verts: v.co+=v.normal*(.0045+.004*ss(-v.co.y,.06,.14))
    cut(b,(0,0,.092),(0,0,1),lambda c:True); up=make("Ayakkabi_"+s,b,white); so=up.modifiers.new("Kalinlik","SOLIDIFY"); so.thickness=.004; so.offset=1
    pts=[V((p.x,p.y)) for p in foot if p.z<.045]; h=[pts[i] for i in geometry.convex_hull_2d(pts)]; c=sum(h,V((0,0)))/len(h); per=[(h[i]-h[i-1]).length for i in range(len(h))]; tot=sum(per); ring=[]; i=0; acc=0
    for k in range(72):
        t=tot*k/72
        while acc+per[(i+1)%len(h)]<t: i+=1; acc+=per[i%len(h)]
        A,B=h[i%len(h)],h[(i+1)%len(h)]; ring.append(A.lerp(B,(t-acc)/max(1e-9,per[(i+1)%len(h)])))
    for _ in range(3): ring=[(ring[k-1]+ring[k]*2+ring[(k+1)%72])/4 for k in range(72)]
    b=bmesh.new(); G=[]
    for z,o_ in ((-.016,.006),(-.012,.0115),(.012,.0125),(.016,.0105),(.016,.000)):
        row=[]
        for k in range(72): t=(ring[(k+1)%72]-ring[k-1]).normalized(); n=V((t.y,-t.x)); n=n if n.dot(ring[k]-c)>0 else -n; q=ring[k]+n*o_; row.append(b.verts.new((q.x,q.y,z)))
        G.append(row)
    for A,B in zip(G,G[1:]):
        for k in range(72): b.faces.new((A[k],A[(k+1)%72],B[(k+1)%72],B[k]))
    b.faces.new(G[0]); so_=make("Taban_"+s,b,sole)
    from mathutils.bvhtree import BVHTree
    T=BVHTree.FromPolygons([v.co[:] for v in up.data.vertices],[p.vertices[:] for p in up.data.polygons]); f0=H(s+"_Foot"); f1=arm.matrix_world@arm.data.bones["CC_Base_"+s+"_Foot"].tail_local; dr=(f1-f0); dr.z=0; dr.normalize(); sd=V((dr.y,-dr.x,0)); b=bmesh.new()
    for i in range(5):
        cen=f0+dr*(.058+.0125*i); prev=None; rows=[]
        for u in np.linspace(-.019,.019,11):
            hit=T.ray_cast(V((cen.x,cen.y,.3))+sd*float(u),V((0,0,-1)))
            if hit[0]: rows.append((hit[0]+hit[1]*.0052,hit[1]))
        R_=[]
        for (p,n) in rows: R_.append([b.verts.new(p+dr*.0028*math.cos(a)+n*.0016*math.sin(a)) for a in (k*math.pi/4 for k in range(8))])
        for A,B in zip(R_,R_[1:]):
            for k in range(8): b.faces.new((A[k],A[(k+1)%8],B[(k+1)%8],B[k]))
        if R_: b.faces.new(R_[0]); b.faces.new(R_[-1])
    la=make("Bagcik_"+s,b,lace)
    for o in (up,so_,la):
        g=o.vertex_groups.get("CC_Base_%s_Foot"%s) or o.vertex_groups.new(name="CC_Base_%s_Foot"%s); g.add(range(len(o.data.vertices)),1,"REPLACE"); shoes.append(o)
# ---------- skin below cloth is not drawn ----------
g=body.vertex_groups.get("giysi_altinda")
if g: body.vertex_groups.remove(g)
g=body.vertex_groups.new(name="giysi_altinda"); hid=[]
for v in body.data.vertices:
    p=V(co[v.index]); s,a,d,t=armof(p); w=aw[v.index]
    if (w>.35 and t<.40) or (w<=.35 and (p-NP).dot(NN)<-.022): hid.append(v.index)
g.add(hid,1,"REPLACE"); m=body.modifiers.get("Giysi_maske") or body.modifiers.new("Giysi_maske","MASK"); m.vertex_group=g.name; m.invert_vertex_group=True
result={"shirt":len(shirt.data.vertices),"jeans":len(jeans.data.vertices),"hidden":len(hid),"loops":0}
