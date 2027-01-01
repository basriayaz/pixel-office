"""Typing and talking: shoulders from close by, at several moments."""
import bpy,sys,os
from mathutils import Vector as V
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); act,k=sys.argv[-2:]; k=int(k); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; A=bpy.data.actions[act]; arm.animation_data.action=A; arm.animation_data.action_slot=A.slots[0]; a,b=A.frame_range
cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=sc.render.resolution_y=520; sc.render.resolution_percentage=100
u=(.1,.5,.85)[k%3]; sc.frame_set(int(a+(b-a)*u)); t=arm.matrix_world@arm.pose.bones["CC_Base_%s_Upperarm"%("L" if k<3 else "R")].head; sg=1 if k<3 else -1
for i,d in enumerate(((sg*.7,-1,.35),(sg*.6,1,.4))):
    d=V(d).normalized(); cam.location=t+d*2.2; cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=Y+"o_%d_%d.png"%(k,i); bpy.ops.render.render(write_still=True)
