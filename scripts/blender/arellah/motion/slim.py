def slim(sc,arm): # the shoe's collar sits closer to the ankle, inside the hem
    out=[]
    for s in "LR":
        o=sc.objects["AR_giysi_Ayakkabi_"+s]
        if o.get("ince"): continue
        c=arm.matrix_world@arm.data.bones["CC_Base_%s_Foot"%s].head_local; n=0
        for v in o.data.vertices:
            p=o.matrix_world@v.co; t=min(1,max(0,(p.z-.058)/.022)); t=t*t*(3-2*t)
            if t: p.x=c.x+(p.x-c.x)*(1-.24*t); p.y=c.y+(p.y-c.y)*(1-.24*t); v.co=o.matrix_world.inverted()@p; n+=1
        o["ince"]=1; o.data.update(); out.append(n)
    return out
