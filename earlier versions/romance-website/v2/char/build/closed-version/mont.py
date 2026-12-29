import sys
from PIL import Image
o=sys.argv[1];n=int(sys.argv[2]);I=[Image.open(f).convert('RGB') for f in sys.argv[3:]];w,h=I[0].size
S=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for i,m in enumerate(I):S.paste(m.resize((w,h)),(i%n*w,i//n*h))
S.save(o,quality=90)
