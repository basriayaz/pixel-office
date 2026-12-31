def feet(sc): # the skin inside the shoes is not drawn
    b=sc.objects["CC_Base_Body"]; ids=[v.index for v in b.data.vertices if (b.matrix_world@v.co).z<.10]; b.vertex_groups["giysi_altinda"].add(ids,1,"REPLACE"); return len(ids)
