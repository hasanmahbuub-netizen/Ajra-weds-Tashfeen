import json,os
from PIL import Image,ImageOps
D=json.load(open('/mnt/project-files/romance-website/v2/photos.json'))
def load(p,box=None,px=None):
    m=Image.open(p); m.draft('RGB',(1600,1600)); m=ImageOps.exif_transpose(m).convert('RGB'); return m
def cover(m,w,h,fy=.42):
    r=max(w/m.width,h/m.height); m=m.resize((round(m.width*r)+1,round(m.height*r)+1),3)
    x=(m.width-w)//2; y=int((m.height-h)*fy); return m.crop((x,y,x+w,y+h))
idx={}
for room in(1,2):
    k=0
    for d in D:
        if d.get('slide_room')==room:
            m=load(d['path']);c=d['slide_crop_4x3'];m=m.crop((int(c[0]*m.width),int(c[1]*m.height),int(c[2]*m.width),int(c[3]*m.height))).resize((1024,768),3)
            m.save(f'tex/slide{room}_{k}.jpg',quality=90);k+=1
    print(room,k)
n=0
for d in D:
    if d['group'] in 'BC' or (d['group']=='A' and not d.get('slide_room')):
        m=load(d['path']); m.thumbnail((640,640),3); m.save(f'tex/print_{n:03d}.jpg',quality=88); idx[n]=dict(file=d['file'],a=round(m.width/m.height,4),group=d['group'],q=d['quality']); n+=1
print('prints',n)
W=[d for d in D if d['group']=='wall']; print(len(W))
for a in range(5):
    S=Image.new('RGB',(2048,2048))
    for i in range(64):
        j=a*64+i
        S.paste(cover(load(W[(j*89)%len(W)]['path']),256,256),(i%8*256,i//8*256))
    S.save(f'tex/wall_{a}.jpg',quality=88)
load('/mnt/project-files/couple-photos/WhatsApp Image 2026-12-26 at 23.42.29 (2).jpeg').save('tex/final.jpg',quality=93)
json.dump(idx,open('tex/prints.json','w'))
