import sys; from PIL import Image
Y=__import__("os").path.expanduser("~/Documents/Arellah/yapim/terzi/"); ns=sys.argv[1].split(); v=sys.argv[2:]; n=(len(ns)+1)//2; w=1440//len(v); h=w*640//520; o=Image.new("RGB",(2880,h*n))
for i,k in enumerate(ns):
    for c,x in enumerate(v): o.paste(Image.open(f"{Y}c_{k}_{x}.png").convert("RGB").resize((w,h)),((i//n)*1440+c*w,(i%n)*h))
o.save(Y+"sac.png"); print(o.size)
