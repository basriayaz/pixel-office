import sys; from PIL import Image
Y=__import__("os").path.expanduser("~/Documents/Arellah/yapim/terzi/"); I=[Image.open(Y+k+".png") for k in sys.argv[2:]]; o=Image.new("RGB",(max(i.width for i in I),sum(i.height for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height
o.save(Y+sys.argv[1]+".png")
