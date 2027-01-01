"""Puts an outfit on her in the studio and photographs it: python3 podyum.py "1 2 3" view... ; heels raise her by LIFT."""
import sys,os,time; from studyo import *; from al_ortak import go
LIFT=6.74; O=os.path.expanduser("~/Documents/Arellah/yapim/terzi/p_"); SIM="unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_play_simulate()"; END="unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()"
WEAR='''c=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=="AR_Arellah"][0]; c.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset("/Game/Arellah/%s")); c.set_actor_location(unreal.Vector(0,0,%f),False,True); 7'''
V=dict(on=("bekleme",1.,dict(z=86,yaw=18,dist=780)),arka=("bekleme",1.,dict(z=128,yaw=165,dist=240)),otur=("oturma_e",2.,dict(z=72,yaw=35,dist=470)),yuru=("yuruyus_e",.35,dict(z=86,yaw=50,dist=780)),ust=("bekleme",1.,dict(z=138,yaw=20,dist=200)),ayak=("bekleme",1.,dict(z=16,yaw=40,dist=130)))
if __name__=="__main__":
    from PIL import Image
    ns,*vs=sys.argv[1:]; R=[]
    for n in ns.split():
        go(END); time.sleep(1.2); go(WEAR%("SK_Plaza_%02d"%int(n),LIFT)); pilot()
        for v in vs:
            m,t,a=V[v]; go(END); time.sleep(1.); go(CAM%("","",a["z"]+LIFT,0,a["yaw"],a["dist"],a["dist"],0)); go(SIM); time.sleep(2.2); live(m,t); time.sleep(.6); fresh(50); f=O+"%s_%s.png"%(n,v); pic(f); i=Image.open(f).convert("RGB"); w,h=i.size; k=.25 if v in("on","yuru") else .40; i.crop((int(w*.5-h*k),int(h*.03),int(w*.5+h*k),int(h*.97))).resize((int(800*2*k/.94),800)).save(f); R.append(f)
    go(END); I=[Image.open(f) for f in R]; o=Image.new("RGB",(sum(i.width for i in I),800)); x=0
    for i in I: o.paste(i,(x,0)); x+=i.width
    o.save(O+"%s.png"%ns.replace(" ","_")); print(o.size)
