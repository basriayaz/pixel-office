"""One hairstyle for Unreal: blender -b sac_NAME.blend -P export_sac.py -> aktarim/Sac_NAME.fbx (cards and scalp on her armature); the pictures go along once."""
import bpy,os,shutil
from mathutils import Matrix
OUT=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; vl=sc.view_layers[0]; arm=sc.objects["Armature"]; name=os.path.basename(bpy.data.filepath)[4:-6]
for o in list(bpy.data.objects):
    if o is not arm and not(o.name.startswith("AR_sac_") and o.name in sc.objects): bpy.data.objects.remove(o)
arm.animation_data.action=None; [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; arm.data.pose_position="REST"; vl.update()
for k in("renk","alfa"): shutil.copyfile(Y+"sac_%s.png"%k,OUT+"doku/sac_%s.png"%k)
import sys
if "dip" in sys.argv: name="dip"; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type=="MESH" and "dip" not in o.name]   # the scalp alone: what the strands are tied to
H=[o for o in sc.objects if o.type=="MESH"]
for o in H:
    for m in o.data.materials: m.name="Sac_dip" if "dip" in m.name else "Sac"
    w=o.matrix_world.copy(); o.parent=None; o.data.transform(Matrix.Scale(100,4)@w); o.matrix_world=Matrix.Identity(4)
arm.scale=(1,1,1); vl.update(); sc.unit_settings.scale_length=.01
for o in H: o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
arm.data.pose_position="POSE"
for p in arm.pose.bones: p.matrix_basis.identity()
for x in sc.objects: x.select_set(True)
vl.objects.active=arm; bpy.ops.export_scene.fbx(filepath=OUT+"Sac_%s.fbx"%name,object_types={"ARMATURE","MESH"},bake_anim=False,mesh_smooth_type="FACE",use_mesh_modifiers=False,use_tspace=False,use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,axis_forward="-Z",axis_up="Y",path_mode="STRIP",armature_nodetype="NULL"); print("ES",name,[(o.name,len(o.data.polygons)) for o in H])
