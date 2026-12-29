import sys;from PIL import Image
f=sys.argv[2:];im=[Image.open(x).convert('RGB') for x in f];h=im[0].height;S=Image.new('RGB',(sum(i.width for i in im),h));x=0
for i in im:S.paste(i,(x,0));x+=i.width
S.save(sys.argv[1])
