import sys;from PIL import Image
o=sys.argv[1];n=sys.argv[2];s=int(sys.argv[3]) if len(sys.argv)>3 else 640
im=Image.new('RGB',(s*4,s*2))
for k,(x,y) in dict(nz=(0,0),nx=(1,0),pz=(2,0),px=(3,0),py=(0,1),ny=(1,1)).items(): im.paste(Image.open(f'{o}/{n}_{k}.jpg').resize((s,s)),(x*s,y*s))
im.save(f'{o}/strip_{n}.jpg',quality=85)
