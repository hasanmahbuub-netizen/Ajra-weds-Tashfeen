import mediapipe as mp,glob,numpy as np,cv2,pickle
from mediapipe.tasks import python as P;from mediapipe.tasks.python import vision as Vn
from PIL import Image,ImageOps
o=Vn.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='m/face.task'),num_faces=6,min_face_detection_confidence=.4,output_facial_transformation_matrixes=True,output_face_blendshapes=True)
L=Vn.FaceLandmarker.create_from_options(o)
out=[]
fs=sorted(glob.glob('/mnt/project-files/couple-photos/*.jpeg'))
for i,f in enumerate(fs):
    im=np.array(ImageOps.exif_transpose(Image.open(f)).convert('RGB'));h,w=im.shape[:2]
    # tiles too, for small faces
    seen=[]
    s0=min(h,w)
    wins=[(0,0,w,h)]+[(int(x),int(y),int(s),int(s)) for s in(s0*.75,s0*.45) for x in np.arange(0,w-s+1,s*.5) for y in np.arange(0,h-s+1,s*.5)]
    for x,y,a,b in wins:
        c=im[y:y+b,x:x+a].copy();sc=min(3,1024/max(c.shape[:2]));c=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
        r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=c))
        for k,fl in enumerate(r.face_landmarks):
            p=np.array([(q.x*a+x,q.y*b+y,q.z*a) for q in fl]);ce=p.mean(0)[:2];sz=np.ptp(p[:,0])
            if any(np.linalg.norm(ce-q['c'])<.5*sz for q in seen):continue
            M=r.facial_transformation_matrixes[k];e=np.degrees([np.arctan2(-M[2,0],np.hypot(M[2,1],M[2,2])),np.arctan2(M[2,1],M[2,2]),np.arctan2(M[1,0],M[0,0])])
            d=dict(i=i,f=f,c=ce,size=sz,p=p,yaw=e[0],pitch=e[1],roll=e[2],bs={b.category_name:b.score for b in r.face_blendshapes[k]});seen.append(d)
    out+=seen
    print(i,w,h,[(int(d['size']),int(d['yaw']),int(d['pitch'])) for d in seen],flush=True)
pickle.dump(out,open('lm.pkl','wb'))
# sheet
T=170;n=len(out);C=10;S=Image.new('RGB',(T*C,(T+14)*((n+C-1)//C)))
from PIL import ImageDraw
D=ImageDraw.Draw(S)
for k,d in enumerate(out):
    im=ImageOps.exif_transpose(Image.open(d['f'])).convert('RGB');s=d['size']*.95;x,y=d['c'];S.paste(im.crop((int(x-s),int(y-s),int(x+s),int(y+s))).resize((T,T)),((k%C)*T,(k//C)*(T+14)));D.text(((k%C)*T+3,(k//C)*(T+14)+T),f"{k} ph{d['i']} {int(d['size'])}px y{int(d['yaw'])}",fill='white')
S.save('lm.jpg')
