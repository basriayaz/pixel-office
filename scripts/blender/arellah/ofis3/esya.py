"""Things for the hand. Origin where the hand holds; z = from the little finger to the index finger, x = the way the palm looks, -y = the way the fingers point.
blender -b --factory-startup -P esya.py -> aktarim/ofis/SM_fincan, SM_telefon, SM_tablet, SM_sulama, SM_su"""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"mobilya.py")).read().split("ALL=[]")[0]); O=[]
s=E_("fincan"); s.cyl(.032,.094,(.038,0,.0),"beyaz",r2=.040,bev=.004,seg=40); s.cyl(.0375,.002,(.038,0,.0465),"toprak",seg=40); s.cyl(.0385,.034,(.038,0,.004),"yesil",r2=.0400,seg=40); O.append(s.done())
s=E_("telefon"); s.box((.0085,.074,.152),(.012,0,.018),"plastik",.004,seg=3); s.box((.0006,.068,.144),(.0166,0,.018),"ekran",0); s.box((.003,.024,.028),(.0068,.018,.070),"metal",.001); O.append(s.done())
s=E_("tablet"); s.box((.0075,.182,.250),(.014,-.085,.030),"plastik",.003,seg=3); s.box((.0006,.166,.234),(.0181,-.085,.030),"ekran",0); O.append(s.done())
s=E_("sulama")   # held by the bar on top, the body hangs below the fingers, the spout looks forwards
s.tube(round_([(.030,-.070,-.075),(.030,.0,-.070),(.030,.0,.060),(.030,-.070,.075)],.03,8),.0095,"altin")
s.cyl(.078,.150,(.030,-.150,.0),"yesil",r2=.070,rot=rx(90),bev=.006,seg=48); s.cyl(.050,.004,(.030,-.074,.0),"plastik",rot=rx(90),seg=40)
s.tube([(.030,-.195,.060),(.030,-.150,.160),(.030,-.085,.250),(.030,-.075,.285)],.0085,"altin"); s.cyl(.020,.022,(.030,-.070,.300),"altin",r2=.012,rot=rx(10),seg=28); O.append(s.done())
s=E_("su")   # the water, in the world's own directions: from the spout forwards and down (z up, -y forwards)
for i in range(7):
    a=(i-3)*.012; P=[(a*(1+2.2*t),-.17*t,-.62*t*t-.02*t) for t in [k/12 for k in range(13)]]; s.tube(P,.0016,"su",6)
O.append(s.done())
for o in O: [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=OUT+o.name+".fbx",use_selection=True,object_types={"MESH"},mesh_smooth_type="FACE",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",axis_forward="-Z",axis_up="Y",bake_anim=False)
print("ES",[o.name for o in O])
