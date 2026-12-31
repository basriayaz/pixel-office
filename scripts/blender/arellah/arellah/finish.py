# collar, thickness, and the bones
b=bmesh.new(); b.from_mesh(shirt.data); L=[l for l in loops(b)]; neck=max(L,key=lambda l:sum(v.co.z for v in l)/len(l)-10*(abs(sum(v.co.x for v in l)/len(l))>.05)); ns_=set(neck); b.normal_update()
for _ in range(12):
    q={v:(neck[i-1].co+v.co*2+neck[(i+1)%len(neck)].co)/4 for i,v in enumerate(neck)}
    for v,c in q.items(): v.co=c
cen=sum((v.co for v in neck),V())/len(neck); shirt.data.materials.append(mat("lastik","#858d95",.9,(900,.25),.2)); cur=neck; b.faces.index_update()
for out,up_ in ((.0022,0.),(.0024,.008),(.0010,.0145)):
    pass
prev=neck; base_={v:(v.co.copy(),V((v.co.x-cen.x,v.co.y-cen.y,0)).normalized()) for v in neck}; dl=b.verts.layers.deform.verify(); keys=[base_[v] for v in neck]; wts=[dict(v[dl]) for v in neck]
for out,up_ in ((.0024,0.),(.0018,.007),(-.0035,.0145)):
    row=[]
    for (c,d),w in zip(keys,wts):
        v=b.verts.new(c+d*(out-up_*.80)+V((0,0,up_*.62)))
        for i,x in w.items(): v[dl][i]=x
        row.append(v)
    n=len(row)
    for i in range(n): f=b.faces.new((prev[i],prev[(i+1)%n],row[(i+1)%n],row[i])); f.material_index=1; f.smooth=True
    prev=row
bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(shirt.data); b.free(); shirt.data.update()
for o in (shirt,jeans,*shoes):
    m=o.modifiers.new("Iskelet","ARMATURE"); m.object=arm
    if o in (shirt,jeans):
        m=o.modifiers.new("Yumusat","CORRECTIVE_SMOOTH"); m.iterations=8; m.factor=.5; m.use_only_smooth=False
        m=o.modifiers.new("Subsurf","SUBSURF"); m.levels=m.render_levels=1
        m=o.modifiers.new("Kalinlik","SOLIDIFY"); m.thickness=.0018; m.offset=1
arm.data.pose_position="POSE"
