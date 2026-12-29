# a round alpana: Bengali floor painting of petals, leaves and dots, in the colours of the real court
from PIL import Image,ImageDraw
import math
N=2400;S=2;im=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(im);c=N/2;R=N/2-8
W=(238,226,204,255);RD=(168,44,34,255);GR=(28,96,74,255);YL=(222,160,52,255);BL=(34,62,104,255)
def ring(r0,r1,col):
  r0*=R;r1*=R;d.ellipse([c-r1,c-r1,c+r1,c+r1],fill=col);d.ellipse([c-r0,c-r0,c+r0,c+r0],fill=(0,0,0,0))
def petal(a,r0,r1,w,col,line=None):
  P=[]
  for s in(1,-1):
    for i in range(25):
      t=i/24 if s==1 else 1-i/24;r=(r0+(r1-r0)*t)*R;o=s*w*R*math.sin(math.pi*t**.8)*(1-.25*t);P.append((c+r*math.cos(a)-o*math.sin(a),c+r*math.sin(a)+o*math.cos(a)))
  d.polygon(P,fill=col);
  if line:d.line(P+[P[0]],fill=line,width=9,joint='curve')
def dots(n,r,s,col,off=0):
  for i in range(n):
    a=2*math.pi*(i+off)/n;x,y=c+r*R*math.cos(a),c+r*R*math.sin(a);d.ellipse([x-s,y-s,x+s,y+s],fill=col)
ring(.955,1.,W);ring(.90,.945,RD)
for i in range(36):petal(2*math.pi*i/36,.80,.895,.030,W if i%2 else YL)
ring(.775,.795,W)
for i in range(18):petal(2*math.pi*i/18,.53,.77,.058,GR if i%2 else RD,W)
for i in range(18):petal(2*math.pi*i/18,.60,.73,.022,YL if i%2 else W)
dots(18,.755,13,W,.5);ring(.500,.522,W);ring(.455,.49,BL);dots(48,.472,9,W)
for i in range(12):petal(2*math.pi*i/12,.20,.445,.062,RD,W)
for i in range(12):petal(2*math.pi*(i+.5)/12,.25,.445,.034,GR,W)
for i in range(12):petal(2*math.pi*i/12,.25,.39,.020,W)
ring(.175,.195,W);d.ellipse([c-.165*R,c-.165*R,c+.165*R,c+.165*R],fill=YL)
for i in range(8):petal(2*math.pi*i/8,.03,.155,.030,RD,W)
im.resize((1600,1600),Image.LANCZOS).save('/root/b/alpana.png')
