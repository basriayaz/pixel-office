"""One motion: frames side by side, and how far the body comes out through the clothes."""
import bpy,sys,os,numpy as np
from mathutils import Vector as V
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); act=sys.argv[-1]; PRE="t" if "tenis" in bpy.data.filepath else "h"; sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; A=bpy.data.actions[act]; arm.animation_data.action=A
if A.slots: arm.animation_data.action_slot=A.slots[0]
_e=sc.objects.get("AR_tenis_Etek")
if _e and _e.data.shape_keys: _e.data.shape_keys.key_blocks["Etek_otur"].value=float(act in("AR_oturma","AR_yazma"))
a,b=A.frame_range; cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=460; sc.render.resolution_y=760; sc.render.resolution_percentage=100; sc.render.use_simplify=False
for i,(u,d) in enumerate(((.1,(-.5,-1,.08)),(.35,(1,-.35,.08)),(.6,(.5,1,.1)),(.85,(.35,-1,.3)))):
    sc.frame_set(int(a+(b-a)*u)); h=arm.matrix_world@arm.pose.bones["CC_Base_Hip"].head; t=V((h.x,h.y,h.z*.5+.36)); d=V(d).normalized(); cam.location=t+d*6.3; cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=Y+PRE+"_%s_%d.png"%(act,i); bpy.ops.render.render(write_still=True)
