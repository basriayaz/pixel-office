"""The floor of the office (24 x 16 m, x east, y north, metres): floor, ceiling, walls, black frames, glass; and where everything stands (yer.json).
blender -b --factory-startup -P bina.py -> aktarim/ofis/SM_bina_*.fbx, yer.json"""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"mobilya.py")).read().split("ALL=[]")[0]); import json
COL.update(duvar=(.80,.79,.77),cam=(.6,.75,.75),tavan=(.85,.85,.84),zemin=(.5,.36,.22),siyah=(.015,.015,.017)); W,D,HT=24.,16.,3.0; T=.12
Z=E_("bina_zemin"); Z.box((W+.4,D+.4,.20),(W/2,D/2,-.10),"zemin",0); C=E_("bina_tavan"); C.box((W+.4,D+.4,.20),(W/2,D/2,HT+.10),"tavan",0); U=E_("bina_duvar"); F=E_("bina_cerceve"); G=E_("bina_cam")
def seg(E,a,b,z0,z1,t,k):
    (x0,y0),(x1,y1)=a,b; E.box((abs(x1-x0)+(t if x0==x1 else 0),abs(y1-y0)+(t if y0==y1 else 0),z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),k,0)
def wall(a,b,door=None,k="duvar"):
    """solid wall with an opening at door=(from,to) metres along it"""
    L=math.dist(a,b); p=lambda s:(a[0]+(b[0]-a[0])*s/L,a[1]+(b[1]-a[1])*s/L); R=[(0,L)] if not door else [(0,door[0]),(door[1],L)]
    for r in R: seg(U,p(r[0]),p(r[1]),0,HT,T,k); seg(F,p(r[0]),p(r[1]),0,.07,T+.016,"siyah")
    if door:
        seg(U,p(door[0]),p(door[1]),2.25,HT,T,k)
        for s in door: seg(F,p(max(0,s-.02)),p(s+.02),0,2.25,T+.03,"siyah")
        seg(F,p(door[0]),p(door[1]),2.23,2.27,T+.03,"siyah")
def glass(a,b,step=1.5,door=None,mid=None,t=.05,leaf=None):
    """black frame with glass; door leaves an opening, its leaf stands open"""
    L=math.dist(a,b); p=lambda s:(a[0]+(b[0]-a[0])*s/L,a[1]+(b[1]-a[1])*s/L); R=[(0,L)] if not door else [(0,door[0]),(door[1],L)]
    for u,v in R:
        n=max(1,round((v-u)/step)); w=(v-u)/n
        for i in range(n+1): s=u+w*i; seg(F,p(max(0,s-.025)),p(min(L,s+.025)),0,HT,t+.03,"siyah")
        seg(F,p(u),p(v),0,.06,t+.02,"siyah"); seg(F,p(u),p(v),HT-.06,HT,t+.02,"siyah"); seg(G,p(u),p(v),.06,HT-.06,.012,"cam")
        if mid: seg(F,p(u),p(v),mid-.02,mid+.02,t,"siyah")
    if door:
        u,v=door; seg(F,p(u),p(v),2.23,2.28,t+.02,"siyah"); seg(F,p(u),p(v),HT-.06,HT,t+.02,"siyah"); seg(G,p(u),p(v),2.28,HT-.06,.012,"cam")
        for s,o in (leaf or [(u,1)]):   # the open leaf, square to the wall
            x,y=p(s); w=(v-u)/(len(leaf) if leaf else 1); hz=a[1]==b[1]; e=lambda q:(x,y+q*o) if hz else (x+q*o,y); seg(G,e(.05),e(w-.05),.05,2.18,.012,"cam")
            for q0,q1,z0,z1 in((0,w,.0,.05),(0,w,2.18,2.22),(0,.045,0,2.22),(w-.045,w,0,2.22)): seg(F,e(q0),e(q1),z0,z1,.035,"siyah")
            hx,hy=e(w-.10); F.box((.05,.05,.40),(hx+(.03 if hz else 0),hy+(0 if hz else .03),1.05),"siyah",.004)
# outside: windows all round, solid only behind the boss's cabinet and the meeting screen
glass((0,D),(W,D),2.0); glass((0,0),(0,11),1.9); wall((0,11),(0,D)); glass((W,0),(W,11),1.9); wall((W,11),(W,D)); glass((0,0),(W,0),2.0,door=(10.2,12.4),leaf=[(10.2,1),(12.4,1)])
for x,y in((0,0),(W,0),(0,D),(W,D),(0,11),(W,11)): F.box((.34,.34,HT),(x,y,HT/2),"siyah",.004)
# rooms along the north side
glass((0,11),(10,11),1.6,door=(6.3,7.3)); glass((10,11),(14.4,11),1.5,door=(2.4,3.4)); glass((14.4,11),(W,11),1.6,door=(1.0,2.0)); wall((10,11),(10,D)); wall((14.4,11),(14.4,D))
# kitchen and rest room
wall((0,4.2),(5.9,4.2)); wall((7.4,0),(7.4,4.2)); glass((5.9,4.2),(7.4,4.2),1.5,door=(.25,1.35)); wall((15.8,0),(15.8,4.2)); glass((15.8,4.2),(W,4.2),1.6,door=(.9,1.9))
U.box((.03,4.6,2.6),(.10,13.5,1.45),"ceviz",.0); U.box((.03,3.2,2.2),(W-.10,13.4,1.5),"mese",.0); U.box((.02,4.72,HT),(14.4-.075,13.5,HT/2),"yesil",0)
O=[e.done() for e in(Z,C,U,F,G)]
P=[]; put=lambda n,x,y,r=0,z=0,**k:P.append(dict(ad=n,x=round(x,3),y=round(y,3),z=z,r=r,**k)); SEAT=[]
def desk(x,y,r,kind="masa",chair="sandalye",role="calisan",d=.655):
    a=math.radians(r); put(kind,x,y,r); put("ekran_takimi",x+math.sin(a)*(d-.655),y-math.cos(a)*(d-.655),r); hx,hy=x+math.sin(a)*d,y-math.cos(a)*d; put(chair,hx,hy,r+180); SEAT.append(dict(x=round(hx,3),y=round(hy,3),r=r+180,rol=role,hareket="yazma_d"))
desk(4.7,13.55,180,"patron_masa","patron_koltuk","patron",.80); [put("misafir",4.7+s*.62,12.15,180+s*12) for s in(-1,1)]; put("hali",4.7,12.9); put("dolap",.36,13.5,90); put("kanepe",9.40,13.4,-90); put("sehpa",8.25,13.4); put("bitki",.75,15.3); put("bitki",9.3,15.35); put("tablo_cerceve",9.93,13.4,-90,1.65)
desk(12.3,13.8,180,role="yonetici"); [put("misafir",12.3+s*.45,12.55,180+s*10) for s in(-1,1)]; put("kitaplik",10.26,13.6,90); put("bitki",13.85,15.4)
put("toplanti_masa",19.3,13.4); [put("misafir",19.3+x,13.4+s*1.02,0 if s>0 else 180) for x in(-1.14,-.38,.38,1.14) for s in(1,-1)]; put("misafir",17.2,13.4,90); put("duvar_ekrani",W-.14,13.4,-90,1.55); put("bitki",23.3,15.3); put("bitki",15.0,15.3); put("sarkit",18.5,13.4,0,HT); put("sarkit",20.1,13.4,0,HT)
[desk(x,y,0) for y in(8.9,6.3) for x in(6.2,9.9,13.6,17.3)]; [put("bitki",x,y) for x,y in((.8,9.9),(.8,5.3),(23.2,9.9),(23.2,5.3),(8.2,1.0),(14.9,1.0))]
put("mutfak",3.35,3.80,0); put("buzdolabi",.55,3.78,0); put("yuvarlak_masa",3.6,1.45); [put("mutfak_sandalye",3.6+.72*math.cos(a),1.45+.72*math.sin(a),math.degrees(a)-90) for a in(.4,2.5,4.6)]; put("sarkit",3.6,1.45,0,HT)
put("kanepe",16.5,2.0,90); put("tekli",22.9,2.7,-75); put("tekli",22.9,1.2,-105); put("sehpa",19.3,1.9); put("hali",19.4,1.95); put("bitki",23.4,.6); put("tablo_cerceve",15.87,2.0,90,1.7); put("kanepe",19.4,.55,180)
[put("panel",x,y,0,HT) for y in(8.4,5.8) for x in(4.4,8.0,11.7,15.4,19.2)]; [put("panel",x,13.4,0,HT) for x in(3.2,6.2,12.2,16.6,22.0)]; [put("panel",x,2.1,0,HT) for x in(1.9,6.0,11.3,17.8,21.6)]
json.dump(dict(yer=P,oturma=SEAT),open(OUT+"yer.json","w"),indent=0)
for o in O: [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=OUT+o.name+".fbx",use_selection=True,object_types={"MESH"},mesh_smooth_type="FACE",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",axis_forward="-Z",axis_up="Y",bake_anim=False)
print("BI",{o.name:len(o.data.polygons) for o in O},"places",len(P),"seats",len(SEAT))
