import bpy,sys,math
from mathutils import Vector
sc=bpy.context.scene
_a=sys.argv[sys.argv.index("--")+1:]
if len(_a)>2:
    A=bpy.data.actions[_a[2]]; _r=[o for o in sc.objects if o.type=="ARMATURE"][0]; _r.animation_data.action=A; _r.animation_data.action_slot=A.slots[0]; sc.frame_set(int(_a[3]))
for o in sc.objects:
    if o.type=="MESH": print("OB",o.name,len(o.data.vertices),len(o.data.polygons),[m.type+":"+m.name for m in o.modifiers],o.hide_render,[round(v,2) for v in o.dimensions])
print("ACT",[a.name for a in bpy.data.actions],"arm",[(o.name,o.animation_data and o.animation_data.action and o.animation_data.action.name) for o in sc.objects if o.type=="ARMATURE"],sc.render.engine,[o.name for o in sc.objects if o.type in("LIGHT","CAMERA")])
arg=sys.argv[sys.argv.index("--")+1:]; out=arg[0]; V=dict(on=((0,-1,.02),1.0,1.25),yan=((1,-.25,.02),1.0,1.25),arka=((.15,1,.02),1.0,1.25),bel=((.25,-1,.1),1.02,.42),paca=((.6,-1,.1),.12,.42),omuz=((.7,-1,.25),1.38,.5),diz=((.7,1,.05),.42,.62),ty1=((1,-.35,.25),.04,.36),ty2=((-.35,-1,.6),.02,.36),ty3=((.35,1,.3),.04,.36),ty4=((1,0,.02),.04,.36),ayak1=((1,-.5,.35),.03,.34),ayak2=((-.35,-1,.75),.03,.34),ayak3=((.6,1,.3),.05,.34),kasik=((-.3,-1,.0),.88,.5),arkabel=((.35,1,.1),1.03,.42),yaka=((-.3,-1,.15),1.5,.3),ust=((-.45,-1,.1),1.33,.55))
cam=bpy.data.objects.new("K",bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85
sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=600; sc.render.resolution_y=900 if arg[1] in("on","yan","arka") else 600; sc.render.resolution_percentage=100
d,z,h=V[arg[1]]; d=Vector(d).normalized(); t=Vector((0,0,z)); cam.location=t+d*(h*1.75*(.67 if arg[1] in("on","yan","arka") else 1)*2.0); cam.rotation_euler=(t-cam.location).to_track_quat("-Z","Y").to_euler()
sc.render.filepath=out+arg[1]+".png"; bpy.ops.render.render(write_still=True)
