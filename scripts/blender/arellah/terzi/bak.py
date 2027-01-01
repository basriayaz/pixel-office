import bpy,sys,os,numpy as np,math
from mathutils import Vector as V
Y=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); a=sys.argv[sys.argv.index("--")+1:]; tag,view,parts=a[0],a[1],a[2].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def add(n,X,T,c,r=.8):
    me=bpy.data.meshes.new(n); me.from_pydata(X.tolist(),[],T.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(T)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Specular IOR Level"].default_value=.2; me.materials.append(m); return o
COL=dict(d_gomlek=(.75,.75,.77),d_kalem=(.10,.10,.11),crop=(.7,.7,.68),tisort=(.36,.39,.42),kot=(.09,.15,.27))
for i,p in enumerate(parts):
    Z=np.load(Y+p+".npz")
    pass  # the garment is shown on its own, without the mannequin
    o=add(p,Z["X"],Z["T"],COL.get(p,(.3,.3,.3)))
    if len(Z["X"])<60000: m=o.modifiers.new("s","SUBSURF"); m.render_levels=1
for p in parts:
    if p.startswith('d_') and p in bpy.data.materials: bpy.data.materials[p].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.43,.46,1)
VW=dict(bon=((-.45,-1,.08),.98,1.2),bark=((.45,1,.08),.98,1.2),gon=((-.4,-1,.1),1.28,.66),gark=((.4,1,.1),1.28,.66),pon=((-.4,-1,.05),.55,1.35),park=((.5,1,.05),.55,1.35),on=((-.25,-1,.05),1.0,1.25),yan=((1,-.25,.05),1.0,1.25),arka=((.2,1,.05),1.0,1.25),ust=((-.45,-1,.12),1.32,.55),ustarka=((.5,1,.12),1.32,.55),kalca=((.5,1,.05),.95,.5),bel=((-.4,-1,.08),1.0,.45),bacak=((-.4,-1,.05),.4,.9),diz=((1,.6,.05),.45,.7))
d,z,h=VW[view]; d=V(d).normalized(); t=V((0,0,z)); cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; D=h*85/24*1.04; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24; cam.location=t+d*D; cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler()
for loc,e,s in(((-1.6,-2.2,2.6),90,.7),((2.4,-1.2,1.6),22,1.2),((1.2,2.4,2.4),70,.7),((-2,1.6,1.2),25,1.)):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=s; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(V((0,0,1))-V(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.16,.17,.19,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7
sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=640; sc.render.resolution_y=900 if h>.8 else 640; sc.view_settings.view_transform="AgX"; sc.render.filepath=Y+"%s_%s.png"%(tag,view); bpy.ops.render.render(write_still=True)
