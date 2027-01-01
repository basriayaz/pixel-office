"""The office furniture, modelled from measurements (metres; origin on the floor, front towards -y; UV in metres so wood and cloth keep their scale).
blender -b --factory-startup -P mobilya.py -- [render] -> aktarim/ofis/SM_<name>.fbx and yapim/ofis/mobilya.png"""
import bpy,bmesh,os,sys,math,random; from mathutils import Vector as V, Matrix as M
OUT=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/ofis/"); Y=os.path.expanduser("~/Documents/Arellah/yapim/ofis/"); os.makedirs(OUT,exist_ok=True); os.makedirs(Y,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
COL=dict(mese=(.62,.44,.27),ceviz=(.20,.10,.05),metal=(.02,.02,.022),beyaz=(.80,.79,.77),bej=(.55,.46,.36),yesil=(.035,.09,.06),deri=(.018,.017,.017),krom=(.6,.6,.62),ekran=(.02,.03,.05),plastik=(.03,.03,.033),yaprak=(.05,.13,.035),saksi=(.70,.68,.64),toprak=(.05,.03,.02),mermer=(.78,.77,.75),gri=(.25,.25,.26),altin=(.65,.45,.18),kagit=(.75,.72,.66),kitap1=(.05,.10,.08),kitap2=(.45,.10,.06),kitap3=(.08,.12,.22),tablo=(.5,.4,.3),hali=(.42,.37,.31),isik=(1,1,1),su=(.75,.8,.82))
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*COL[n],1); b.inputs["Roughness"].default_value={"krom":.15,"metal":.4,"mermer":.25,"deri":.35,"ekran":.1}.get(n,.6); b.inputs["Metallic"].default_value=1. if n in("krom","altin") else 0; return m
class E_:
    """one piece of furniture under construction"""
    def __init__(s,n): s.n=n; s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new("UV"); s.m=[]
    def mi(s,k):
        if k not in s.m: s.m.append(k)
        return s.m.index(k)
    def put(s,b,k,T=None,smooth=False,uv=True):
        i=s.mi(k); T=T or M(); q=b.loops.layers.uv.verify(); b.normal_update()
        for f in b.faces:
            n=f.normal; a=max(range(3),key=lambda j:abs(n[j]))
            for l in f.loops: c=l.vert.co; l[q].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[a] if uv else l[q].uv
        b.transform(T); vm={v:s.bm.verts.new(v.co) for v in b.verts}
        for f in b.faces:
            try: g=s.bm.faces.new([vm[v] for v in f.verts])
            except ValueError: continue
            g.material_index=i; g.smooth=smooth
            for l,m in zip(g.loops,f.loops): l[s.uv].uv=m[q].uv
        b.free()
    def box(s,size,at,k,bev=.003,rot=None,seg=2):
        b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=size,verts=b.verts)
        if bev: bmesh.ops.bevel(b,geom=list(b.edges),offset=min(bev,min(size)*.45),segments=seg,profile=.7,affect="EDGES")
        s.put(b,k,M.Translation(at)@(rot or M()),smooth=bev>.012)
    def cyl(s,r,h,at,k,r2=None,seg=32,rot=None,bev=.0):
        b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        if bev: bmesh.ops.bevel(b,geom=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=bev,segments=3,affect="EDGES")
        s.put(b,k,M.Translation(at)@(rot or M()),smooth=True)
    def cushion(s,size,at,k,r=.05,crown=.02,rot=None,bend=0.,n=10):
        """a soft block: rounded edges, a little fuller in the middle; bend curves it round the back (sideways)"""
        b=bmesh.new(); bmesh.ops.create_cube(b,size=2); bmesh.ops.subdivide_edges(b,edges=list(b.edges),cuts=n,use_grid_fill=True); hx,hy,hz=[q/2 for q in size]; r=min(r,hx,hy,hz)
        for v in b.verts:
            p=V((v.co.x*hx,v.co.y*hy,v.co.z*hz)); c=V([max(-h+r,min(h-r,q)) for q,h in zip(p,(hx,hy,hz))]); d=p-c; p=c+d.normalized()*r if d.length>1e-6 else p; u,w,t=p.x/hx,p.y/hy,p.z/hz; m=min(range(3),key=lambda j:size[j]); f=(1-u*u)*(1-t*t) if m==1 else (1-u*u)*(1-w*w) if m==2 else (1-w*w)*(1-t*t); p[m]+=crown*f*(1 if p[m]>0 else -1); p.y+=-bend*u*u; v.co=p
        s.put(b,k,M.Translation(at)@(rot or M()),smooth=True)
    def tube(s,P,r,k,seg=12,close=False):
        P=[V(p) for p in P]; b=bmesh.new(); R=[]; n=len(P); up=V((0,0,1))
        for i,p in enumerate(P):
            t=((P[(i+1)%n] if close or i<n-1 else P[i])-(P[i-1] if close or i else P[i])).normalized(); a=t.cross(up if abs(t.z)<.95 else V((1,0,0))).normalized(); c=t.cross(a); R.append([b.verts.new(p+(a*math.cos(q)+c*math.sin(q))*r) for q in [2*math.pi*j/seg for j in range(seg)]])
        for i in range(n if close else n-1):
            for j in range(seg): b.faces.new((R[i][j],R[i][(j+1)%seg],R[(i+1)%n][(j+1)%seg],R[(i+1)%n][j]))
        if not close: b.faces.new(R[0][::-1]); b.faces.new(R[-1])
        bmesh.ops.recalc_face_normals(b,faces=b.faces); s.put(b,k,smooth=True)
    def done(s):
        me=bpy.data.meshes.new("SM_"+s.n); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(mat(k)) for k in s.m]; o=bpy.data.objects.new("SM_"+s.n,me); bpy.context.scene.collection.objects.link(o); return o
def rz(a): return M.Rotation(math.radians(a),4,"Z")
def rx(a): return M.Rotation(math.radians(a),4,"X")
def round_(P,r=.03,n=5):
    """a line with its corners rounded"""
    P=[V(p) for p in P]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]): d,e=(a-b).normalized()*r,(c-b).normalized()*r; o+=[(b+d)*(1-t)**2+b*2*t*(1-t)+(b+e)*t*t for t in [i/n for i in range(n+1)]]
    return o+[P[-1]]
ALL=[]
def piece(f): ALL.append(f); return f
H=.78
@piece
def masa():
    s=E_("masa"); s.box((1.6,.75,.028),(0,0,H-.014),"mese",.004)
    for x in(-.74,.74): s.tube(round_([(x,.31,.012),(x,.31,H-.04),(x,-.31,H-.04),(x,-.31,.012)],.03),.014,"metal"); s.tube([(x,.31,.014),(x,-.31,.014)],.014,"metal")
    s.box((1.46,.03,.03),(0,.28,H-.045),"metal"); s.box((1.40,.016,.34),(0,.30,H-.23),"mese"); s.box((.40,.52,.56),(.50,.03,.30),"beyaz",.004); [s.box((.392,.012,.176),(.50,-.236,.115+.185*i),"beyaz",.003) for i in range(3)]; [s.box((.14,.012,.010),(.50,-.246,.185+.185*i),"metal",.002) for i in range(3)]; return s.done()
def star(s,k="metal"):
    for i in range(5): a=2*math.pi*i/5+.3; c,n=math.cos(a),math.sin(a); s.tube([(0,0,.085),(c*.16,n*.16,.082),(c*.30,n*.30,.062)],.017,k); s.cyl(.028,.022,(c*.305-n*.016,n*.305+c*.016,.028),"plastik",seg=20,rot=M.Rotation(a,4,"Z")@M.Rotation(math.pi/2,4,"X")); s.cyl(.028,.022,(c*.305+n*.016,n*.305-c*.016,.028),"plastik",seg=20,rot=M.Rotation(a,4,"Z")@M.Rotation(math.pi/2,4,"X"))
    s.cyl(.030,.12,(0,0,.12),k); s.cyl(.019,.24,(0,0,.28),"krom")
@piece
def sandalye():
    s=E_("sandalye"); star(s); s.box((.22,.26,.045),(0,-.02,.405),"plastik",.012); s.cushion((.50,.49,.085),(0,-.045,.462),"yesil",.036,.010)
    s.tube(round_([(0,.12,.40),(0,.235,.41),(0,.225,.66)],.05),.018,"metal"); s.cushion((.45,.050,.52),(0,.135,.82),"yesil",.024,.004,rot=rx(-5),bend=.045)
    for x in(-1,1): s.tube(round_([(x*.19,-.02,.42),(x*.285,-.02,.42),(x*.285,-.02,.665)],.04),.012,"metal"); s.cushion((.065,.25,.030),(x*.285,-.045,.675),"plastik",.014,.002)
    return s.done()
@piece
def patron_koltuk():
    s=E_("patron_koltuk"); star(s,"krom"); s.box((.26,.30,.05),(0,0,.40),"plastik",.012); s.cushion((.55,.52,.11),(0,-.045,.450),"deri",.045,.012)
    for i,(z,h,y) in enumerate(((.665,.26,.155),(.90,.22,.168),(1.115,.21,.192))): s.cushion((.52-.03*i,.095,h),(0,y,z),"deri",.045,.010,rot=rx(-6),bend=.05)
    for x in(-1,1): s.tube(round_([(x*.27,.14,.43),(x*.30,.14,.66),(x*.30,-.22,.66),(x*.26,-.20,.43)],.05),.013,"krom"); s.cushion((.06,.30,.035),(x*.30,-.05,.678),"deri",.016,.003)
    return s.done()
@piece
def misafir():
    s=E_("misafir")
    for x in(-1,1): s.tube(round_([(x*.25,.23,.84),(x*.25,.20,.43),(x*.25,-.24,.43),(x*.25,-.26,.013),(x*.25,.26,.013)],.06),.012,"metal")
    s.tube([(-.25,.26,.013),(.25,.26,.013)],.012,"metal"); s.cushion((.49,.48,.075),(0,-.02,.462),"yesil",.034,.010); s.cushion((.49,.055,.40),(0,.205,.72),"yesil",.026,.006,rot=rx(-5),bend=.02); return s.done()
@piece
def ekran_takimi():
    s=E_("ekran_takimi"); z=H; s.box((.60,.018,.345),(0,.17,z+.315),"plastik",.004); s.box((.588,.002,.333),(0,.1605,z+.315),"ekran",0); s.tube([(0,.195,z+.30),(0,.215,z+.012)],.014,"metal"); s.box((.24,.18,.010),(0,.20,z+.005),"metal",.003)
    s.box((.43,.125,.014),(0,-.165,z+.008),"plastik",.004)
    for r in range(4):
        for c in range(14): s.box((.026,.024,.006),(-.195+.030*c,-.210+.030*r,z+.017),"gri",.0)
    s.cushion((.062,.108,.032),(.29,-.165,z+.016),"plastik",.015,.004,n=5); s.box((.30,.21,.004),(-.52,-.06,z+.002),"kagit",.0,rot=rz(8)); s.cyl(.038,.085,(.56,.02,z+.0425),"beyaz",r2=.041,bev=.003); return s.done()
@piece
def patron_masa():
    s=E_("patron_masa"); s.box((2.3,1.0,.045),(0,0,H-.0225),"ceviz",.004); s.box((.055,.92,H-.045),(-1.09,0,(H-.045)/2),"ceviz",.004); s.box((.055,.92,H-.045),(1.09,0,(H-.045)/2),"ceviz",.004); s.box((2.12,.025,.58),(0,.38,.44),"ceviz",.003); s.box((2.12,.012,.02),(0,.394,.60),"altin",.0)
    s.box((.46,.60,.58),(.80,-.08,.44),"ceviz",.004); [s.box((.45,.014,.182),(.80,-.386,.25+.19*i),"ceviz",.003) for i in range(3)]; [s.box((.16,.012,.010),(.80,-.398,.31+.19*i),"altin",.002) for i in range(3)]; s.box((.80,.42,.004),(0,-.24,H+.002),"deri",.001); return s.done()
@piece
def dolap():
    s=E_("dolap"); s.box((1.8,.45,.66),(0,0,.41),"ceviz",.004); [s.box((.588,.016,.63),(-.597+.597*i,-.228,.41),"ceviz",.003) for i in range(3)]; [s.box((.010,.016,.20),(-.597+.597*i+.25,-.242,.45),"altin",.002) for i in range(3)]; [s.cyl(.014,.08,(x,y,.04),"metal",seg=16) for x in(-.82,.82) for y in(-.17,.17)]; return s.done()
@piece
def kitaplik():
    s=E_("kitaplik"); W,Hh,D=1.6,2.05,.34; [s.box((.025,D,Hh),(x,0,Hh/2),"mese",.002) for x in(-W/2,0,W/2)]; [s.box((W,D,.025),(0,0,z),"mese",.002) for z in(.0125,.42,.82,1.22,1.62,Hh-.0125)]; s.box((W,.01,Hh),(0,D/2,Hh/2),"mese",0)
    for i,z in enumerate((.0325,.4325,.8325,1.2325,1.6325)):
        for c in(-.4,.4):
            x=c-.36; n=random.randint(6,15)
            for _ in range(n): w=random.uniform(.018,.045); h=random.uniform(.20,.31); s.box((w,random.uniform(.17,.23),h),(x+w/2,.02,z+h/2),random.choice(["kitap1","kitap2","kitap3","kagit","beyaz","plastik"]),.0015); x+=w+.0015
            if n<10: s.cyl(.055,.13,(c+.26,0,z+.065),"saksi",r2=.045,bev=.006)
    return s.done()
def sofa(n,w,k):
    s=E_(n); [s.cyl(.016,.12,(x,y,.06),"metal",seg=16) for x in(-w/2+.10,w/2-.10) for y in(-.32,.32)]; s.cushion((w,.84,.20),(0,0,.22),"bej",.04,.0); m=round((w-.36)/.72)
    for i in range(m): c=(w-.36)/m; x=-w/2+.18+c*(i+.5); s.cushion((c-.008,.66,.15),(x,-.075,.385),"bej",.05,.018); s.cushion((c-.012,.20,.40),(x,.235,.63),"bej",.07,.022,rot=rx(-11))
    s.cushion((w,.15,.62),(0,.36,.43),"bej",.05,.0)
    for x in(-1,1): s.cushion((.17,.84,.44),(x*(w/2-.085),0,.37),"bej",.06,.006)
    if k: s.cushion((.42,.14,.42),(-w/2+.42,.08,.66),"yesil",.06,.03,rot=rx(-22)@M.Rotation(.15,4,"Y")); 
    return s.done()
@piece
def kanepe(): return sofa("kanepe",2.0,True)
@piece
def tekli(): return sofa("tekli",.98,False)
@piece
def sehpa(): s=E_("sehpa"); s.cyl(.45,.024,(0,0,.36),"ceviz",seg=64,bev=.004); [s.tube([(.33*math.cos(a),.33*math.sin(a),.0),(.24*math.cos(a),.24*math.sin(a),.35)],.012,"metal") for a in(.5,2.6,4.7)]; s.box((.24,.17,.02),(-.10,.05,.383),"kitap1",.002,rot=rz(20)); s.box((.21,.15,.018),(-.10,.05,.402),"kagit",.002,rot=rz(12)); return s.done()
@piece
def toplanti_masa():
    s=E_("toplanti_masa"); b=bmesh.new(); R=.22; P=[(sx*(1.7-R)+R*math.cos(q),sy*(.625-R)+R*math.sin(q)) for sx,sy,q0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for q in[math.radians(q0+9*i) for i in range(11)]]; f=b.faces.new([b.verts.new((x,y,0)) for x,y in P]); g=bmesh.ops.extrude_face_region(b,geom=[f]); [setattr(v.co,"z",.032) for v in g["geom"] if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(b,faces=b.faces); s.put(b,"mese",M.Translation((0,0,H-.032)))
    for x in(-.95,.95): s.box((.09,.62,H-.05),(x,0,(H-.05)/2+.01),"metal",.006); s.box((.16,.86,.022),(x,0,.011),"metal",.004)
    s.box((.40,.14,.004),(0,0,H+.002),"plastik",.0); return s.done()
@piece
def duvar_ekrani(): s=E_("duvar_ekrani"); s.box((2.0,.045,1.15),(0,0,0),"plastik",.006); s.box((1.97,.002,1.12),(0,-.0235,0),"deri",0); return s.done()
@piece
def mutfak():
    s=E_("mutfak"); s.box((3.6,.60,.10),(0,.02,.05),"plastik",.0); s.box((3.6,.62,.78),(0,0,.49),"yesil",.0); s.box((3.62,.66,.035),(0,-.01,.8975),"mermer",.004); s.box((3.62,.015,.55),(0,.315,1.19),"mermer",.0); s.box((3.6,.35,.70),(0,.145,1.82),"mese",.002)
    [s.box((.594,.018,.755),(-1.5+.6*i,-.318,.49),"yesil",.003) for i in range(6)]; [s.box((.16,.014,.010),(-1.5+.6*i,-.335,.80),"altin",.002) for i in range(6)]; [s.box((.594,.016,.69),(-1.5+.6*i,-.038,1.82),"mese",.003) for i in range(6)]
    s.box((.52,.38,.004),(-.9,-.02,.917),"krom",.001); s.box((.48,.34,.003),(-.9,-.02,.9205),"gri",0); s.tube(round_([(-.9,.22,.915),(-.9,.22,1.22),(-.9,.03,1.22),(-.9,.03,1.14)],.06,8),.012,"altin")
    s.box((.30,.36,.36),(.85,.06,1.095),"plastik",.012); s.box((.26,.10,.02),(.85,-.155,.93),"krom",.003); s.cyl(.028,.06,(.85,-.13,1.10),"krom"); s.cyl(.034,.075,(.85,-.15,.9775),"beyaz",r2=.038,bev=.003); [s.cyl(.036,.085,(1.18+.095*i,.10,.9575),"beyaz",r2=.040,bev=.003) for i in range(4)]; s.cyl(.12,.05,(.1,0,.94),"mese",r2=.15); [s.cushion((.075,.075,.075),(.1+.05*math.cos(a),.05*math.sin(a),.99),"yaprak",.036,.0,n=5) for a in(0,2.1,4.2)]; return s.done()
@piece
def buzdolabi(): s=E_("buzdolabi"); s.box((.70,.66,1.90),(0,0,.96),"gri",.008); s.box((.69,.02,1.20),(0,-.34,1.30),"gri",.006); s.box((.69,.02,.66),(0,-.34,.36),"gri",.006); s.tube([(-.28,-.375,.80),(-.28,-.375,1.70)],.010,"krom"); s.tube([(-.28,-.375,.28),(-.28,-.375,.62)],.010,"krom"); return s.done()
@piece
def yuvarlak_masa(): s=E_("yuvarlak_masa"); s.cyl(.42,.026,(0,0,.747),"mermer",seg=64,bev=.004); s.cyl(.028,.71,(0,0,.375),"metal"); s.cyl(.25,.018,(0,0,.009),"metal",seg=48,bev=.004); return s.done()
@piece
def mutfak_sandalye(): s=E_("mutfak_sandalye"); s.cushion((.43,.42,.040),(0,0,.47),"mese",.018,-.006); s.cushion((.42,.026,.22),(0,.20,.76),"mese",.012,.0,rot=rx(-8),bend=.05); [s.tube([(x*.17,y*.16,.46),(x*.21,y*.21,.0)],.013,"metal") for x in(-1,1) for y in(-1,1)]; [s.tube([(x*.16,.17,.47),(x*.17,.215,.84)],.010,"metal") for x in(-1,1)]; return s.done()
@piece
def bitki():
    s=E_("bitki"); s.cyl(.17,.34,(0,0,.17),"saksi",r2=.20,bev=.008,seg=40); s.cyl(.175,.01,(0,0,.33),"toprak")
    for t in range(6):
        a0=t*1.05+.3; P=[V((.055*math.cos(a0)*j+.05*math.cos(a0),.055*math.sin(a0)*j+.05*math.sin(a0),.32+(.20+.025*(t%3))*j)) for j in range(5)]; s.tube(P,.009,"toprak",8)
        for j in range(1,14):
            q=j/13*3.99; i=int(q); p=P[i].lerp(P[i+1],q-i); a=j*2.4+t; L=random.uniform(.30,.42)*(1.05-.025*j); el=math.radians(random.uniform(15,55)); b=bmesh.new(); R=[]
            for k in range(7):
                u=k/6; w=L*.27*math.sin(math.pi*min(1,u**.75))**.8+.002; d=V((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); c=p+d*(u*L)+V((0,0,-.45*L*u*u)); sd=V((-math.sin(a),math.cos(a),0)); up=V((0,0,.18*w)); R.append([b.verts.new(c-sd*w+up),b.verts.new(c),b.verts.new(c+sd*w+up)])
            for k in range(6): [b.faces.new((R[k][m],R[k+1][m],R[k+1][m+1],R[k][m+1])) for m in(0,1)]
            s.put(b,"yaprak",smooth=True)
    return s.done()
@piece
def sarkit(): s=E_("sarkit"); s.cyl(.004,.95,(0,0,-.475),"metal",seg=8); s.cyl(.20,.16,(0,0,-1.03),"metal",r2=.07,seg=48); s.cyl(.185,.004,(0,0,-1.108),"isik",seg=48); return s.done()
@piece
def panel(): s=E_("panel"); s.box((1.2,.16,.035),(0,0,-.0175),"metal",.003); s.box((1.17,.13,.002),(0,0,-.036),"isik",0); return s.done()
@piece
def tablo_cerceve():
    s=E_("tablo_cerceve"); [s.box(z,p,"metal",.002) for z,p in (((1.24,.035,.02),(0,0,.61)),((1.24,.035,.02),(0,0,-.61)),((.02,.035,1.24),(.61,0,0)),((.02,.035,1.24),(-.61,0,0)))]; b=bmesh.new(); q=b.loops.layers.uv.verify(); v=[b.verts.new(p) for p in((-.60,-.005,-.60),(.60,-.005,-.60),(.60,-.005,.60),(-.60,-.005,.60))]; f=b.faces.new(v)
    for l,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[q].uv=u
    s.put(b,"tablo",uv=False); return s.done()
@piece
def hali(): s=E_("hali"); s.box((3.0,2.1,.012),(0,0,.006),"hali",.004); return s.done()
O=[f() for f in ALL]; bpy.context.scene.unit_settings.scale_length=1
for o in O:
    [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,"shade_auto_smooth") else None
    bpy.ops.export_scene.fbx(filepath=OUT+o.name+".fbx",use_selection=True,object_types={"MESH"},mesh_smooth_type="FACE",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",axis_forward="-Z",axis_up="Y",use_mesh_modifiers=True,bake_anim=False)
print("MB",len(O),{o.name[3:]:len(o.data.polygons) for o in O})
if "render" in sys.argv:
    sc=bpy.context.scene; x=0;y=0
    for i,o in enumerate(O): o.location=((i%6)*2.7,-(i//6)*3.0,1.2 if o.name[3:] in("duvar_ekrani","tablo_cerceve") else 1.9 if o.name[3:]=="sarkit" else 1.6 if o.name[3:]=="panel" else 0); o.rotation_euler=(0,0,.45)
    c=bpy.data.cameras.new("c"); k=bpy.data.objects.new("c",c); sc.collection.objects.link(k); sc.camera=k; c.type="ORTHO"; c.ortho_scale=17.5; k.location=(6.7,-20-4.5,13); k.rotation_euler=(V((6.7,-4.5,.4))-k.location).to_track_quat("-Z","Y").to_euler(); w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.82,.85,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7
    l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); l.data.energy=3; l.data.angle=.2; l.rotation_euler=(.8,.3,.4); sc.collection.objects.link(l); p=bpy.data.meshes.new("z"); p.from_pydata([(-9,-20,0),(25,-20,0),(25,9,0),(-9,9,0)],[],[(0,1,2,3)]); q=bpy.data.objects.new("z",p); sc.collection.objects.link(q); sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=2000; sc.render.resolution_y=1300; sc.render.filepath=Y+"mobilya.png"; bpy.ops.render.render(write_still=True)
