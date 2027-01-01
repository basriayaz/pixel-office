"""python3 sac_foto.py view "outfit:hair:colour" ... -> f_<n>.png and one sheet"""
import sys,os,time; from studyo import *; from podyum import SIM,END,WEAR,LIFT; from al_ortak import go; from sac_unreal import canli; from tel_unreal import tak; from PIL import Image
O=os.path.expanduser("~/Documents/Arellah/yapim/terzi/f_"); V=dict(yuz=("bekleme",1.,dict(z=160,yaw=28,dist=175)),arka=("bekleme",1.,dict(z=150,yaw=160,dist=210)),yan=("bekleme",1.,dict(z=155,yaw=80,dist=200)),boy=("bekleme",1.,dict(z=86,yaw=18,dist=780)),konus=("konusma",2.2,dict(z=155,yaw=30,dist=230)),yuru=("yuruyus_e",.35,dict(z=86,yaw=50,dist=780)))
CEK="""w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); k=[x for x in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.CineCameraActor)][0]; import asyncio
rt=unreal.RenderingLibrary.create_render_target2d(w,5120,2880,unreal.TextureRenderTargetFormat.RTF_RGBA8); a=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SceneCapture2D)[0]; a.set_actor_transform(k.get_actor_transform(),False,True); c=a.capture_component2d
c.set_editor_properties({"texture_target":rt,"capture_source":unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR,"always_persist_rendering_state":True,"capture_every_frame":False,"capture_on_movement":False,"fov_angle":k.get_cine_camera_component().get_editor_property("field_of_view") if False else %f})
for i in range(10): c.capture_scene(); await asyncio.sleep(0.05)
unreal.RenderingLibrary.export_render_target(w,rt,"%s","%s"); 1"""
KAM='''A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L=[x for x in A.get_all_level_actors() if x.get_actor_label()=="AR_Cekim"]
if %s and not L: x=A.spawn_actor_from_class(unreal.SceneCapture2D,unreal.Vector(0,300,150)); x.set_actor_label("AR_Cekim"); x.capture_component2d.set_editor_properties({"capture_every_frame":False,"capture_on_movement":False})
if not %s: [A.destroy_actor(x) for x in L]
1'''
def cek(f):
    """taken four times too large and scaled down: smooth hair even while the window is hidden"""
    import math; r=go(CEK%(2*math.degrees(math.atan(24.89/2/50)),os.path.dirname(f),os.path.basename(f))); 
    if "Trace" in r: print(r[-500:])
v=sys.argv[1]; R=[]; go(END); time.sleep(1); go(KAM%(True,True)); cv("t.IdleWhenNotForeground 0","t.MaxFPS 60")   # awake while the pictures are taken
for k,x in enumerate(sys.argv[2:]):
    n,h,c=x.split(":"); go(END); time.sleep(1.); go(WEAR%("SK_Plaza_%02d"%int(n),LIFT)); r=tak(h,c)
    if "Trace" in r: print(r[:300])
    pilot(); m,t,a=V[v]; go(CAM%("","",a["z"]+LIFT,0,a["yaw"],a["dist"],a["dist"],0)); go(SIM); time.sleep(2.2); canli(m,t); time.sleep(2.2); f=O+"%s_%s.png"%(v,h); cek(f); i=Image.open(f).convert("RGB").point([int(round(255*(q/255)**(1/2.2))) for q in range(256)]*3); w,H=i.size; q=.24 if v in("boy","yuru") else .36; i.crop((int(w*.5-H*q),int(H*.03),int(w*.5+H*q),int(H*.97))).resize((int(700*2*q/.94),700),Image.LANCZOS).save(f); R.append(f)
go(END); time.sleep(1); go(KAM%(False,False)); cv("t.IdleWhenNotForeground 1","t.MaxFPS 30"); I=[Image.open(f) for f in R]; n=min(6,len(I)); o=Image.new("RGB",(I[0].width*n,700*((len(I)+n-1)//n)))
for k,i in enumerate(I): o.paste(i,((k%n)*i.width,(k//n)*700))
o.save(O+v+".png"); print(o.size)
