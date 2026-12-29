import sys;from PIL import Image
fs=sys.argv[2:];a=[Image.open(f) for f in fs];w,h=a[0].size;k=2;s=Image.new('RGB',(w*k,h*((len(a)+1)//2)))
for i,x in enumerate(a):s.paste(x.resize((w,h)),((i%2)*w,(i//2)*h))
s.save(sys.argv[1])
