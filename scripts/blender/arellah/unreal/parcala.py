"""Her wardrobe as separate pieces for Unreal. blender -b yapim/terzi/FILE.blend -P parcala.py -- [beden]
-> aktarim/parca/P_<piece>.fbx on her armature, <piece>.json (materials, pictures, hidden skin as UV polygons per skin part)"""
import bpy,bmesh,os,sys,json,shutil,numpy as np
from mathutils import Matrix
OUT=os.path.expanduser("~/Documents/Arellah/unreal/aktarim/"); PO=OUT+"parca/"; os.makedirs(PO,exist_ok=True); F=os.path.basename(bpy.data.filepath)[:-6]; BEDEN="beden" in sys.argv
sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; vl=sc.view_layers[0]; arm=sc.objects["Armature"]
D="AR_d_"; SH=[D+"ayakkabi_L",D+"ayakkabi_R"]; T="AR_tenis_"; G="AR_giysi_"
# piece: (objects, kind); kind says which part of the hidden skin is its own
P={"kombin_1":{"askili":([D+"askili",D+"aski"],"ust"),"p_dar":([D+"p_dar"],"alt")},
"kombin_2":{"p_bol":([D+"p_bol",D+"kemer_kahve",D+"kemer_kahve_toka"],"alt")},
"kombin_3":{"gomlek":([D+"gomlek",D+"dugme"],"ust"),"kalem":([D+"kalem",D+"ic_sort"],"alt"),"stiletto":(SH,"ayak")},
"kombin_4":{"bogazli":([D+"bogazli"],"ust"),"aline":([D+"aline",D+"ic_sort",D+"kemer_siyah",D+"kemer_siyah_toka"],"alt"),"cizme":(SH,"ayak")},
"kombin_5":{"tekkol":([D+"tekkol"],"ust")},"kombin_6":{"yirtmacli":([D+"yirtmacli",D+"ic_sort"],"elbise")},"kombin_7":{"sirt":([D+"sirt",D+"ic_sort"],"elbise"),"bant":(SH,"ayak")},"kombin_8":{"gogus":([D+"gogus",D+"ic_sort"],"elbise")},
"kombin_9":{"yelek":([D+"yelek",D+"dugme"],"ust"),"p_duz":([D+"p_duz"],"alt")},"kombin_10":{"ceket":([D+"ceket",D+"dugme"],"ust")},
"tenis":{"crop":([T+"Crop"],"ust"),"tenis":([T+"Etek",T+"Sort"],"alt"),"spor":([T+"Ayakkabi_L",T+"Ayakkabi_R"],"ayak"),"corap":([T+"Corap_L",T+"Corap_R"],"corap")},
"giydir":{"tisort":([G+"Tisort"],"ust"),"kot":([G+"Kot"],"alt")}}[F]
body=sc.objects["CC_Base_Body"]
def co(me): a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",a); return a.reshape(-1,3)
X=co(body.data)*.01; g=body.vertex_groups["giysi_altinda"].index; hid=np.array([any(x.group==g and x.weight>.5 for x in v.groups) for v in body.data.vertices]); bn=[v.name for v in body.vertex_groups]; armg={i for i,b in enumerate(bn) if any(k in b for k in("Upperarm","Forearm","Hand","Thumb","Index","Mid","Ring","Pinky","Clavicle","Elbow")) and "Toe" not in b}; isarm=np.array([sum(x.weight for x in v.groups if x.group in armg)>.4 for v in body.data.vertices]); z=X[:,2]
own={"ust":hid&((z>1.10)|isarm),"alt":hid&(z<1.172)&(z>{"kombin_4":.50,"tenis":.32}.get(F,.36))&~isarm,"elbise":hid&((z>.115)|isarm),"ayak":hid&(z<(.47 if F=="kombin_4" else .10))&~isarm,"corap":hid&(z>=.06)&(z<.30)&~isarm}
uv=body.data.uv_layers.active.data; info={}
def pictures(objs):
    out={}
    for m in {m for o in objs for m in o.data.materials if m}:
        b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None); d={}
        for k,s in(("renk","Base Color"),("normal","Normal")):
            i=b.inputs[s]
            if not i.links: d[k+"_deger"]=[round(x,4) for x in i.default_value]; continue
            n=i.links[0].from_node
            if n.type=="NORMAL_MAP": n=n.inputs["Color"].links[0].from_node if n.inputs["Color"].links else None
            if n and n.type=="TEX_IMAGE" and n.image:
                d[k]="".join(c if c.isalnum() else "_" for c in n.image.name); p=bpy.path.abspath(n.image.filepath); q=OUT+"doku/"+d[k]+".png"
                if not os.path.isfile(q): 
                    if n.image.packed_file or not os.path.isfile(p): n.image.file_format="PNG"; n.image.filepath_raw=q; n.image.save()
                    else: shutil.copyfile(p,q)
        d["puruz"]=round(b.inputs["Roughness"].default_value,3); d["parlak_deger"]=round(b.inputs["Specular IOR Level"].default_value,3); d["metal"]=round(b.inputs["Metallic"].default_value,2); out[m.name]=d
    return out
arm.data.pose_position="REST"; arm.animation_data.action=None; [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; vl.update()
def key(o,name,f):
    """a shape key from a function of the points (metres)"""
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    k=o.shape_key_add(name=name); k.value=0; w=np.array(o.matrix_world); a=np.empty(len(o.data.vertices)*3,np.float32); o.data.shape_keys.key_blocks[0].data.foreach_get("co",a); v=a.reshape(-1,3)@w[:3,:3].T+w[:3,3]; q=f(v.copy()); k.data.foreach_set("co",((q-w[:3,3])@np.linalg.inv(w[:3,:3]).T).astype(np.float32).ravel())
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
LIFT=.0674
# ---- the face, bent in space (the recipe of web/faces.js); each setting goes both ways, 1 is a clear change
O=lambda c,r,d=(0,0,0),k=(1,1,1),t=0:(c,r,d,k,t)
FACE={"Y_yuz_gen":[O((0,1.660,.02),(.4,.042,.4),k=(1.055,1,1))],"Y_yuz_uz":[O((0,1.60,.05),(.09,.045,.09),d=(0,-.0060,0))],"Y_cene_gen":[O((.05,1.625,.02),(.04,.026,.05),d=(.0075,0,0))],"Y_cene_ucu":[O((0,1.594,.065),(.024,.015,.035),d=(0,-.0035,.0035),k=(1.22,1,1))],"Y_elmacik":[O((.052,1.666,.05),(.022,.019,.028),d=(.0052,.0012,.0026))],
"Y_burun_gen":[O((0,1.660,.088),(.017,.013,.02),k=(1.27,1,1))],"Y_burun_ucu":[O((0,1.660,.090),(.014,.011,.016),d=(0,.0036,0))],"Y_burun_uz":[O((0,1.661,.090),(.015,.013,.018),d=(0,0,.0045))],"Y_burun_kemer":[O((0,1.688,.082),(.010,.014,.02),d=(0,0,.0036))],
"Y_agiz_gen":[O((0,1.633,.08),(.032,.011,.025),k=(1.13,1,1))],"Y_dudak":[O((0,1.6305,.08),(.030,.010,.025),d=(0,0,.0014),k=(1.02,1.34,1))],
"Y_goz_buy":[O((.032,1.6935,.055),(.019,.014,.035),k=(1.10,1.10,1.05))],"Y_goz_ara":[O((.032,1.6935,.055),(.019,.016,.035),d=(.0026,0,0))],"Y_goz_egim":[O((.032,1.6935,.055),(.019,.013,.035),t=.17)],
"Y_kas_yuk":[O((.034,1.717,.07),(.028,.009,.03),d=(0,.0042,0))],"Y_kas_egim":[O((.034,1.717,.07),(.028,.009,.03),t=.17)],"Y_kas_kalin":[O((.036,1.717,.065),(.030,.012,.035),k=(1,1.45,1))]}
def bent(v,L):
    g=np.where(v[:,0]<0,-1.,1.); a=v[:,0]*g; m=np.minimum(1,a/.012); y=v[:,2]; w=-v[:,1]; X,Y,Z=a.copy(),y.copy(),w.copy()
    for c,r,d,k,t in L: u,p,q=a-c[0],y-c[1],w-c[2]; e=np.exp(-.5*((u/r[0])**2+(p/r[1])**2+(q/r[2])**2))*(y>1.5)*smooth((1.765-y)/.035); X+=e*(d[0]*m+(k[0]-1)*(u*m if c[0] else a)); Y+=e*(d[1]+(k[1]-1)*p+t*u); Z+=e*(d[2]+(k[2]-1)*q)
    return np.stack([X*g,-Z,Y],1)
todo={}
if BEDEN:
    KEEP=["V_Open","V_Explosive","V_Dental_Lip","V_Tight_O","V_Wide","V_Affricate","Brow_Raise_Inner_L","Brow_Raise_Inner_R","Brow_Raise_Outer_L","Brow_Raise_Outer_R","Brow_Drop_L","Brow_Drop_R","Eye_Blink_L","Eye_Blink_R","Eye_Squint_L","Eye_Squint_R","Mouth_Smile_L","Mouth_Smile_R","Jaw_Open","V_Tight","V_Lip_Open","V_Tongue_up","V_Tongue_Raise","Mouth_Shrug_Lower"]+[n+s for n in("Brow_Compress","Eye_Wide","Nose_Sneer","Cheek_Raise","Cheek_Puff","Mouth_Frown","Mouth_Stretch","Mouth_Press","Mouth_Dimple","Mouth_Up_Upper","Mouth_Down_Lower") for s in("_L","_R")]; objs=[body]+[sc.objects[n] for n in("CC_Base_Eye","CC_Base_Tongue","Custom_Teeth","Female_Angled")]; flat=np.load(PO+"duz_ayak.npy"); key(body,"Duz_ayak",lambda v:flat); body.modifiers.remove(body.modifiers["Giysi_maske"])
    for o in objs:
        for k in list(o.data.shape_keys.key_blocks)[1:] if o.data.shape_keys else []:
            if k.name not in KEEP+["Duz_ayak"]: o.shape_key_remove(k)
    for o in objs:
        for n,L in FACE.items():
            if n=="Y_kas_kalin" and o.name!="Female_Angled": continue
            if n in("Y_dudak","Y_agiz_gen") and o.name in("Custom_Teeth","CC_Base_Tongue"): continue
            key(o,n,lambda v:bent(v,L))
    # the bare shoulders and arms twice as fine: their outline was a row of corners
    bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); ok={i for i in range(len(X)) if (isarm[i] and abs(X[i,0])<.62) or (abs(X[i,0])>.075 and 1.30<z[i]<1.545)}; E_=[e for e in bm.edges if e.verts[0].index in ok and e.verts[1].index in ok]; n0=len(bm.verts); bmesh.ops.subdivide_edges(bm,edges=E_,cuts=1,smooth=0.55,smooth_falloff="LINEAR" if False else "SMOOTH",use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(body.data); bm.free(); print("PC finer arms",n0,"->",len(body.data.vertices),"keys",len(body.data.shape_keys.key_blocks))
    todo["beden"]=objs;
else:
    for n,(L,kind) in P.items():
        L=[sc.objects[x] for x in L]; h=own[kind].copy(); poly={}
        if kind in("ust","elbise"):   # the arm is hidden only as far as the sleeve reaches
            q=np.concatenate([co(o.data)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3] for o in L])
            for s_ in "LR":
                a,b=[np.array(arm.matrix_world@arm.data.bones["CC_Base_%s_%s"%(s_,k)].head_local) for k in("Upperarm","Hand")]; ln=np.linalg.norm(b-a); ax=(b-a)/ln; far=lambda v:(lambda t:(t,np.linalg.norm(v-a-t[:,None]*ax,axis=1)))((v-a)@ax); t,d=far(q); m=(d<.10)&(t>.03)&(t<ln+.05)&(q[:,0]*b[0]>0); end=t[m].max() if m.any() else 0; t2,d2=far(X); cut=isarm&(X[:,0]*b[0]>0)&(t2>end-.034); print("PC sleeve",n,s_,round(float(end),3),"of",round(float(ln),3),"freed",int((h&cut).sum())); h&=~cut
        for p in body.data.polygons:
            if h[list(p.vertices)].any(): poly.setdefault(("Std_Skin_Head","Std_Skin_Body","Std_Skin_Arm","Std_Skin_Leg","Std_Nails","Std_Eyelash")[p.material_index],[]).append([[round(uv[l].uv[0],5),round(uv[l].uv[1],5)] for l in p.loop_indices])
        for o in L:
            for m in o.data.materials:
                if not m.name.startswith("W_"): m.name="W_"+m.name.split("AR_")[-1]
            [o.modifiers.remove(m) for m in list(o.modifiers) if m.type not in("ARMATURE",) and m.type!="DECIMATE" and not m.show_render]
            for k in list(o.data.shape_keys.key_blocks)[1:] if o.data.shape_keys else []:
                if k.name not in("Otur","Etek_otur"): o.shape_key_remove(k)
                else: k.name="Otur"
            if n in("p_bol","p_duz") and "kemer" not in o.name: key(o,"Duz_ayak",lambda v:v+np.c_[v[:,0]*0,v[:,0]*0,(LIFT-.004)*smooth((.42-v[:,2])/.40)])   # flat shoes: the leg ends higher
        info=pictures(L); todo[n]=L; json.dump(dict(tur=kind,malzeme=info,gizli=poly,ucgen=sum(len(p.vertices)-2 for o in L for p in o.data.polygons),alt=min(float((co(o.data)@np.array(o.matrix_world)[:3,:3].T)[:,2].min()) for o in L)),open(PO+n+".json","w")); print("PC",n,kind,"hidden polys",{k:len(v) for k,v in poly.items()},"mods",{m.type for o in L for m in o.modifiers},flush=True)
use={o for L in todo.values() for o in L}
for o in list(bpy.data.objects):
    if o is not arm and o not in use: bpy.data.objects.remove(o)
for o in use:
    if any(m.type=="MASK" for m in o.modifiers): print("PC mask left",o.name)
    w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy() if o.data.users>1 else o.data; o.data.transform(Matrix.Scale(100,4)@w,shape_keys=True); o.matrix_world=Matrix.Identity(4)
arm.scale=(1,1,1); vl.update(); sc.unit_settings.scale_length=.01
for o in use: o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
arm.data.pose_position="POSE"
for p in arm.pose.bones: p.matrix_basis.identity()
for n,L in todo.items():
    for x in sc.objects: x.select_set(False)
    for x in L: x.hide_set(False); x.select_set(True)
    arm.select_set(True); vl.objects.active=arm; f=PO+"P_%s.fbx"%n; bpy.ops.export_scene.fbx(filepath=f,object_types={"ARMATURE","MESH"},bake_anim=False,mesh_smooth_type="FACE",use_mesh_modifiers=False,use_tspace=False,use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,axis_forward="-Z",axis_up="Y",path_mode="STRIP",armature_nodetype="NULL"); print("PC done",n,os.path.getsize(f)//1000,"KB",flush=True)
