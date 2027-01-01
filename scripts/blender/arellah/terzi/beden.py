"""The body in the poses that the clothes are draped in -> beden.npz (points per pose, triangles, weights, bone matrices)."""
import bpy,numpy as np,os
Y=os.path.expanduser("~/Documents/Arellah/yapim/"); P={}; exec(open(Y+"arellah/pose.py").read(),P); sc=P["sc"]; arm=P["arm"]; body=P["body"]; bpy.context.window_manager.windows[0].scene=sc
if arm.animation_data: arm.animation_data_clear()
arm.data.pose_position="POSE"
for m in body.modifiers: m.show_viewport=m.type=="ARMATURE"
me=body.data; mats=[m.name for m in me.materials]; me.calc_loop_triangles(); T=np.array([t.vertices[:] for t in me.loop_triangles if not mats[t.material_index].startswith(("Std_Nails","Std_Eyelash"))]); W=np.array(body.matrix_world)
def grab():
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=body.evaluated_get(dg); q=e.to_mesh(); X=np.empty(len(q.vertices)*3); q.vertices.foreach_get("co",X); e.to_mesh_clear(); A=arm.matrix_world; return X.reshape(-1,3)@W[:3,:3].T+W[:3,3],np.array([A@p.matrix@p.bone.matrix_local.inverted()@A.inverted() for p in arm.pose.bones])
P["reset"](); P["face"](); B=[p for p in arm.pose.bones]; r0=[p.matrix_basis.copy() for p in B]; P["relaxed"](); P["face"](); r1=[p.matrix_basis.copy() for p in B]; X=[];M=[]
for u in np.linspace(0,.85,9):
    for p,a,b in zip(B,r0,r1): p.matrix_basis=a.lerp(b,u)
    bpy.context.view_layer.update(); x,m=grab(); X.append(x); M.append(m)
SX=[];ST=[];k=0; dg=bpy.context.evaluated_depsgraph_get()
for n in("Ayakkabi_L","Ayakkabi_R"):
    o=sc.objects["AR_giysi_"+n]; e=o.evaluated_get(dg); q=e.to_mesh(); q.calc_loop_triangles(); SX+=[(o.matrix_world@v.co)[:] for v in q.vertices]; ST+=[[v+k for v in t.vertices] for t in q.loop_triangles]; k=len(SX); e.to_mesh_clear()
print("BE shoes",len(SX),np.array(SX).min(0).round(3),np.array(SX).max(0).round(3))
bn=[b.name for b in B]; ix={g.index:bn.index(g.name) for g in body.vertex_groups if g.name in bn}; G=np.zeros((len(me.vertices),len(bn)),np.float32)
for v in me.vertices:
    for g in v.groups:
        if g.group in ix: G[v.index,ix[g.group]]+=g.weight
G/=np.maximum(G.sum(1),1e-9)[:,None]; np.savez(Y+"terzi/beden.npz",X=np.array(X),T=T,W=G,M=np.array(M),bones=np.array(bn),SX=np.array(SX),ST=np.array(ST)); print("BE",np.array(X).shape,T.shape,G.shape)
