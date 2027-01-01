import bpy
sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; arm=sc.objects["Armature"]; print("DE",arm.data.pose_position,arm.animation_data.action,arm.animation_data.use_nla,[t.name for t in arm.animation_data.nla_tracks],[ (a.name,tuple(a.frame_range),len(a.slots)) for a in bpy.data.actions if a.name.startswith("AR")])
act=bpy.data.actions["AR_oturma"]; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]
for f in(1,40,90): 
    sc.frame_set(f); print("DE",f,[(arm.matrix_world@arm.pose.bones["CC_Base_%s_Hand"%s].head).to_tuple(3) for s in "LR"],arm.pose.bones["CC_Base_L_Hand"].bone.length,arm.pose.bones["CC_Base_L_Forearm"].children[0].name)
print("DE",[(c.data_path[:60],len(c.keyframe_points)) for c in act.layers[0].strips[0].channelbags[0].fcurves if "L_Hand\"" in c.data_path or "L_Forearm\"" in c.data_path])
