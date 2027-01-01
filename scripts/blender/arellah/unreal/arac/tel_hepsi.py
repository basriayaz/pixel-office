"""Every strand hairstyle into Unreal, both layers: import, detail levels, physics, binding, save. python3 tel_hepsi.py"""
from tel_unreal import *
# The bindings are made once, at the end: Unreal gives a deleted name back with a number behind it. Close the editor and remove Content/Arellah/Tel/B_*.uasset before running this.
kes=lambda src:src[:src.index("if E.does_asset_exist(p): E.delete_asset(p)")]+"n"
AL=kes(AL); FIZIK=kes(FIZIK); BAG=BAG.replace("if E.does_asset_exist(p): E.delete_asset(p)","")
N="uzunduz dalgali lob kutkisa yuksekat alcakat alcaktopuz dagiktopuz yarimtoplu perdekahkul kivircik pixie".split(); OYNAR="uzunduz dalgali lob yuksekat yarimtoplu perdekahkul kivircik".split(); bad=[]
def yap(src,n):
    r=go(src)
    if "Traceback" in r or "rror" in r[:60]: bad.append((n,r[:200]))
    return r
for n in N:
    for k in(n,n+"_tuy"): yap(AL%(k,"90","1,-1,1"),k); yap(KADEME%k,k)
    if n in OYNAR: yap(FIZIK%(n,repr(SERT.get(n,(.10,.4)))),n)
    for k in(n,n+"_tuy"): yap(BAG%k,k)
print(go('''U=unreal.EditorLoadingAndSavingUtils; U.save_dirty_packages(True,True); out=[]
for n in %r:
    for k in(n,n+"_tuy"):
        a=unreal.load_asset("/Game/Arellah/Tel/G_"+k); b=unreal.load_asset("/Game/Arellah/Tel/B_"+k); out.append([k,a.get_editor_property("hair_groups_info")[0].get_editor_property("num_curves") if a else None,bool(b) and b.get_editor_property("groom")==a if b else None,len(a.get_editor_property("hair_groups_lod")[0].get_editor_property("lo_ds")),a.get_editor_property("hair_groups_physics")[0].get_editor_property("solver_settings").get_editor_property("enable_simulation")])
[len(U.get_dirty_content_packages()),out]'''%N)); print("bad",bad)
