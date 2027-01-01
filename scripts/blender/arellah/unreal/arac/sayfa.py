"""One sheet of trial pictures: python3 sayfa.py PREFIX COLUMNS WIDTH [x0 y0 x1 y1 as parts] -> v.png"""
import sys,glob,os; from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.expanduser("~/Documents/Arellah/unreal/ArellahOda/Saved/Deneme")); p,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); b=[float(x) for x in sys.argv[4:8]] or [0,0,1,1]; F=sorted((f for f in glob.glob(p+"*.png")),key=os.path.getmtime); I=[]; ft=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",15)
for f in F: i=Image.open(f).convert("RGB"); W,H=i.size; i=i.crop((int(W*b[0]),int(H*b[1]),int(W*b[2]),int(H*b[3]))); i=i.resize((w,int(i.height*w/i.width)),Image.LANCZOS); ImageDraw.Draw(i).text((5,4),f[len(p):-4].strip("_"),fill="white",font=ft,stroke_width=2,stroke_fill="black"); I.append(i)
h=I[0].height; o=Image.new("RGB",(w*c,h*((len(I)+c-1)//c))); [o.paste(i,((k%c)*w,(k//c)*h)) for k,i in enumerate(I)]; o.save("v.png"); print(len(I),o.size)
