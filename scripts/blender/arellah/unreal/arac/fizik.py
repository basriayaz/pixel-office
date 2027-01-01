"""Collision capsules for the hair: made once from her body, given to the scalp mesh the strands hang on."""
from al_ortak import *
print(go('''S=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); m=unreal.load_asset("/Game/Arellah/SK_Plaza_06"); p=S.create_physics_asset(m,True); d=unreal.load_asset("/Game/Arellah/Sac/SK_Sac_dip"); q=m.get_editor_property("physics_asset"); d.set_editor_property("physics_asset",q); [str(p)[:100],str(d.get_editor_property("physics_asset"))[:100]]'''))
