"""The photographs the films use, copied small into public/p (only on this Mac)."""
from PIL import Image, ImageOps
import os
S='../site/photos/'; ALL=[17,19,22,23,28,30,31,35,37,39,40,41,43,45,47,48,50,51,53,54,58,59,60,61,62,63,66,67,69,70,71,72,73,74,80,200,201,202,205,209,214,215,232,236,241,243,244,245,246,247,252,253,256,260,262,263,266,267,268,270,275,276,280,283,294,297,298,301,302,303,308,313,314,322,323,329,330,331,340,341,343,344,345,346,347,348,349,350,360,370,13,109,2,14,77]
for n in ALL:
    d=f'public/p/{n:03d}.jpg'
    if not os.path.exists(d): i=ImageOps.exif_transpose(Image.open(f'{S}{n:03d}.jpg')).convert('RGB'); i.thumbnail((1500,1500)); i.save(d,quality=88)
import json; json.dump({n:round((lambda s:s[0]/s[1])(Image.open(f'public/p/{n:03d}.jpg').size),3) for n in ALL},open('src/ratios.json','w'))
