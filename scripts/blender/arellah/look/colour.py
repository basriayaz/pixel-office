# Hair, brow and eye colour for Arellah. colour(hair, eye) re-tints her own textures; colour("platin","asil") brings the originals back.
import bpy
HAIR={ # root, tip, brow
 "kumral":("#43332a","#80685a","#6b5548"),"kahve":("#24150e","#4d2f1f","#46332a"),"siyah":("#0b0909","#1f1a18","#352c28"),
 "kizil":("#4a261a","#8f523a","#75503f"),"bal":("#83705a","#cdb594","#8f7762"),"platin":None}
EYE={"kahve":("#1d0f07","#7a4a24"),"ela":("#2a2411","#97783a"),"mavi":("#122a42","#7fa9cc"),"yesil":("#1c2c1c","#7f9a68"),"gri":("#23292e","#9aa6ae"),"asil":None}
def lin(h): return (*[(lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5)],1)
def group(name,build):
    g=bpy.data.node_groups.get(name)
    if g: return g
    g=bpy.data.node_groups.new(name,"ShaderNodeTree"); g.use_fake_user=True; build(g); return g
def tools(g):
    def N(k,**p):
        n=g.nodes.new("ShaderNode"+k)
        for a,b in p.items(): setattr(n,a,b)
        return n
    def f(op,*a):
        n=N("Math",operation=op)
        for i,v in enumerate(a):
            if hasattr(v,"node"): g.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def mix(t,a,b,mode="MIX"):
        n=N("Mix",data_type="RGBA",blend_type=mode)
        for i,v in((0,t),(6,a),(7,b)):
            if hasattr(v,"node"): g.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[2]
    return N,f,mix
def io(g):
    s=g.interface.new_socket("Doku",in_out="INPUT",socket_type="NodeSocketColor"); g.interface.new_socket("Renk",in_out="OUTPUT",socket_type="NodeSocketColor"); return g.nodes.new("NodeGroupInput").outputs[0],g.nodes.new("NodeGroupOutput").inputs[0]
def hair_g(g):
    N,f,mix=tools(g); src,out=io(g); L=g.links.new; uv=N("TexCoord").outputs["UV"]; m=N("Mapping"); L(uv,m.inputs[0]); m.inputs["Scale"].default_value=(260,2.5,1); n=N("TexNoise"); n.inputs["Scale"].default_value=1; n.inputs["Detail"].default_value=3; L(m.outputs[0],n.inputs[0])
    s=N("SeparateXYZ"); L(uv,s.inputs[0]); a=N("RGB",name="Dip",label="Saç dibi"); b=N("RGB",name="Uc",label="Saç ucu"); t=f("ADD",f("MULTIPLY",f("SUBTRACT",n.outputs[0],.5),1.7),f("SUBTRACT",.95,f("MULTIPLY",s.outputs[1],.75))); c=N("Clamp"); L(t,c.inputs[0])
    L(mix(1.,mix(c.outputs[0],a.outputs[0],b.outputs[0]),src,"MULTIPLY"),out)
def brow_g(g): N,f,mix=tools(g); src,out=io(g); a=N("RGB",name="Kas",label="Kaş"); g.links.new(mix(1.,a.outputs[0],src,"MULTIPLY"),out)
def eye_g(g):
    N,f,mix=tools(g); src,out=io(g); L=g.links.new; uv=N("TexCoord").outputs["UV"]; d=N("VectorMath",operation="DISTANCE"); L(uv,d.inputs[0]); d.inputs[1].default_value=(.5,.5,0); r=N("MapRange",interpolation_type="SMOOTHSTEP"); L(d.outputs["Value"],r.inputs[0])
    for i,v in((1,.120),(2,.150),(3,1.),(4,0.)): r.inputs[i].default_value=v
    bw=N("RGBToBW"); L(src,bw.inputs[0]); lum=N("MapRange"); L(bw.outputs[0],lum.inputs[0]); lum.inputs[1].default_value=.02; lum.inputs[2].default_value=.42
    dk=N("RGB",name="Koyu",label="İris koyu"); lt=N("RGB",name="Acik",label="İris açık"); iris=mix(lum.outputs[0],dk.outputs[0],lt.outputs[0]); pup=N("MapRange",interpolation_type="SMOOTHSTEP"); L(d.outputs["Value"],pup.inputs[0]); pup.inputs[1].default_value=.046; pup.inputs[2].default_value=.058
    iris=mix(pup.outputs[0],(.002,.002,.002,1),iris); sc=mix(f("MULTIPLY",bw.outputs[0],1.),(.30,.22,.20,1),(.80,.76,.73,1)); L(mix(r.outputs[0],sc,iris),out)
def wire(m,g):
    t=m.node_tree; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); s=b.inputs["Base Color"]; old=s.links[0].from_node if s.links else None; tex=old
    if old and old.type=="GROUP": tex=old.inputs[0].links[0].from_node; t.nodes.remove(old)
    if g: n=t.nodes.new("ShaderNodeGroup"); n.node_tree=g; n.location=(b.location.x-220,b.location.y); t.links.new(tex.outputs["Color"],n.inputs[0]); t.links.new(n.outputs[0],s)
    else: t.links.new(tex.outputs["Color"],s)
    return b
def colour(hair,eye):
    sc=bpy.data.scenes["Arellah"]; mats={m for o in sc.objects if o.type=="MESH" and not o.name.startswith("AR_") for m in o.data.materials if m}; H,E=HAIR[hair],EYE[eye]
    hg,bg,eg=group("AR_sac",hair_g),group("AR_kas",brow_g),group("AR_goz",eye_g)
    if H: hg.nodes["Dip"].outputs[0].default_value=lin(H[0]); hg.nodes["Uc"].outputs[0].default_value=lin(H[1]); bg.nodes["Kas"].outputs[0].default_value=lin(H[2])
    if E: eg.nodes["Koyu"].outputs[0].default_value=lin(E[0]); eg.nodes["Acik"].outputs[0].default_value=lin(E[1])
    for m in mats:
        if m.name.startswith("Hair_Transparency"): wire(m,hg if H else None)
        elif m.name=="Female_Angled_Transparency": wire(m,bg if H else None)
        elif m.name=="Scalp_Transparency": wire(m,bg if H else None)
        elif m.name.startswith(("Std_Eye_","Std_Cornea_")): wire(m,eg if E else None)
