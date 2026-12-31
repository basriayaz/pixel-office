import bpy
from mathutils import Vector as V
def shoot(tag,views):
    sc=bpy.data.scenes["Arellah"]; old=sc.camera
    for n,loc,to,lens,x,y in views:
        c=bpy.data.cameras.new("tmp"); c.lens=lens; o=bpy.data.objects.new("tmp",c); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=x; sc.render.resolution_y=y
        sc.render.filepath=(__import__("os").path.expanduser("~/Documents/Arellah/yapim/")+"arellah/%s_%s.png")%(tag,n); bpy.ops.render.render(write_still=True,scene=sc.name); bpy.data.objects.remove(o); bpy.data.cameras.remove(c)
    sc.camera=old; sc.render.filepath="//"
FULL=("on",(-1.2,-5.8,1.1),(0,0,.92),92,800,1100); SIDE=("yan",(-5.4,-1.6,1.1),(0,0,.92),92,800,1100); BACK=("arka",(1.6,5.6,1.2),(0,0,.92),92,800,1100); TOP=("ust",(-.7,-2.9,1.45),(0,0,1.32),92,1000,900); FEET=("ayak",(-.7,-1.6,.5),(0,-.03,.07),92,900,600)
