import os; HERE=__import__("os").path.expanduser("~/Desktop/pixel-office/scripts/blender/arellah/terzi"); exec(open(HERE+"/ortak_giysi.py").read()); exec(open(HERE+"/topuk.py").read())
def plain(n,c,r):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; return m
w=heel_body(); s=Shoe(w); s.shell(); s.sole(); s.heel(); o=s.build("AR_dene",plain("d",(.02,.02,.022),.2))
for x in list(sc.objects):
    if x.name.startswith("AR_giysi_"): bpy.data.objects.remove(x)
i=3; k_=bpy.data.materials["Std_Skin_Arm"].copy(); body.data.materials[i]=k_
for x in k_.node_tree.nodes:
    if x.type=="TEX_IMAGE" and x.image: x.image=bpy.data.images[x.image.name.replace("Arm","Leg")]
mm=next(x for x in body.modifiers if x.type=="MASK"); vg=body.vertex_groups[mm.vertex_group]; hide=((BP[:,1]<-.066)&(BP[:,2]<.0))|((BP[:,2]<np.array([zsole(y) for y in BP[:,1]])+.012)&(BP[:,2]<.03))|(BP[:,2]>.8); ids=np.arange(len(BP)); vg.remove(ids.tolist()); vg.add(ids[hide if mm.invert_vertex_group else ~hide].tolist(),1,"REPLACE")
bpy.ops.wm.save_as_mainfile(filepath=Y+"topuk.blend",copy=True); print("GI ok",FLOOR)
