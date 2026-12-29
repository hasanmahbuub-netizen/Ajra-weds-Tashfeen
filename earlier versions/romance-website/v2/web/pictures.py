import json,os
from PIL import Image,ImageOps
S=[d for d in json.load(open('/mnt/project-files/romance-website/v2/photos.json')) if d['group'] in 'ABC']
R=dict(a=[4,1,2,3,0,6,22,9,13,15,24,18],b=[33,77,58,48,73,49,41,38,27,63],c=[11,17,8,10,23,16,21,5],d=[72,29,61,45,57,68,81,83,76,36,60,80,90,55])
O={}
for k,L in R.items():
    O[k]=[]
    for n,i in enumerate(L):
        m=Image.open(S[i]['path']); icc=m.info.get('icc_profile'); m.draft('RGB',(1800,1800)); m=ImageOps.exif_transpose(m).convert('RGB'); m.thumbnail((1400,1280),3); f=f'{k}{n}.webp'; m.save('/root/w/m/'+f,quality=80,icc_profile=icc,method=5); O[k].append(round(m.width/m.height,3))
        t=m.copy(); 
print(json.dumps(O))
