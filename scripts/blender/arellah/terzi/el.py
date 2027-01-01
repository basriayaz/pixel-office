"""Hands on the lap instead of inside it: the wrists are lifted by a fixed amount through the sitting clip."""
import bpy,os,numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; body=sc.objects["CC_Base_Body"]; j=sc.objects["AR_giysi_Kot"]; act=bpy.data.actions["AR_oturma"]; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]; a,b=[int(x) for x in act.frame_range]
g={s:{v.index for v in body.data.vertices if any(x.weight>.5 and ("_%s_"%s in body.vertex_groups[x.group].name) and any(k in body.vertex_groups[x.group].name for k in("Hand","Thumb","Index","Mid","Ring","Pinky","Finger")) for x in v.groups)} for s in "LR"}
mm=next(m for m in body.modifiers if m.type=="MASK"); mm.show_viewport=False
def depth(f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); e=j.evaluated_get(dg); q=e.to_mesh(); t=BVHTree.FromPolygons([j.matrix_world@v.co for v in q.vertices],[p.vertices[:] for p in q.polygons]); e.to_mesh_clear(); e=body.evaluated_get(dg); q=e.to_mesh(); r=[]
    for s in "LR":
        m=0
        for i in g[s]:
            p=body.matrix_world@q.vertices[i].co; h=t.ray_cast(p+V((0,0,.25)),V((0,0,-1)))[0]
            if h and 0<h.z-p.z<.13: m=max(m,h.z-p.z)
        r.append(m)
    e.to_mesh_clear(); return r
F=np.linspace(a,b,9).astype(int); D=np.array([depth(int(f)) for f in F]); print("EL verts",[len(g[s]) for s in "LR"],"depth mm",(D*1000).round().tolist(),flush=True); lift=np.minimum(D.max(0)+.003,.14)
AM=arm.matrix_world.copy(); AI=AM.inverted(); err=0; last={}
for p in arm.pose.bones: p.rotation_mode=p.rotation_mode
for f in range(a,b+1):
    sc.frame_set(f)
    for k,s in enumerate("LR"):
        U,Fo,H=[arm.pose.bones["CC_Base_%s_%s"%(s,x)] for x in("Upperarm","Forearm","Hand")]; mu,mf,mh=[AM@p.matrix for p in(U,Fo,H)]; S_,E_,W_=mu.translation.copy(),mf.translation.copy(),mh.translation.copy(); T=W_+V((0,0,lift[k])); l1,l2=(E_-S_).length,(W_-E_).length; d=T-S_; L=min(d.length,(l1+l2)*.999); d.normalize()
        x=(l1*l1-l2*l2+L*L)/(2*L); h=max(l1*l1-x*x,0)**.5; pole=(E_-S_)-d*(E_-S_).dot(d); pole.normalize(); N=S_+d*x+pole*h
        def turn(m,o,v0,v1,to): q=v0.rotation_difference(v1).to_matrix().to_4x4(); r=q@Matrix.Translation(-o)@m; return Matrix.Translation(to)@r
        for p,m in((U,turn(mu,S_,E_-S_,N-S_,S_)),(Fo,turn(mf,E_,W_-E_,T-N,N)),(H,Matrix.Translation(T-W_)@mh)):
            p.matrix=AI@m; bpy.context.view_layer.update(); q=p.rotation_quaternion.copy(); n=p.name
            if n in last and q.dot(last[n])<0: p.rotation_quaternion=-q
            last[n]=p.rotation_quaternion.copy(); p.keyframe_insert("rotation_quaternion",frame=f)
        err=max(err,((AM@H.matrix).translation-T).length)
print("EL wrist error mm",round(err*1000,2))
D=np.array([depth(int(f)) for f in F]); print("EL after mm",(D*1000).round().tolist()); mm.show_viewport=True; bpy.ops.wm.save_mainfile()
