"""Quick look at motions: blender -b kombin_3.blend -P bak_hareket.py -- FILE.blend OUT.png ACTION... (six moments each, three quarter view)"""
import bpy,sys,os,math; from mathutils import Vector as V
F,OUTP,*N=sys.argv[sys.argv.index("--")+1:]; Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; [setattr(t,"mute",True) for t in arm.animation_data.nla_tracks]
with bpy.data.libraries.load(Y+F) as(f,t): t.actions=[a for a in f.actions if not N or a in N or a[3:] in N]
for o in sc.objects:
    if o.name in("Bang","Real_Hair") or "eski" in o.name: o.hide_render=True
r=sc.render; r.engine="BLENDER_WORKBENCH"; sc.display.shading.light="STUDIO"; sc.display.shading.color_type="TEXTURE"; sc.display.shading.show_cavity=True; r.resolution_x=230; r.resolution_y=300; r.resolution_percentage=100; r.image_settings.file_format="PNG"; r.film_transparent=False
c=bpy.data.cameras.new("b"); k=bpy.data.objects.new("b",c); sc.collection.objects.link(k); sc.camera=k; c.type="ORTHO"; c.ortho_scale=2.0; W=6; tmp=os.path.dirname(OUTP)+"/_b/"; os.makedirs(tmp,exist_ok=True); names=[]
for a in t.actions:
    arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0] if a.slots else None; f0,f1=[int(x) for x in a.frame_range]
    for i in range(W):
        sc.frame_set(int(f0+(f1-f0)*i/(W-1 if "tur" in a.name or "kalk" in a.name else W))); h=(arm.matrix_world@arm.pose.bones["CC_Base_Hip"].matrix).translation; sit=h.z<.8
        for o in sc.objects:
            if o.type=="MESH" and o.data.shape_keys and "Otur" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["Otur"].value=max(0,min(1,(1.0-h.z)/.4))
        at=V((h.x*.5,h.y*.5-.1,.88)); d=V((-.75,-1,.12)).normalized(); k.location=at+d*5; k.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=tmp+"%s_%d.png"%(a.name[3:],i); bpy.ops.render.render(write_still=True)
    names.append(a.name[3:])
print("BA",names)
