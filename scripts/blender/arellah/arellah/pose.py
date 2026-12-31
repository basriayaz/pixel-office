import bpy
from mathutils import Vector as V, Matrix, Quaternion
sc=bpy.data.scenes["Arellah"]; arm=sc.objects["Armature"]; body=sc.objects["CC_Base_Body"]; PB=lambda n:arm.pose.bones["CC_Base_"+n]
def reset():
    for p in arm.pose.bones: p.matrix_basis=Matrix()
    bpy.context.view_layer.update()
def turn(n,q):
    p=PB(n); A=arm.matrix_world; w=A@p.matrix; h=w.translation.copy(); w=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@w; p.matrix=A.inverted()@w; bpy.context.view_layer.update()
def at(n): return (arm.matrix_world@PB(n).matrix).translation
def aim(n,ch,d): turn(n,(at(ch)-at(n)).rotation_difference(V(d)))
def spin(n,ax,deg): import math; turn(n,Quaternion(V(ax).normalized(),math.radians(deg)))
def face(**k):
    for o in sc.objects:
        if o.type=="MESH" and o.data.shape_keys:
            for b in o.data.shape_keys.key_blocks[1:]: b.value=k.get(b.name,0)
def fingers(s,deg):
    for p in arm.pose.bones:
        if s+"_" in p.name and any(k in p.name for k in ("Index","Mid","Ring","Pinky")): 
            sd=1 if s=="L" else -1; ax=(at(s+"_Hand")-at(s+"_Forearm")).normalized().cross(V((-sd,0,0))); turn(p.name.replace("CC_Base_",""),Quaternion(ax.normalized(),__import__("math").radians(deg)))
def relaxed():
    reset(); face(Mouth_Smile_L=.45,Mouth_Smile_R=.45,Eye_Squint_L=.15,Eye_Squint_R=.15)
    for s,k in (("L",1),("R",-1)):
        spin(s+"_Clavicle",(0,1,0),k*6); aim(s+"_Upperarm",s+"_Forearm",(k*.24,.03,-.97)); aim(s+"_Forearm",s+"_Hand",(k*.13,-.20,-.97)); fingers(s,9)
    spin("Head",(0,1,0),4); spin("Head",(0,0,1),-6)
def walk():
    relaxed()
    aim("L_Thigh","L_Calf",(.0,-.42,-.9)); aim("L_Calf","L_Foot",(-.02,-.10,-1)); aim("R_Thigh","R_Calf",(.0,.22,-.97)); aim("R_Calf","R_Foot",(0,.62,-.78))
    aim("R_Upperarm","R_Forearm",(-.2,-.38,-.9)); aim("R_Forearm","R_Hand",(-.05,-.75,-.66)); aim("L_Upperarm","L_Forearm",(.22,.35,-.9)); aim("L_Forearm","L_Hand",(.1,.12,-1))
def wave():
    relaxed(); spin("R_Clavicle",(0,1,0),14); aim("R_Upperarm","R_Forearm",(-.86,-.2,.42)); aim("R_Forearm","R_Hand",(-.15,-.25,.95))
def sit():
    relaxed()
    for s,k in (("L",1),("R",-1)): aim(s+"_Thigh",s+"_Calf",(k*.08,-.98,-.12)); aim(s+"_Calf",s+"_Foot",(0,-.05,-1)); aim(s+"_Upperarm",s+"_Forearm",(k*.16,-.35,-.92)); aim(s+"_Forearm",s+"_Hand",(-k*.08,-.95,.05))
