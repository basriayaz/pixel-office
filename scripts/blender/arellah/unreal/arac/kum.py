"""counts bright specks beside her head in ku_*.png and puts crops side by side"""
from PIL import Image,ImageFilter,ImageChops,ImageStat
import glob
N=sorted(glob.glob("ku_*.png")); T={}
for n in N:
    im=Image.open(n).convert("L"); w,h=im.size; im=im.crop((int(w*.62),int(h*.02),w,int(h*.27))); d=ImageChops.subtract(im,im.filter(ImageFilter.MedianFilter(5))).histogram(); T.setdefault(n[3:-6],[]).append((sum(d[8:]),round(ImageStat.Stat(im).mean[0],1)))
for k,v in T.items(): print(k,"specks, brightness",v)
o=Image.new("RGB",(len(T)*480,960))
for i,k in enumerate(T):
    x=Image.open("ku_%s_2.png"%k).convert("RGB"); w,h=x.size; o.paste(x.crop((int(w*.5),int(h*.05),int(w*.5)+480,int(h*.05)+480)),(i*480,0)); o.paste(x.resize((600,480)).crop((60,0,540,480)),(i*480,480))
o.save("v.png")
