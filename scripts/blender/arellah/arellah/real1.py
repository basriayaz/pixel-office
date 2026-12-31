import bpy, sys, time, numpy as np
S=(__import__("os").path.expanduser("~/Documents/Arellah/yapim/")+"arellah/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc
P={}; exec(open(S+"pose.py").read(),P); P["reset"]()
src=open(S+"dress.py").read()
def r(a,b,n=1):
    global src
    assert src.count(a)==n,(src.count(a),a); src=src.replace(a,b)
r("even(b,6)","even(b,14)",2)
r("(0,0,.080),(0,0,-1)","(0,0,.068),(0,0,-1)"); r("[.041,.050,.0,.0]","[.050,.055,.066,.0]"); r("k=1-ss(p.z,.80,.885)","k=1-ss(p.z,.78,.87)")
r("v.co.x-0" if False else "Rt[j+1]-.0030","Rt[j+1]-.0024"); r("a+d*.50","a+d*.56"); r("t<.40)","t<.44)")
ns={"__name__":"d"}; exec(compile(src,"dress.py","exec"),ns); exec(compile(open(S+"sim.py").read(),"sim.py","exec"),ns)
V=ns["V"]; shirt,jeans,shoes,make,base=[ns[k] for k in("shirt","jeans","shoes","make","base")]; bmesh=ns["bmesh"]; arm=ns["arm"]; NM=ns["NM"]
# collar band sewn on before it is draped
b=bmesh.new(); b.from_mesh(shirt.data); L=ns["loops"](b); neck=max(L,key=lambda l:sum(v.co.z for v in l)/len(l)-10*(abs(sum(v.co.x for v in l)/len(l))>.05))
for _ in range(25):
    q={v:(neck[i-1].co+v.co*2+neck[(i+1)%len(neck)].co)/4 for i,v in enumerate(neck)}
    for v,c in q.items(): v.co=c
cen=sum((v.co for v in neck),V())/len(neck); dl=b.verts.layers.deform.verify(); wt=[dict(v[dl]) for v in neck]; prev=neck; base_c=[v.co.copy() for v in neck]; n=len(neck)
for k in range(1,4):
    row=[]
    for i,c in enumerate(base_c):
        d=(cen-c); d.z=0; d.normalize(); v=b.verts.new(c+d*(.0048*k)+V((0,0,(.0029*k))))
        for g,x in wt[i].items(): v[dl][g]=x
        row.append(v)
    for i in range(n): f=b.faces.new((prev[i],prev[(i+1)%n],row[(i+1)%n],row[i])); f.material_index=1; f.smooth=True
    prev=row
bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(shirt.data); b.free(); shirt.data.materials.append(ns["mat"]("lastik","#858d95",.9))
DS={o.name:np.array([v.co[:] for v in o.data.vertices]) for o in (shirt,jeans)}
sc.frame_start=1; sc.frame_end=200
def posed_collider(name,parts,rig):
    o=ns["collider"](name,parts)
    if rig:
        [o.vertex_groups.new(name=x) for x in NM]; m=o.modifiers.new("a","ARMATURE"); m.object=arm; o.modifiers.move(1,0)
    o.collision.thickness_outer=.0015; o.collision.thickness_inner=.006; return o
def cloth(o,col,frames,grow,bend,tight=None,pin=None,mass=.2,tens=25,step=None):
    c=o.modifiers.new("Kumas","CLOTH"); t=c.settings; t.quality=6; t.mass=mass; t.tension_stiffness=t.compression_stiffness=tens; t.shear_stiffness=tens*.4; t.bending_stiffness=bend; t.tension_damping=t.compression_damping=8; t.shear_damping=8; t.bending_damping=.5; t.air_damping=2.5
    q=c.collision_settings; q.collision_quality=2; q.distance_min=.0022; q.friction=8; q.use_self_collision=False; q.self_distance_min=.002; q.self_friction=5
    t.shrink_min=-grow; t.shrink_max=.05
    if tight: g=o.vertex_groups.new(name="_dar"); [g.add([v.index],w,"REPLACE") for v in o.data.vertices for w in (tight(v),) if w>0]; t.vertex_group_shrink="_dar"
    if pin: g=o.vertex_groups.new(name="_pin"); g.add([v.index for v in o.data.vertices if pin(v.co)],1,"REPLACE"); t.vertex_group_mass="_pin"
    c.point_cache.frame_start=1; c.point_cache.frame_end=frames
    for f in range(1,frames+1):
        if step: step(f)
        sc.frame_set(f)
        if f%10==0: print(o.name,f,round(time.time()-t0,1),flush=True)
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh(); X=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",X); ev.to_mesh_clear(); o.modifiers.remove(c)
    for g in ("_dar","_pin"):
        if o.vertex_groups.get(g): o.vertex_groups.remove(o.vertex_groups[g])
    bpy.data.objects.remove(col,do_unlink=True); sc.frame_set(1); return X.reshape(-1,3)
# the arms come down while the cloth hangs: keyed pose
arm.data.pose_position="POSE"; P["reset"](); K=[(p,p.matrix_basis.copy()) for p in arm.pose.bones]
def key(f):
    for p in arm.pose.bones: p.keyframe_insert("location",frame=f); p.rotation_mode="QUATERNION"; p.keyframe_insert("rotation_quaternion",frame=f)
for p in arm.pose.bones: p.rotation_mode="QUATERNION"
key(1); key(4); P["relaxed"](); key(40)
sc.frame_set(1); t0=time.time(); print("verts",len(shirt.data.vertices),len(jeans.data.vertices),flush=True)
foot=[o.data for o in shoes if "Ayakkabi" in o.name]
J=cloth(jeans,posed_collider("c1",[base()]+foot,False),45,.014,2.5,tight=lambda v:.22*min(1,max(0,(v.co.z-.80)/.12)),pin=lambda c:c.z>1.095,mass=.4,tens=40); print("jeans",time.time()-t0,flush=True)
jeans.data.vertices.foreach_set("co",J.ravel()); jeans.data.update()
# jeans as a second wall for the shirt
T=cloth(shirt,posed_collider("c2",[base(),jeans.data],True),60,.055,.06,tight=lambda v:1. if v.index>=len(shirt.data.vertices)-3*n else 0.,pin=lambda c:c.z<1.119,mass=.18,tens=18); print("shirt",time.time()-t0,flush=True)
# back to the rest pose through the bones, so that the folds are kept and the figure can still move
sc.frame_set(60); A=arm.matrix_world; Mx={b.name:np.array(A@b.matrix@b.bone.matrix_local.inverted()@A.inverted()) for b in arm.pose.bones}
def unpose(o,X):
    out=X.copy(); names=[g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        W=[(g.weight,Mx[names[g.group]]) for g in v.groups if names[g.group] in Mx and g.weight>0]; s=sum(w for w,_ in W)
        if s: M=sum(w*m for w,m in W)/s; out[v.index]=np.linalg.solve(M,np.append(X[v.index],1))[:3]
    return out
U=unpose(shirt,T)
shirt.data.vertices.foreach_set("co",U.ravel()); shirt.data.update()
def up(o,F,D): # a finer mesh of the same folds
    m=o.modifiers.new("u","SUBSURF"); m.levels=2 if len(F)<12000 else 1; m.levels=1; out=[]
    for X in (D,F):
        o.data.vertices.foreach_set("co",np.asarray(X).ravel()); o.data.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); out.append(bpy.data.meshes.new_from_object(o.evaluated_get(dg)))
    o.modifiers.clear(); o.data=out[1]; return np.array([v.co[:] for v in out[0].vertices])
R={"shirt":up(shirt,U,DS[shirt.name]),"jeans":up(jeans,J,DS[jeans.name])}; np.savez(S+"rest.npz",**R)
if arm.animation_data: arm.animation_data_clear()
P["relaxed"]()
for o in (shirt,jeans,*shoes): m=o.modifiers.new("Iskelet","ARMATURE"); m.object=arm
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=S+"stage1.blend"); print("done",time.time()-t0)
