# Arellah.blend -> arellah.glb for the browser: lighter clothes with their detail baked to textures, cut-out hair, five clips.
# blender -b ~/Documents/Arellah/Arellah.blend --factory-startup -P export.py
import bpy, bmesh, os, time, numpy as np
t0=time.time(); OUT=os.path.expanduser("~/Documents/Arellah/tarayici/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; vl=sc.view_layers[0]; arm=sc.objects["Armature"]
KEEP=["V_Open","V_Explosive","V_Dental_Lip","V_Tight_O","V_Wide","V_Affricate","Brow_Raise_Inner_L","Brow_Raise_Inner_R","Brow_Raise_Outer_L","Brow_Raise_Outer_R","Brow_Drop_L","Brow_Drop_R","Eye_Blink_L","Eye_Blink_R","Eye_Squint_L","Eye_Squint_R","Mouth_Smile_L","Mouth_Smile_R","Jaw_Open","V_Tight","V_Lip_Open","V_Tongue_up","V_Tongue_Raise","Mouth_Shrug_Lower"]+[n+s for n in("Brow_Compress","Eye_Wide","Nose_Sneer","Cheek_Raise","Cheek_Puff","Mouth_Frown","Mouth_Stretch","Mouth_Press","Mouth_Dimple","Mouth_Up_Upper","Mouth_Down_Lower") for s in("_L","_R")]
for o in list(bpy.data.objects):
    if o.name not in sc.objects or o.hide_render or o.type not in("MESH","ARMATURE") or (o.type=="MESH" and not len(o.data.vertices)): bpy.data.objects.remove(o)
def active(o,also=()):
    for x in sc.objects: x.select_set(False)
    for x in (*also,o): x.select_set(True)
    vl.objects.active=o
def say(*a): print("EXP",round(time.time()-t0,1),*a,flush=True)
arm.data.pose_position="REST"; vl.update()
# ---- clothes: a light copy, detail baked from the full one
sc.render.engine="CYCLES"; sc.cycles.samples=6; sc.cycles.use_denoising=False; bk=sc.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=.006; bk.max_ray_distance=.014; bk.margin=12; bk.use_pass_direct=False; bk.use_pass_indirect=False; bk.use_pass_color=True
def light(name,parts,tris,size,rough):
    hi=[sc.objects["AR_giysi_"+p] for p in parts]; lo=hi[0].copy(); lo.data=hi[0].data.copy(); lo.name=lo.data.name="W_"+name; sc.collection.objects.link(lo); lo.modifiers.clear(); active(lo)
    m=lo.modifiers.new("d","DECIMATE"); m.ratio=min(1,tris/sum(len(p.vertices)-2 for p in lo.data.polygons)); bpy.ops.object.modifier_apply(modifier="d")
    while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
    for a in ("tasarim","kivrim","dikis","solma"):
        if lo.data.attributes.get(a): lo.data.attributes.remove(lo.data.attributes[a])
    lo.data.uv_layers.new(name="UV"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.004); bpy.ops.object.mode_set(mode="OBJECT")
    mt=bpy.data.materials.new("W_"+name); mt.use_nodes=True; t=mt.node_tree; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=rough; lo.data.materials.clear(); lo.data.materials.append(mt); lo.data.polygons.foreach_set("material_index",[0]*len(lo.data.polygons)); lo.data.polygons.foreach_set("use_smooth",[True]*len(lo.data.polygons))
    im={}
    for k in("renk","normal"):
        i=bpy.data.images.new("%s_%s"%(name,k),size,size,alpha=False); n=t.nodes.new("ShaderNodeTexImage"); n.image=i; im[k]=n
        if k=="normal": i.colorspace_settings.name="Non-Color"
    for k,ty in(("renk","DIFFUSE"),("normal","NORMAL")):
        t.nodes.active=im[k]; active(lo,hi); bpy.ops.object.bake(type=ty)
    t.links.new(im["renk"].outputs[0],b.inputs["Base Color"]); nm=t.nodes.new("ShaderNodeNormalMap"); t.links.new(im["normal"].outputs[0],nm.inputs["Color"]); t.links.new(nm.outputs[0],b.inputs["Normal"])
    mo=lo.modifiers.new("Iskelet","ARMATURE"); mo.object=arm; say(name,"tris",len(lo.data.loop_triangles) or len(lo.data.polygons)); return hi
gone=light("kot",["Kot","Dikis_kot","Kopru","Dikis_kopru","Dugme"],9000,2048,.88)+light("tisort",["Tisort","Dikis_tisort"],9000,2048,.93)
for o in gone: bpy.data.objects.remove(o)
for s in "LR":
    for p,r in(("Ayakkabi",.3),("Taban",1)):
        o=sc.objects["AR_giysi_%s_%s"%(p,s)]; active(o)
        for m in list(o.modifiers):
            if m.type!="ARMATURE": o.modifiers.remove(m)
        if r<1: m=o.modifiers.new("d","DECIMATE"); m.ratio=r; bpy.ops.object.modifier_move_to_index(modifier="d",index=0); bpy.ops.object.modifier_apply(modifier="d")
# ---- body: hidden skin removed, only the face shapes that are used
def keys(o,keep):
    if not o.data.shape_keys: return
    for k in list(o.data.shape_keys.key_blocks)[1:]:
        if k.name not in keep: o.shape_key_remove(k)
        else: k.value=0
    if len(o.data.shape_keys.key_blocks)==1: o.shape_key_clear()
body=sc.objects["CC_Base_Body"]; g=body.vertex_groups["giysi_altinda"].index; hid={v.index for v in body.data.vertices if any(x.group==g and x.weight>.5 for x in v.groups)}; body.modifiers.remove(body.modifiers["Giysi_maske"])
keys(body,KEEP); bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in hid],context="VERTS"); bm.to_mesh(body.data); bm.free(); say("body",len(body.data.vertices),"keys",len(body.data.shape_keys.key_blocks))
for o in sc.objects:
    if o.type=="MESH" and o is not body: keys(o,[k for k in KEEP if o.name in("Female_Angled","CC_Base_Tongue")])
# ---- textures
def px(i): a=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],4)
def half(a,n):
    while a.shape[0]>n: a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    return a
done={}
for m in {m for o in sc.objects if o.type=="MESH" for m in o.data.materials if m}:
    t=m.node_tree; b=next((n for n in t.nodes if n.type=="BSDF_PRINCIPLED"),None)
    if not b: continue
    A=b.inputs["Alpha"]; C=b.inputs["Base Color"]; S=b.inputs["Specular IOR Level"]
    if S.links: t.links.remove(S.links[0])
    if m.name.startswith(("Std_Cornea",)):
        if A.links: t.links.remove(A.links[0])
        A.default_value=1
    if A.links and C.links and C.links[0].from_node.type=="TEX_IMAGE":
        ci,an,sk=C.links[0].from_node.image,A.links[0].from_node.image,A.links[0].from_socket.name; key=(ci.name,an.name)
        if key not in done:
            c,a=half(px(ci),1024),half(px(an),1024); n=max(c.shape[0],a.shape[0]); c,a=[np.repeat(np.repeat(q,n//q.shape[0],0),n//q.shape[1],1) for q in(c,a)]; r=c.copy(); r[:,:,3]=a[:,:,3] if sk=="Alpha" else a[:,:,0]
            i=bpy.data.images.new("K_"+m.name,n,n,alpha=True); i.alpha_mode="CHANNEL_PACKED"; i.pixels.foreach_set(r.astype(np.float32).ravel()); i.update(); i.pack(); done[key]=i
        n=C.links[0].from_node; n.image=done[key]; t.links.remove(A.links[0]); t.links.new(n.outputs["Alpha"],A)
for i in bpy.data.images:
    if i.name.startswith("Std_") and i.size[0]>1024: i.scale(1024,1024)
say("textures")
# ---- clips: one NLA track each, all from frame 1
arm.data.pose_position="POSE"; ad=arm.animation_data; ad.action=None
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
for n in("yuruyus","bekleme","konusma","oturma","yazma"): t=ad.nla_tracks.new(); t.name=n; a=bpy.data.actions["AR_"+n]; s=t.strips.new(n,1,a); t.mute=False
for p in arm.pose.bones: p.location=(0,0,0); p.rotation_quaternion=(1,0,0,0)
sc.frame_start=1; sc.frame_end=495; sc.render.fps=30; sc.render.engine="BLENDER_EEVEE"
for o in sc.objects: o.select_set(True)
T=sum(len(p.vertices)-2 for o in sc.objects if o.type=="MESH" for p in o.data.polygons); say("total tris",T)
bpy.ops.export_scene.gltf(filepath=OUT+"arellah.glb",use_active_scene=True,export_format="GLB",export_image_format="WEBP",export_image_quality=88,export_animation_mode="NLA_TRACKS",export_morph=True,export_morph_normal=False,export_morph_animation=False,export_skins=True,export_influence_nb=4,export_yup=True,export_apply=False,export_optimize_animation_size=True,export_attributes=False,export_def_bones=False)
say("done",round(os.path.getsize(OUT+"arellah.glb")/1e6,1),"MB")
