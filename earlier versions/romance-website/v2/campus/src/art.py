# Hand-painted festival artwork: alpona for the paving and steps, folk masks, painted trays, lettering, kites
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random,numpy as np
T='/tmp/w/tex/';pi=math.pi
RED,WHI,YEL,BLK,GRN,BLU,ORG,MAG='#C4161C','#F6F1E4','#F3B61F','#141213','#2F7D3B','#2467A8','#EA6A1E','#C42B74'
class C:
  def __init__(s,w,h,bg=(0,0,0,0),ss=2):s.w,s.h,s.k=w,h,ss;s.im=Image.new('RGBA',(w*ss,h*ss),bg);s.d=ImageDraw.Draw(s.im);s.ox=s.oy=0;s.a=0;s.sc=1.
  def at(s,x,y,a=0,sc=1.):s.ox,s.oy,s.a,s.sc=x,y,a,sc;return s
  def T(s,p):
    c,q=math.cos(s.a),math.sin(s.a);return [((s.ox+(x*c-y*q)*s.sc)*s.k,(s.oy+(x*q+y*c)*s.sc)*s.k) for x,y in p]
  def poly(s,p,f):s.d.polygon(s.T(p),fill=f)
  def line(s,p,f,w):
    P=s.T(p);W=w*s.k*s.sc;s.d.line(P,fill=f,width=max(1,int(W)),joint='curve');r=W/2
    for x,y in(P[0],P[-1]):s.d.ellipse((x-r,y-r,x+r,y+r),fill=f)
  def dot(s,x,y,r,f,ry=None):
    s.poly([(x+r*math.cos(t*pi/16),y+(ry or r)*math.sin(t*pi/16)) for t in range(32)],f)
  def ring(s,x,y,r,w,f):
    n=max(48,int(r));P=[(x+r*math.cos(t*2*pi/n),y+r*math.sin(t*2*pi/n)) for t in range(n+2)];s.line(P,f,w)
  def out(s):return s.im.resize((s.w,s.h),Image.LANCZOS)
def petal(L,W,tip=1.,n=18):   # base at origin, pointing +y
  a=[(W*math.sin(pi*t/n)**.8*(1-.25*t/n),L*t/n) for t in range(n+1)];return a+[(-x,y) for x,y in a[::-1]]
def sc(p,k,dy=0):return [(x*k,y*k+dy) for x,y in p]
def kolka(R,n=40):            # paisley, round end at origin, tail curling to +y
  o=[]
  for i in range(n+1):
    t=i/n;a=-pi*.5+(-1)*pi*1.0*0;ang=pi+pi*t;o.append((R*math.cos(ang),R*math.sin(ang)))
  r=[(R*(1-t)**.9+R*.55*math.sin(pi*t)*t+R*.35*t,R*2.3*t) for t in np.linspace(0,1,24)];l=[(-R*(1-t)**1.1+R*.75*t**2+R*.35*t**3*0-0.0,R*2.3*t) for t in np.linspace(0,1,24)]
  r[-1]=l[-1]=(R*.75,R*2.3);return o+r+l[::-1]
def drawkolka(c,R,a,b,d):
  c.poly(kolka(R),a);c.poly(sc(kolka(R),.74,R*.06),b);c.poly(sc(kolka(R),.48,R*.05),d);c.dot(0,0,R*.2,a)
def wear(im,seed=0,amt=.55):  # brush streaks and rubbed paint in alpha only
  r=np.random.default_rng(seed);w,h=im.size;n=np.zeros((h,w),np.float32)
  for s,k in((8,.35),(32,.4),(128,.25)):n+=k*np.asarray(Image.fromarray((r.random((h//s+2,w//s+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
  a=np.asarray(im.getchannel('A'),np.float32);a*=np.clip(1.25-amt*np.clip((n-.42)*4,0,1.2),.25,1);im.putalpha(Image.fromarray(np.clip(a,0,255).astype(np.uint8)));return im
def bleed(im):                # paint color continues under the clear parts so edges stay clean
  rgb=im.convert('RGBA');b=rgb.copy()
  for r in(3,9,30):b2=b.filter(ImageFilter.BoxBlur(r));A=np.asarray(b2,np.float32);b2=Image.fromarray(np.dstack([np.clip(A[...,:3]/np.maximum(A[...,3:],1)*1,0,1)*255,A[...,3]]).astype(np.uint8)) if 0 else b2;break
  return rgb
def medal():
  S=4096;c=C(S,S,ss=1);m=S/2;U=S/2/100   # units: % of radius
  def rot(n,off,fn):
    for i in range(n):c.at(m,m,2*pi*(i+off)/n,U);fn(i)
  c.at(m,m,0,U)
  rot(36,0,lambda i:(c.at(m+92*U*math.cos(2*pi*i/36),m+92*U*math.sin(2*pi*i/36),2*pi*i/36-pi/2,U),c.poly(petal(8,3.4),WHI),c.poly(sc(petal(8,3.4),.55,1.2),RED)))
  c.at(m,m,0,U);c.ring(0,0,91,1.4,RED);c.ring(0,0,88.2,1.2,WHI);rot(72,.5,lambda i:c.dot(0,85,.85,WHI if i%2 else YEL));c.at(m,m,0,U);c.ring(0,0,81.6,1.,WHI)
  def pais(i):
    a=2*pi*i/16;c.at(m+63*U*math.cos(a),m+63*U*math.sin(a),a-pi/2,U);drawkolka(c,6.6,WHI,RED,YEL)
    for q in range(9):t=pi+pi*q/8;c.dot(8.9*math.cos(t),8.9*math.sin(t),.65,WHI)
  rot(16,0,pais)
  def vine(i):
    c.line([(0,58),(1.8,63),(-.6,69),(1.6,75),(0,79.5)],WHI,.7)
    for y,sg in((62,1),(66,-1),(70,1),(74,-1)):
      b=c.a,c.ox,c.oy;ax=c.T([(0,y)])[0];c.at(ax[0],ax[1],b[0]-sg*.9,U);c.poly(petal(4.2,1.2),GRN if i%2 else WHI);c.at(m,m,b[0],U)
    c.dot(0,80,1.5,YEL)
  rot(16,.5,vine)
  c.at(m,m,0,U);c.ring(0,0,53.5,2.4,RED);c.ring(0,0,50.8,.9,WHI);c.ring(0,0,56.4,.9,WHI);rot(48,0,lambda i:c.dot(0,53.5,.8,WHI))
  rot(16,.5,lambda i:(c.poly(sc(petal(24,5.6),1,26),WHI),c.poly(sc(petal(19,4.),1,28),RED),c.poly(sc(petal(11,2.),1,31),YEL)))
  rot(16,0,lambda i:(c.line([(0,28),(0,46)],WHI,.8),c.dot(0,47,1.4,YEL)))
  c.at(m,m,0,U);c.dot(0,0,27.5,WHI);c.dot(0,0,25.6,RED);rot(24,0,lambda i:c.dot(0,23,.9,WHI));rot(12,0,lambda i:(c.poly(sc(petal(12,3.),1,8),WHI),c.poly(sc(petal(8,1.7),1,9.5),YEL)));c.at(m,m,0,U);c.dot(0,0,8.4,WHI);c.dot(0,0,6.4,RED);rot(8,0,lambda i:c.poly(petal(5.4,1.4),WHI));c.at(m,m,0,U);c.dot(0,0,1.8,YEL)
  wear(c.out(),1).save(T+'alpona_round.png')
def band():   # repeats every 2 tiles in x; 4 m long, 1 m wide
  W,H=2048,512;c=C(W,H,ss=2);U=H/100
  def base(y0,y1,f):c.at(0,0,0,U);c.poly([(-5,y0),(405,y0),(405,y1),(-5,y1)],f)
  base(4,7,WHI);base(93,96,WHI);base(9,13,RED);base(87,91,RED)
  for i in range(41):
    for y in(17.5,82.5):c.at(i*10*U,y*U,0,U);c.dot(0,0,1.5,WHI if i%2 else YEL)
  P=[(x,50+17*math.sin(2*pi*x/100)) for x in range(-10,411,2)];c.at(0,0,0,U);c.line(P,WHI,2.4)
  for i in range(-1,5):
    for k,sg in((25,1),(75,-1)):
      x=i*100+k;c.at(x*U,(50-9*sg)*U,0 if sg>0 else pi,U)
      for q in range(8):c.a=(q+.5)*pi/4;c.poly(petal(15,4.2),RED);c.poly(sc(petal(15,4.2),.55,2),WHI)
      c.dot(0,0,4.2,YEL);c.dot(0,0,1.8,RED)
    for x,a in((8,.6),(42,2.4),(58,-2.4+pi*2),(92,-.6)):
      xx=i*100+x;c.at(xx*U,(50+17*math.sin(2*pi*xx/100))*U,a+(pi if x in(8,42) else 0),U);c.poly(petal(15,3.6),WHI);c.poly(sc(petal(15,3.6),.6,2.5),GRN)
  wear(c.out(),2,.45).save(T+'alpona_band.png')
def border():  # corner fan for the lane edges, 2 m half-round
  S=1024;c=C(S,S//2,ss=2);U=S/200
  for i in range(13):
    a=-pi/2+pi*i/12;c.at(S/2,S/2,a+pi,U);c.poly(sc(petal(34,9),1,62),RED);c.poly(sc(petal(26,6),1,64),WHI);c.poly(sc(petal(13,2.6),1,68),YEL)
  c.at(S/2,S/2,0,U);c.dot(0,0,61,WHI);c.dot(0,0,57,RED);
  for i in range(19):a=pi+pi*i/18;c.at(S/2,S/2,0,U);c.dot(51*math.cos(a),51*math.sin(a),2,WHI)
  for i in range(9):c.at(S/2,S/2,pi/2+pi*i/8,U);c.poly(sc(petal(26,6),1,18),WHI);c.poly(sc(petal(18,3.4),1,21),YEL)
  c.at(S/2,S/2,0,U);c.dot(0,0,16,WHI);c.dot(0,0,11,RED)
  wear(c.out(),3,.5).save(T+'alpona_fan.png')
# ---- masks and trays: 3 x 3 atlas, 1024 cells
def eye(c,x,y,r,iris=BLK,rim=WHI,rx=1.):c.dot(x,y,r*rx*1.18,BLK,r*1.18);c.dot(x,y,r*rx,rim,r);c.dot(x,y,r*.55,iris);c.dot(x-r*.15,y-r*.15,r*.16,WHI)
def strokes(c,cx,cy,r0,r1,n,f,w,a0=0,a1=2*pi):
  for i in range(n):a=a0+(a1-a0)*i/n;c.line([(cx+r0*math.cos(a),cy+r0*math.sin(a)),(cx+r1*math.cos(a),cy+r1*math.sin(a))],f,w)
def scal(c,R,n,f,k=.09):
  for i in range(n):a=2*pi*i/n;c.dot(R*math.cos(a),R*math.sin(a),R*k,f)
def owl(c):
  c.poly([(-78,-92),(-40,-70),(0,-64),(40,-70),(78,-92),(84,-20),(74,46),(40,86),(0,96),(-40,86),(-74,46),(-84,-20)],ORG);c.poly([(-66,-74),(-36,-58),(0,-52),(36,-58),(66,-74),(70,-16),(62,40),(34,74),(0,82),(-34,74),(-62,40),(-70,-16)],YEL)
  for s in(-1,1):
    for k,(r,f) in enumerate(((36,RED),(31,WHI),(25,BLU),(19,WHI))):c.dot(s*33,-16,r,f)
    strokes(c,s*33,-16,26,30,20,BLK,1.6);eye(c,s*33,-16,14)
  c.poly([(-10,-2),(10,-2),(0,34)],RED);c.line([(0,2),(0,24)],WHI,2)
  for j in range(3):
    for i in range(5-j):x=(i-(4-j)/2)*20;y=44+j*13;c.poly([(x-9,y),(x+9,y),(x,y+13)],(RED,GRN,ORG)[j]);c.dot(x,y+3,2,WHI)
  for s in(-1,1):c.line([(s*66,-78),(s*46,-54),(s*14,-46)],BLK,4)
def tiger(c):
  for s in(-1,1):c.dot(s*58,-66,24,ORG);c.dot(s*58,-66,14,RED)
  c.dot(0,0,84,ORG,82);c.dot(0,34,46,WHI,38)
  for s in(-1,1):
    for y,l in((-34,26),(-14,30),(8,28),(30,22)):c.poly([(s*83*math.cos(math.asin(min(1,abs(y)/84))),y-6),(s*(83*math.cos(math.asin(min(1,abs(y)/84)))-l),y+2),(s*83*math.cos(math.asin(min(1,abs(y)/84))),y+7)],BLK)
    c.dot(s*32,-18,21,YEL,16);eye(c,s*32,-18,13,GRN)
    for q in(-1,0,1):c.line([(s*16,30+q*5),(s*62,26+q*14)],BLK,1.6)
    c.dot(s*17,32,3,RED)
  for q in(-1,0,1):c.poly([(q*15-5,-76),(q*15+5,-76),(q*13,-44)],BLK)
  c.poly([(-13,10),(13,10),(0,25)],RED);c.line([(0,24),(0,36)],BLK,3);c.poly([(-30,40),(0,36),(30,40),(20,62),(0,68),(-20,62)],BLK);c.poly([(-20,54),(0,50),(20,54),(10,64),(-10,64)],RED)
  for x in(-20,-7,7,20):c.poly([(x-5,40),(x+5,40),(x,51)],WHI)
def sunf(c):
  for i in range(16):
    a=2*pi*i/16;b=c.a;c.a=a;c.poly(sc(petal(38,11),1,60),(RED,YEL)[i%2]);c.poly(sc(petal(22,5),1,66),WHI if i%2==0 else RED);c.a=b
  c.dot(0,0,66,WHI);c.dot(0,0,62,YEL);scal(c,55,28,RED,.045)
  for s in(-1,1):
    c.dot(s*22,-10,15,WHI,9);c.dot(s*22,-10,6,BLK);c.line([(s*6,-24),(s*22,-30),(s*40,-22)],BLK,4);c.dot(s*34,16,8,ORG)
  c.line([(0,-22),(-3,10),(6,13)],BLK,3);c.poly([(-18,26),(-6,22),(0,25),(6,22),(18,26),(0,37)],RED);c.dot(0,-36,5,RED)
def king(c):
  c.poly([(-64,-40),(-70,-96),(-36,-66),(0,-104),(36,-66),(70,-96),(64,-40)],RED);c.poly([(-64,-52),(64,-52),(64,-38),(-64,-38)],YEL)
  for x in(-66,0,66):c.dot(x,-94 if x else -98,6,YEL)
  for i in range(9):c.dot(-56+i*14,-45,3.6,(WHI,GRN)[i%2])
  c.dot(0,18,64,'#F0C596',72);
  for s in(-1,1):c.dot(s*66,16,9,'#F0C596',14);c.dot(s*66,34,7,YEL);c.dot(s*24,2,17,WHI,11);c.dot(s*24,2,8,BLK);c.line([(s*6,-14),(s*24,-22),(s*46,-12)],BLK,5.5);c.poly([(0,40),(s*18,34),(s*40,42),(s*58,24),(s*50,50),(s*24,54)],BLK);c.dot(s*42,24,8,'#E2875E')
  c.line([(0,-4),(-6,26),(8,28)],'#8A3B1E',3.5);c.poly([(-15,58),(15,58),(0,69)],RED);c.dot(0,-20,5,RED)
def queen(c):
  c.dot(0,-6,82,BLK,88);c.dot(0,14,60,'#F3CFA2',70);c.poly([(-60,-20),(0,-56),(60,-20),(40,-34),(0,-46),(-40,-34)],BLK)
  scal(c.at(c.ox,c.oy,c.a,c.sc),84,22,YEL,.075)
  c.line([(0,-84),(0,-40)],RED,4);c.dot(0,-30,9,YEL);c.dot(0,-30,5,RED);c.dot(0,-8,6.5,RED)
  for s in(-1,1):c.dot(s*23,8,16,WHI,9.5);c.dot(s*23,8,7.5,BLK);c.line([(s*7,-6),(s*24,-13),(s*43,-3)],BLK,4);c.dot(s*62,38,11,YEL);c.dot(s*62,38,5,RED);c.dot(s*36,32,8,'#E5906A')
  c.line([(0,2),(-4,30),(7,32)],'#8A3B1E',3);c.dot(8,28,4.5,YEL);c.poly([(-17,50),(-5,45),(0,48),(5,45),(17,50),(0,62)],RED)
def kula(c):   # painted winnowing tray
  c.poly([(-74,-80),(74,-80),(88,40),(60,84),(-60,84),(-88,40)],'#C9974E');c.poly([(-64,-70),(64,-70),(76,36),(52,74),(-52,74),(-76,36)],RED);
  for i in range(12):b=c.a;c.a=b+2*pi*i/12;c.poly(sc(petal(26,6),1,24),WHI);c.poly(sc(petal(15,3),1,28),YEL);c.a=b
  c.dot(0,0,24,WHI);c.dot(0,0,19,RED);c.dot(0,0,9,YEL)
  for x in range(-5,6):c.dot(x*11,-62,3,WHI);c.dot(x*9,66,3,WHI)
def fish(c):
  c.poly([(-92,0),(-60,-34),(0,-46),(48,-26),(70,-6),(96,-40),(90,0),(96,40),(70,6),(48,26),(0,46),(-60,34)],WHI);c.poly([(-84,0),(-58,-27),(0,-38),(44,-20),(62,0),(44,20),(0,38),(-58,27)],BLU)
  for i in range(5):
    for j in range(-2,3):
      x=-30+i*17;y=j*11
      if abs(y)<33-abs(x)*.3:c.dot(x,y,6.4,WHI);c.dot(x,y,4,(RED,YEL)[(i+j)%2])
  c.poly([(-50,-30),(-38,0),(-50,30),(-60,25),(-52,0),(-60,-25)],YEL);eye(c,-68,-6,8)
def bird(c):
  c.poly([(-90,-26),(-62,-40),(-40,-30),(0,-6),(50,-18),(96,-46),(84,4),(40,34),(-10,42),(-44,24),(-58,-10)],WHI);c.poly([(-60,-32),(-40,-22),(0,2),(48,-9),(82,-30),(74,2),(36,26),(-8,34),(-38,18),(-50,-10)],RED)
  c.poly([(-10,4),(20,-54),(52,-60),(34,4)],YEL);c.poly([(0,2),(24,-42),(42,-46),(26,2)],GRN)
  for i in range(5):c.dot(-26+i*20,14,4,WHI)
  eye(c,-60,-26,6);c.poly([(-90,-26),(-72,-32),(-72,-20)],YEL)
def hat(c):    # hand fan
  c.line([(0,40),(0,100)],'#C9974E',6);c.dot(0,-14,74,RED);c.dot(0,-14,66,WHI);
  for i in range(16):b=(c.a,c.oy);c.oy+=-14*c.sc;c.a+=2*pi*i/16;c.poly(sc(petal(34,8),1,28),(GRN,ORG)[i%2]);c.poly(sc(petal(20,4),1,33),YEL);c.a,c.oy=b
  c.dot(0,-14,26,RED);c.dot(0,-14,20,YEL);c.dot(0,-14,9,RED)
def masks():
  S=1024;A=Image.new('RGBA',(3*S,3*S))
  for i,f in enumerate((owl,tiger,sunf,king,queen,kula,fish,bird,hat)):
    c=C(S,S,ss=2);c.at(S/2,S/2,0,S/2/108);f(c);im=c.out();a=np.asarray(im).copy();r=np.random.default_rng(i);n=np.asarray(Image.fromarray((r.random((90,90))*255).astype(np.uint8)).resize((S,S),Image.BICUBIC),np.float32)/255;a[...,:3]=np.clip(a[...,:3]*(.86+.22*n[...,None]),0,255);A.paste(Image.fromarray(a),(i%3*S,i//3*S))
  A.save(T+'folk.png')
def lettering():
  f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf',s)
  for n,t,bg,fg,ed in(('txt_boishakh','শুভ নববর্ষ',RED,WHI,YEL),('txt_falgun','বসন্ত উৎসব',ORG,'#FFF3D0','#8E1537')):
    W,H=2048,512;c=C(W,H,ss=1,bg=bg);d=c.d;U=1;ft=f(250);b=d.textbbox((0,0),t,font=ft,features=None);x,y=(W-b[2]-b[0])/2,(H-b[3]-b[1])/2
    c.at(0,0,0,1);
    for yy in(18,H-18):c.line([(0,yy),(W,yy)],ed,12)
    for i in range(33):
      for yy in(48,H-48):c.dot(i*64,yy,9,fg)
    d.text((x,y),t,font=ft,fill=fg,stroke_width=3,stroke_fill=fg)
    for s in(-1,1):
      cx=W/2+s*850;
      for q in range(12):c.at(cx,H/2,q*pi/6,1);c.poly(petal(120,30),fg);c.poly(sc(petal(120,30),.6,20),ed)
      c.at(cx,H/2,0,1);c.dot(0,0,34,ed);c.dot(0,0,16,bg)
    c.im.convert('RGB').save(T+n+'.jpg',quality=92)
medal();band();border();masks();lettering()
o=Image.new('RGB',(1500,1300),'#8d8478');
def pp(n,b,s):im=Image.open(T+n).convert('RGBA').resize(s,Image.LANCZOS);o.paste(im,b,im)
pp('alpona_round.png',(0,0),(700,700));pp('folk.png',(720,0),(760,760));pp('alpona_band.png',(0,720),(700,175));pp('alpona_fan.png',(0,910),(500,250));pp('txt_boishakh.jpg',(720,780),(760,190));pp('txt_falgun.jpg',(720,990),(760,190));o.save('/tmp/w/art.jpg')
