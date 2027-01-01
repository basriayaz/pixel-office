"""An outfit from given sides: blender -b kombin_N.blend -P vitrin.py -- TAG ACTION FRAME view..."""
import bpy,sys,os
from mathutils import Vector as V
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); tag,act,fr,*vs=sys.argv[sys.argv.index("--")+1:]; sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; A=bpy.data.actions[act]; arm.animation_data.action=A; arm.animation_data.action_slot=A.slots[0]; sc.frame_set(int(fr)); N=sc["kombin"]
for o in sc.objects:
    if o.type=="MESH" and o.data.shape_keys and "Otur" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["Otur"].value=float(act.startswith(("AR_oturma","AR_yazma")))
cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_percentage=100; h=arm.matrix_world@arm.pose.bones["CC_Base_Hip"].head
W=dict(on=((-.35,-1,.04),h.z-.19,2.05,420,860),arka=((.45,1,.04),h.z-.19,2.05,420,860),yan=((1,-.15,.04),h.z-.19,2.05,420,860),ust=((-.4,-1,.12),h.z+.26,.78,640,640),ustarka=((.4,1,.12),h.z+.26,.78,640,640),bel=((-.3,-1,.08),h.z+.02,.62,640,640),ayak=((.75,-1,.35),h.z-1.06,.42,640,640),ayakarka=((-.7,1,.3),h.z-1.02,.45,640,640),otur=((-.6,-1,.1),h.z-.05,1.75,700,860),oturyan=((1,-.4,.1),h.z-.05,1.75,700,860),el=((-.8,-1,.1),h.z-.02,.45,640,640))
for v in vs:
    d,z,H,rx,ry=W[v]; d=V(d).normalized(); t=V((h.x,h.y,z)); sc.render.resolution_x=rx; sc.render.resolution_y=ry; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24; D=H*85/24; cam.location=t+d*D; cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=Y+"w_%s_%s_%s.png"%(N,tag,v); bpy.ops.render.render(write_still=True)
