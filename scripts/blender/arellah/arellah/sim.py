import bpy, bmesh, numpy as np
sc=bpy.data.scenes["Arellah"]
def collider(name,parts):
    b=bmesh.new()
    for x in parts:
        if isinstance(x,bmesh.types.BMesh): me=bpy.data.meshes.new("t"); x.to_mesh(me); x.free(); b.from_mesh(me); bpy.data.meshes.remove(me)
        else: b.from_mesh(x)
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); m=o.modifiers.new("c","COLLISION"); o.collision.thickness_outer=.002; o.collision.cloth_friction=12; o.hide_render=True; return o
def drape(o,col,frames,pin=None,**k):
    c=o.modifiers.new("Kumas","CLOTH"); t=c.settings; t.quality=8; t.mass=.2; t.tension_stiffness=t.compression_stiffness=20; t.shear_stiffness=8; t.bending_stiffness=k.get("bend",.15); t.tension_damping=t.compression_damping=10; t.air_damping=2
    q=c.collision_settings; q.collision_quality=4; q.distance_min=.0025; q.use_self_collision=False
    if pin: g=o.vertex_groups.new(name="_pin"); g.add([v.index for v in o.data.vertices if pin(v.co)],1,"REPLACE"); t.vertex_group_mass="_pin"
    c.point_cache.frame_start=1; c.point_cache.frame_end=frames; sc.frame_start=1; sc.frame_end=max(frames,2)
    before=np.array([v.co[:] for v in o.data.vertices])
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh(); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); ev.to_mesh_clear(); o.modifiers.remove(c)
    if pin: o.vertex_groups.remove(o.vertex_groups["_pin"])
    o.data.vertices.foreach_set("co",P); o.data.update(); sc.frame_set(1); bpy.data.objects.remove(col,do_unlink=True); d=np.linalg.norm(P.reshape(-1,3)-before,axis=1); return [round(float(d.mean()),4),round(float(d.max()),4)]
