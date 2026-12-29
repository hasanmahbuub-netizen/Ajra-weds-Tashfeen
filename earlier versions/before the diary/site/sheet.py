import sys;from PIL import Image
f=sys.argv[2:];c=2 if len(f)>1 else 1;I=[Image.open(x) for x in f];w=960;h=int(w*I[0].height/I[0].width)
if I[0].height>I[0].width: c=len(f);w=440;h=int(w*I[0].height/I[0].width)
s=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for k,i in enumerate(I): s.paste(i.resize((w,h)),(k%c*w,k//c*h))
s.save(sys.argv[1],quality=85)
