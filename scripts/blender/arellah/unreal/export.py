# giydir.blend (Arellah in the sewn clothes) -> FBX and PNG for Unreal (~/Documents/Arellah/unreal/aktarim): the tailor's clothes, full-size textures, five clips.
# blender -b ~/Documents/Arellah/yapim/terzi/giydir.blend --factory-startup -P export.py
import bpy, bmesh, os, shutil, sys, time, numpy as np
KOMBIN="kombin" in sys.argv; HAREKET="hareket" in sys.argv; TENIS="tenis" in sys.argv or KOMBIN   # second outfit: blender -b .../yapim/terzi/tenis.blend ... -- tenis; only the mesh and its new pictures
t0=time.time(); OUT=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); os.makedirs(OUT+"doku",exist_ok=True); sc=bpy.data.scenes["Arellah"]; AD="Plaza_%02d"%sc["kombin"] if KOMBIN else "Tenis"; bpy.context.window_manager.windows[0].scene=sc; vl=sc.view_layers[0]; arm=sc.objects["Armature"]
KEEP=["V_Open","V_Explosive","V_Dental_Lip","V_Tight_O","V_Wide","V_Affricate","Brow_Raise_Inner_L","Brow_Raise_Inner_R","Brow_Raise_Outer_L","Brow_Raise_Outer_R","Brow_Drop_L","Brow_Drop_R","Eye_Blink_L","Eye_Blink_R","Eye_Squint_L","Eye_Squint_R","Mouth_Smile_L","Mouth_Smile_R","Jaw_Open","V_Tight","V_Lip_Open","V_Tongue_up","V_Tongue_Raise","Mouth_Shrug_Lower"]+[n+s for n in("Brow_Compress","Eye_Wide","Nose_Sneer","Cheek_Raise","Cheek_Puff","Mouth_Frown","Mouth_Stretch","Mouth_Press","Mouth_Dimple","Mouth_Up_Upper","Mouth_Down_Lower") for s in("_L","_R")]
for o in list(bpy.data.objects):
    if o.name not in sc.objects or o.hide_render or o.type not in("MESH","ARMATURE") or (o.type=="MESH" and not len(o.data.vertices)): bpy.data.objects.remove(o)
def active(o,also=()):
    for x in sc.objects: x.select_set(False)
    for x in (*also,o): x.select_set(True)
    vl.objects.active=o
def say(*a): print("EXP",round(time.time()-t0,1),*a,flush=True)
arm.data.pose_position="REST"; vl.update()
# ---- clothes: sewn on real patterns (terzi/), the pictures are painted on the pattern, nothing to bake
for o in [o for o in sc.objects if TENIS and o.name.startswith(("AR_tenis_","AR_d_"))]:
    for m in o.data.materials:
        if not m.name.startswith("W_"): m.name="W_"+m.name[3:]
    say(o.name,"tris",sum(len(f.vertices)-2 for f in o.data.polygons))
for n,p in(() if TENIS else (("kot","Kot"),("tisort","Tisort"))):
    o=sc.objects["AR_giysi_"+p]; m=o.data.materials[0]; m.name="W_"+n; o.name="W_"+n; say(n,"tris",sum(len(f.vertices)-2 for f in o.data.polygons))
for s in "" if TENIS else "LR":
    for p,r in(("Ayakkabi",.3),("Taban",1)):
        o=sc.objects["AR_giysi_%s_%s"%(p,s)]; active(o)
        for m in list(o.modifiers):
            if m.type!="ARMATURE": o.modifiers.remove(m)
        if r<1: m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,r*2); bpy.ops.object.modifier_move_to_index(modifier="d",index=0); bpy.ops.object.modifier_apply(modifier="d")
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
    if o.type=="MESH" and o is not body: keys(o,["Etek_otur","Otur"] if o.name.startswith(("AR_tenis_","AR_d_")) else [k for k in KEEP if o.name in("Female_Angled","CC_Base_Tongue")])
# ---- textures: every picture the materials use, as it is
import json
info={}
for m in {m for o in sc.objects if o.type=="MESH" for m in o.data.materials if m}:
    t=m.node_tree; b=next((n for n in t.nodes if n.type=="BSDF_PRINCIPLED"),None); d={}
    if not b: continue
    for k,s in(("renk","Base Color"),("alfa","Alpha"),("normal","Normal"),("parlak","Specular IOR Level")):
        i=b.inputs[s]
        if not i.links: d[k+"_deger"]=[round(x,4) for x in i.default_value] if hasattr(i.default_value,"__len__") else round(i.default_value,4); continue
        n=i.links[0].from_node; ch=i.links[0].from_socket.name
        if n.type=="NORMAL_MAP":
            d["normal_guc"]=n.inputs["Strength"].default_value
            if not n.inputs["Color"].links: continue
            n=n.inputs["Color"].links[0].from_node
        if n.type=="TEX_IMAGE" and n.image: d[k]="".join(c if c.isalnum() else "_" for c in n.image.name); d[k+"_kanal"]=ch; IM=globals().setdefault("IMGS",{}); IM[d[k]]=n.image
    d["puruz"]=round(b.inputs["Roughness"].default_value,3); info[m.name]=d
if TENIS: info={k:v for k,v in info.items() if k.startswith("W_") or k in("Std_Skin_Leg","Std_Skin_Body")}; use={v.get(k) for v in info.values() for k in("renk","normal")}; IMGS={k:v for k,v in IMGS.items() if k in use}
for n,i in IMGS.items():
    p=bpy.path.abspath(i.filepath)
    if not i.packed_file and os.path.isfile(p): shutil.copyfile(p,OUT+"doku/"+n+".png"); continue   # save() on a picture not read yet would read the old file at the new place
    i.file_format="PNG"; i.filepath_raw=OUT+"doku/"+n+".png"; i.save()
json.dump(info,open(OUT+("malzeme_%s.json"%AD if TENIS else "malzeme.json"),"w"),indent=1,ensure_ascii=False); say("textures",len(IMGS))
# ---- centimetres: her bones already are, the meshes follow (Unreal wants no scale on the armature)
from mathutils import Matrix
arm.animation_data.action=None
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
vl.update()
for o in [o for o in sc.objects if o.type=="MESH"]:
    w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy() if o.data.users>1 else o.data; o.data.transform(Matrix.Scale(100,4)@w,shape_keys=True); o.matrix_world=Matrix.Identity(4)
arm.scale=(1,1,1); vl.update(); sc.unit_settings.scale_length=.01; sc.render.fps=30; sc.render.engine="BLENDER_EEVEE"
for o in [o for o in sc.objects if o.type=="MESH"]: o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
arm.data.pose_position="POSE"; clear=lambda:[(setattr(p,"location",(0,0,0)),setattr(p,"rotation_quaternion",(1,0,0,0)),setattr(p,"scale",(1,1,1))) for p in arm.pose.bones]
opt=dict(use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,axis_forward="-Z",axis_up="Y",path_mode="STRIP",armature_nodetype="NULL")
clear(); active(arm,[o for o in sc.objects if o.type=="MESH"]); bpy.ops.export_scene.fbx(filepath=OUT+("Arellah_%s.fbx"%AD if TENIS else "Arellah.fbx"),object_types={"ARMATURE","MESH"},bake_anim=False,mesh_smooth_type="FACE",use_mesh_modifiers=False,use_tspace=False,**opt); say("mesh")
for n in(("oturma_e","yazma_e","yuruyus_e") if HAREKET else () if TENIS else("yuruyus","bekleme","konusma","oturma","yazma")):
    clear(); a=bpy.data.actions["AR_"+n]; arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    sc.frame_start,sc.frame_end=[int(x) for x in a.frame_range]; active(arm)
    bpy.ops.export_scene.fbx(filepath=OUT+"A_"+n+".fbx",object_types={"ARMATURE"},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,**opt)
say("done",[(o.name,len(o.data.vertices)) for o in sc.objects if o.type=="MESH"])
