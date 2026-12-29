"""python3 sheet.py out.jpg columns width pictures...   a contact sheet for looking"""
import sys; from PIL import Image
o,c,w,*f=sys.argv[1:]; c=int(c); w=int(w); I=[Image.open(x).convert('RGB') for x in f]; I=[i.resize((w,int(w*i.height/i.width)),Image.LANCZOS) for i in I]; h=I[0].height
s=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for k,i in enumerate(I): s.paste(i,(k%c*w,k//c*h))
s.save(o,quality=88)
