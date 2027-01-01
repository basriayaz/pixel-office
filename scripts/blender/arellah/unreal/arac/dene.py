"""Loose hair on trial: python3 dene.py yuru|otur outfit:hair:colour ... -> h_<trial>.png, one row per hair: four moments from the front, four from behind"""
import sys,os,subprocess; from PIL import Image
O=os.path.expanduser("~/Documents/Arellah/yapim/terzi/"); T=dict(yuru=("yuruyus_e",142,300,.29),otur=("oturma_e",102,290,.9),yazma=("yazma_e",100,300,.9)); m,z,d,g=T[sys.argv[1]]; R=[]
for x in sys.argv[2:]:
    h=x.split(":")[1]; row=Image.new("RGB",(8*300,375))
    for k,yaw in enumerate((40,150)):
        r=subprocess.run([sys.executable,"sekans.py",x,m,str(yaw),str(z),str(d),"4",str(g)],capture_output=True,text=True)
        if r.returncode or "Trace" in r.stdout: print(h,(r.stdout+r.stderr)[-300:])
        else: row.paste(Image.open(O+"f_sekans.png").resize((1200,375),Image.LANCZOS),(k*1200,0))
    row.save(O+"h_%s_%s.png"%(sys.argv[1],h)); R.append(row)
o=Image.new("RGB",(2400,375*len(R))); [o.paste(i,(0,375*k)) for k,i in enumerate(R)]; o.save(O+"h_%s.png"%sys.argv[1]); print(o.size)
