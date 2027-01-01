import sys,os; from PIL import Image,ImageDraw,ImageFont
o,*N=sys.argv[1:]; d=os.path.dirname(o)+"/_b/"; ft=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",18); C=2; I=[[Image.open(d+"%s_%d.png"%(n,i)).convert("RGB") for i in range(6)] for n in N]; w,h=I[0][0].size; R=(len(N)+C-1)//C; s=Image.new("RGB",(w*6*C+10,h*R),"white")
for k,L in enumerate(I):
    x0,y=(k%C)*(w*6+10),(k//C)*h; [s.paste(i,(x0+j*w,y)) for j,i in enumerate(L)]; ImageDraw.Draw(s).text((x0+6,y+4),N[k],fill="white",font=ft,stroke_width=2,stroke_fill="black")
s.save(o); print(s.size)
