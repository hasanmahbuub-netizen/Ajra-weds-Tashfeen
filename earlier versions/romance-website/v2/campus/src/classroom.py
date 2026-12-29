from lib import *
import sys
fresh();common();R=random.Random(3)
SET=coll('SET');CH=coll('CHAIRS');PH=coll('PHOTOS');PR=coll('PROPS');LG=coll('LIGHT');OUT=coll('OUTSIDE')
X0,X1,Y0,Y1,H=-4.0,3.0,-5.6,3.4,3.4      # hero chair at the origin, facing -Y
flat('alu','#C9CBCB',.35,.9);flat('blackpad','#1c1c1f',.7);flat('redfan','#B11C1C',.35,coat=.4);flat('bluebin','#1E4FA0',.4);flat('screenframe','#111112',.6);flat('monitor','#0C0D0F',.18,coat=.3)
flat('acwhite','#E9E8E3',.4);flat('vent','#55544f',.6);flat('panel','#FFFFFF',.5,em=5.,emc='#FFF6E6');flat('green','#7FB23C',.5);flat('doorpaint','#7A4A2A',.45);flat('paper','#EFEBDD',.8);flat('ink','#2D3E7A',.7)
flat('cork','#A8794A',.9,var=.18);flat('bagblue','#20304F',.8,var=.1);flat('baggrey','#4A4C50',.8,var=.1);flat('bagolive','#4B4F36',.8,var=.1);flat('teal','#1F6E74',.7);flat('bottle','#9FC7D8',.12);flat('skirt','#8B7E6E',.5);flat('duct','#DAD6CC',.5)
# whiteboard: enamel with the ghosts of old lectures
m=new('whiteboard');g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap');gh=g.noise(g.n('Mapping',{'Vector':uv,'Scale':(5.,2.2,1.),'Rotation':(0,0,.35)}),2.,6,.7);sw=g.sm(gh,.5,.75)
g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('MULTIPLY',sw,.35),hx('#EEF0F0'),hx('#C3CAD2')),'Roughness':g.m('ADD',.16,g.m('MULTIPLY',sw,.12)),'Coat Weight':.3}))
# ---- shell
mb=MB('FLOOR',SET);mb.quad((X0-.3,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0-.3,Y1,0),'floorcream',[(X0-.3,Y0),(X1,Y0),(X1,Y1),(X0-.3,Y1)]);mb.obj()
mb=MB('CEILING',SET);lit=[(1,2),(5,2),(1,5),(5,5),(1,8),(5,8)];waffle(mb,X0,X1,Y0,Y1,H,'waffle',.9,.27,lit,'panel');mb.obj()
mb=MB('ROOF',SET);mb.box(((X0+X1)/2,(Y0+Y1)/2,H+.40),(X1-X0+.6,Y1-Y0+.6,.2),'concrete');mb.obj();mb=MB('WALLS',SET);mb.box(((X0+X1)/2,Y0-.1,H/2+.2),(X1-X0+.6,.2,H+.4),'wall',along=None);mb.box(((X0+X1)/2,Y1+.1,H/2+.2),(X1-X0+.6,.2,H+.4),'wall',along=None)
mb.box((X0+.28,Y0+.18,H/2),(.56,.36,H),'wall',.01,along=None);mb.box((X0+.2,Y1-.2,H/2),(.4,.4,H),'wall',.01,along=None)
mb.box((0-.5,Y0+.10,3.17),(X1-X0,.2,.46),'wall',.008,along=None)                     # downstand beam above the board
# window wall at -X : 3 openings with deep sills
W=[(-4.35,-2.25),(-1.55,.55),(1.25,3.0)];SI,HE=.92,2.75;T_=.34;xw=X0-T_/2;ys=[Y0]+[q for w in W for q in w]+[Y1]
mb.box((xw,(Y0+Y1)/2,SI/2),(T_,Y1-Y0,SI),'wall',along=None);mb.box((xw,(Y0+Y1)/2,(HE+H+.4)/2),(T_,Y1-Y0,H+.4-HE),'wall',along=None)
for i in range(0,len(ys),2):mb.box((xw,(ys[i]+ys[i+1])/2,(SI+HE)/2),(T_,ys[i+1]-ys[i],HE-SI),'wall',along=None)
for a,b in((Y0,Y1),):mb.box((X0+.008,(a+b)/2,.05),(.016,b-a,.10),'skirt')
mb.box(((X0+X1)/2,Y0+.008,.05),(X1-X0,.016,.10),'skirt');mb.box(((X0+X1)/2,Y1-.008,.05),(X1-X0,.016,.10),'skirt');mb.obj()
wn=MB('WINDOWS',SET);gl=MB('WINDOW_GLASS',SET)
for k,(a,b) in enumerate(W):
  x=X0-.22;wn.box((X0-.12,(a+b)/2,SI+.015),(.30,b-a+.04,.03),'granite',.004)
  for z in(SI+.05,HE-.03,2.12):wn.box((x,(a+b)/2,z),(.06,b-a,.05),'frame',.004)
  n=3
  for i in range(n+1):wn.box((x,a+(b-a)*i/n,(SI+HE)/2),(.06,.045,HE-SI),'frame',.004)
  for i in range(n):
    y0,y1=a+(b-a)*i/n+.03,a+(b-a)*(i+1)/n-.03;yc=(y0+y1)/2;op=(k==1 and i==1)
    if op:   # one sash pushed open
      A=math.radians(38);M=Matrix.Translation((x-.03,y0,0))@Matrix.Rotation(A,4,'Z');w=y1-y0
      for z in(SI+.09,2.08):wn.box((0,w/2,z),(.035,w,.045),'frame',.003,M=M)
      for q in(.02,w-.02):wn.box((0,q,(SI+2.17)/2),(.035,.045,2.08-SI-.1),'frame',.003,M=M)
      gl.quad((0,0,SI+.09),(0,w,SI+.09),(0,w,2.08),(0,0,2.08),'glass',M=M)
    else:gl.quad((x,y0,SI+.07),(x,y1,SI+.07),(x,y1,2.10),(x,y0,2.10),'glass')
    gl.quad((x,y0,2.14),(x,y1,2.14),(x,y1,HE-.05),(x,y0,HE-.05),'glass')
    wn.box((x+.045,y1-.05,1.45),(.02,.02,.13),'alu',.004)
wn.obj();gl.obj()
# +X wall, one piece, with the door
mb=MB('WALL_CUT',SET);dy0,dy1,dz=-4.75,-3.65,2.15;xm=X1+.1
mb.box((xm,(Y0+dy0)/2,H/2+.2),(.2,dy0-Y0,H+.4),'wall',along=None);mb.box((xm,(dy1+Y1)/2,H/2+.2),(.2,Y1-dy1,H+.4),'wall',along=None);mb.box((xm,(dy0+dy1)/2,(dz+H+.4)/2),(.2,dy1-dy0,H+.4-dz),'wall',along=None)
mb.box((X1-.008,(dy1+Y1)/2,.05),(.016,Y1-dy1,.10),'skirt')
for y in(dy0+.03,dy1-.03):mb.box((xm-.02,y,dz/2),(.27,.07,dz),'darkwood',.006)
mb.box((xm-.02,(dy0+dy1)/2,dz-.03),(.27,dy1-dy0,.07),'darkwood',.006)
# switchboard + notice frame live on this wall
mb.box((X1-.02,-3.32,1.35),(.03,.30,.14),'white',.006)
for i in range(4):mb.box((X1-.037,-3.42+i*.066,1.35),(.01,.03,.05),'acwhite',.003)
mb.obj()
mb=MB('DOOR',SET);w=dy1-dy0-.13;D=Matrix.Translation((X1+.02,dy1-.065,0))@Matrix.Rotation(math.radians(0),4,'Z')
for y in(-.06,-w+.06):mb.box((0,y,1.05),(.045,.12,2.06),'darkwood',.005,M=D)
for z,h in((.14,.24),(.98,.16),(2.02,.12)):mb.box((0,-w/2,z),(.044,w-.2,h),'darkwood',.005,M=D)
mb.box((0,-w/2,.58),(.025,w-.22,.70),'darkwood',.004,M=D);mb.quad((0,-w+.11,1.05),(0,-.11,1.05),(0,-.11,1.97),(0,-w+.11,1.97),'glass',M=D);mb.tube([(-.05,-w+.06,.98),(-.05,-w+.06,1.14)],.011,'steel',M=D);mb.obj()
# ---- front of the room (ref 07)
mb=MB('BOARD',SET);bx0,bx1,bz0,bz1=-1.18,2.62,.95,2.25;y=Y0+.03
mb.quad((bx1,y+.012,bz0),(bx0,y+.012,bz0),(bx0,y+.012,bz1),(bx1,y+.012,bz1),'whiteboard',[(bx1,bz0),(bx0,bz0),(bx0,bz1),(bx1,bz1)])
for z in(bz0,bz1):mb.box(((bx0+bx1)/2,y+.015,z),(bx1-bx0+.09,.045,.05),'darkwood',.005)
for x in(bx0,bx1):mb.box((x,y+.015,(bz0+bz1)/2),(.05,.045,bz1-bz0),'darkwood',.005)
mb.box((.7,y+.05,bz0+.015),(1.2,.07,.014),'alu',.003)
for i,c in enumerate(('ink','redfan','black')):mb.tube([(.4+i*.16,y+.055,bz0+.032),(.53+i*.16,y+.06,bz0+.032)],.0085,c)
mb.box((1.1,y+.055,bz0+.04),(.13,.05,.035),'bagblue',.006);mb.obj()
# ---- marker writing: strokes drawn by hand, not a font
flat('inkblue','#1F3F9A',.5);flat('inkred','#B3222A',.5);flat('inkblack','#22252B',.5)
GL={'D':[[(0,0),(0,1),(.35,.95),(.55,.6),(.5,.25),(.25,.02),(0,0)]],'O':[[(.3,1),(.05,.75),(.02,.35),(.25,0),(.5,.2),(.55,.65),(.3,1)]],'N':[[(0,0),(.02,1),(.5,.02),(.52,1)]],'T':[[(0,.98),(.6,1)],[(.3,1),(.28,0)]],'E':[[(.5,1),(0,.97),(.02,0),(.5,.03)],[(0,.52),(.4,.54)]],'R':[[(0,0),(.02,1),(.42,.92),(.44,.62),(.03,.5),(.5,0)]],'A':[[(0,0),(.3,1),(.56,0)],[(.1,.38),(.48,.36)]],'S':[[(.5,.88),(.25,1),(.05,.8),(.2,.55),(.45,.4),(.45,.12),(.2,0),(0,.12)]]}
wm=MB('BOARD_WRITING',SET);yw=Y0+.0432
def smooth(p,n=5):
  if len(p)<3:return p
  o=[]
  for i in range(len(p)-1):
    a,b,c_,d_=[np.array(p[max(0,min(len(p)-1,i+k))]) for k in(-1,0,1,2)]
    for u_ in np.linspace(0,1,n,endpoint=False):o.append(tuple(.5*(2*b+(c_-a)*u_+(2*a-5*b+4*c_-d_)*u_**2+(3*b-a-3*c_+d_)*u_**3)))
  return o+[p[-1]]
def stroke(p,m='inkblue',w=.0042,sm_=True):
  p=smooth([(a,b) for a,b in p]) if sm_ else p;n=len(p);vs=[]
  for i in range(n):
    a=np.array(p[max(0,i-1)]);b=np.array(p[min(n-1,i+1)]);t=b-a;t=t/(np.linalg.norm(t)+1e-9);k=w*(.8+.3*math.sin(i*1.7));q=(-t[1]*k,t[0]*k)
    vs+=[(p[i][0]+q[0],yw,p[i][1]+q[1]),(p[i][0]-q[0],yw,p[i][1]-q[1])]
  wm.add(vs,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(n-1)]+[[2*i+1,2*i+3,2*i+2,2*i] for i in range(n-1)],m)
def write(t,x,z,h,m):          # seen from the chairs, writing runs towards -X
  for ch in t:
    if ch==' ':x-=h*.42;continue
    j=R.gauss(0,h*.03)
    for s_ in GL[ch]:stroke([(x-a*h*.92+R.gauss(0,h*.012),z+j+b*h+R.gauss(0,h*.012)) for a,b in s_],m,.0036)
    x-=h*.72
  return x
xe=write('DO NOT',-.36,2.11,.070,'inkred');write('ERASE',-.40,2.015,.070,'inkred')
stroke([(-.31,2.205),(-.55,2.212),(-.80,2.203),(-.815,2.09),(-.80,1.99),(-.5,1.985),(-.31,1.992),(-.302,2.1),(-.313,2.215)],'inkred',.003)
# a lecture that was half wiped: axes, a curve, two boxes and arrows
stroke([(2.35,1.45),(2.34,2.08)],'inkblack',.0034);stroke([(2.36,1.46),(1.55,1.45)],'inkblack',.0034);stroke([(2.30,1.52),(2.12,1.60),(1.95,1.84),(1.78,1.98),(1.60,2.01)],'inkblue');stroke([(2.30,1.98),(2.1,1.78),(1.9,1.66),(1.62,1.58)],'inkred',.0036)
for x0 in(1.32,.72):stroke([(x0,1.92),(x0-.36,1.925),(x0-.365,1.72),(x0-.005,1.715),(x0+.003,1.93)],'inkblack',.0034,False)
stroke([(.94,1.82),(.74,1.82)],'inkblack',.0034);stroke([(.78,1.85),(.735,1.82),(.78,1.79)],'inkblack',.0034,False)
def scrawl(x,z,words,m,h=.022):
  for wl in words:
    p=[];q=x
    for i in range(wl*3):p.append((q,z+h*(R.uniform(.0,.35) if i%2 else R.choice((.55,.6,.65,1.25)))+R.gauss(0,.0015)));q-=R.uniform(.004,.0095)
    stroke(p,m,.0024);x=q-.02
scrawl(1.27,1.80,(4,3),'inkblue');scrawl(.67,1.80,(3,4),'inkblack')
for k,ws in enumerate(((5,3,6,4),(3,6,2,5),(6,4,3))):scrawl(1.31,1.56-k*.062,ws,'inkblue' if k<2 else 'inkblack')
wm.obj()
s=MB('SCREEN',SET);sw,sh=2.12,1.42;sx,sy,sz=-2.42,Y0+.42,1.98;sc=(sw+.10,sh+.10)
s.box((sx,sy,sz+sh/2+.20),(sw+.30,.09,.09),'acwhite',.012);s.box((sx,sy-.004,sz+.02),(sw+.12,.004,sh+.22),'screenframe');s.box((sx,sy,sz-sh/2-.08),(sw+.16,.028,.028),'black',.006)
for x in(-.9,.9):s.tube([(sx+x,sy,sz+sh/2+.24),(sx+x,sy,H+.02)],.006,'steel')
s.tube([(sx,sy,sz-sh/2-.09),(sx,sy,sz-sh/2-.24)],.003,'white');s.obj()
P1=photo(sw,sh,(sx,sy+.003,sz),math.pi/2,PH,color='#E9EEF2',em=1.6)
c=MB('CLOCK',SET);cx=.72;c.lathe([(0,0),(.155,0),(.165,-.012),(.165,-.04),(.148,-.048),(.142,-.034)],'alu',M=Matrix.Translation((cx,Y0+.20,2.66))@Matrix.Rotation(math.pi/2,4,'X'))
c.lathe([(0,-.030),(.145,-.030)],'white',M=Matrix.Translation((cx,Y0+.20,2.66))@Matrix.Rotation(math.pi/2,4,'X'))
for i in range(12):
  a=i*math.pi/6;c.box((cx+math.sin(a)*.122,Y0+.232,2.66+math.cos(a)*.122),(.006,.002,.026 if i%3 else .036),'black',rot=(0,a,0))
for a,l,wd in((math.radians(275),.07,.009),(math.radians(62),.11,.006)):c.box((cx-math.sin(a)*l/2,Y0+.235,2.66+math.cos(a)*l/2),(wd,.002,l),'black',rot=(0,-a,0))
c.obj()
d=MB('TEACHER_DESK',SET);dy=-4.25
def desk(x0,x1,op):
  xc=(x0+x1)/2;w=x1-x0;d.box((xc,dy,.765),(w,.72,.034),'desk',.006)
  for x in(x0+.02,x1-.02):d.box((x,dy,.375),(.034,.68,.75),'desk',.004,along=2)
  if not op:d.box((xc,dy+.30,.42),(w-.07,.02,.60),'desk',.003);d.box((xc,dy+.315,.045),(w-.06,.01,.09),'darkwood')
  else:
    d.box((xc,dy,.40),(w-.07,.60,.02),'desk',.003);d.box((xc,dy,.10),(w-.07,.60,.02),'desk',.003);d.box((xc-.05,dy,.75-.10),(w-.12,.55,.02),'desk',.003)
desk(-.45,.95,0);desk(.97,2.35,1)
d.box((2.08,dy+.02,.30),(.19,.42,.38),'blackplastic',.01);d.box((1.55,dy+.05,.18),(.42,.36,.12),'blackplastic',.01)
mx=1.05;d.box((mx,dy+.02,.79),(.24,.18,.014),'blackplastic',.005);d.box((mx,dy+.03,.86),(.05,.03,.15),'blackplastic',.004);d.box((mx,dy,1.07),(.54,.035,.33),'blackplastic',.008);d.quad((mx+.255,dy-.019,.93),(mx-.255,dy-.019,.93),(mx-.255,dy-.019,1.22),(mx+.255,dy-.019,1.22),'monitor')
d.box((mx-.05,dy-.24,.79),(.44,.14,.016),'blackplastic',.005);d.box((mx-.42,dy-.22,.792),(.06,.10,.02),'blackplastic',.009)
for k in range(5):r=[(1.5+k*.05,dy+.25,.60),(1.52+k*.07,dy+.33,.35+.03*k),(1.7+k*.06,dy+.30,.08),(1.9+k*.05,dy+.2,.02)];d.tube(r,.004,'black',5)
d.box((.2,dy,.795),(.30,.21,.024),'paper',.003,rz=.2);d.box((.22,dy,.815),(.27,.20,.014),'bagblue',.003,rz=.05);d.obj()
f=MB('PEDESTAL_FAN',SET);fx,fy=-2.95,-4.85;f.lathe([(0,0),(.20,0),(.20,.025),(.05,.05),(.024,.07),(.022,.95),(.03,.98),(0,.99)],'redfan',(fx,fy,0),24);M=Matrix.Translation((fx,fy+.05,1.12))@Matrix.Rotation(-math.pi/2+.1,4,'X')
f.lathe([(0,-.14),(.07,-.13),(.085,-.03),(.03,0),(0,0)],'redfan',M=M,n=20)
for z,q in((-.02,.2),(.10,.2)):f.tube([(q*math.cos(a),q*math.sin(a),z) for a in np.linspace(0,6.283,28)[:-1]],.005,'black',5,closed=True,M=M)
for k in range(30):
  a=k*6.283/30;ca,sa=math.cos(a),math.sin(a);f.tube([(.03*ca,.03*sa,.12),(.14*ca,.14*sa,.125),(.20*ca,.20*sa,.10),(.21*ca,.21*sa,.04),(.20*ca,.20*sa,-.02),(.08*ca,.08*sa,-.04)],.0016,'black',4,False,M=M)
for k in range(3):
  a=k*2.094;ca,sa=math.cos(a),math.sin(a);f.add([(.03*ca+.02*sa,.03*sa-.02*ca,.03),(.17*ca+.07*sa,.17*sa-.07*ca,.015),(.18*ca-.05*sa,.18*sa+.05*ca,.06),(.03*ca-.02*sa,.03*sa+.02*ca,.05)],[[0,1,2,3]],'redfan',None,True,M=M)
f.obj()
b=MB('BIN',SET);b.lathe([(0,0),(.12,0),(.16,.34),(.168,.35),(.155,.34),(.115,.02),(0,.02)],'bluebin',(2.55,-5.25,0),24);b.obj()
# conduit, notice, ACs, ceiling fans, projector
u=MB('FITTINGS',SET);u.tube([(-3.42,Y0+.03,3.0),(-3.42,Y0+.03,1.2)],.011,'duct');u.tube([(1.9,Y0+.24,3.0),(1.9,Y0+.24,H)],.011,'duct');u.box((2.83,Y0+.004,1.95),(.16,.006,.13),'green');u.box((2.83,Y0+.008,1.95),(.12,.004,.012),'black');u.box((2.83,Y0+.008,1.98),(.09,.004,.012),'black');u.box((.55,Y0+.215,2.78),(.07,.05,.07),'black',.01)
def ac(x,y,rz):
  M=Matrix.Translation((x,y,2.86))@Matrix.Rotation(rz,4,'Z');L=1.65
  pr=[(-.33,.0),(-.33,.17),(-.30,.22),(.24,.22),(.33,.15),(.34,.06),(.22,-.01)];k=len(pr);vs=[(sx*L/2,p[0],p[1]) for sx in(-1,1) for p in pr]
  u.add(vs,[[i,(i+1)%k,k+(i+1)%k,k+i][::-1] for i in range(k)]+[list(range(k)),list(range(k,2*k))[::-1]],'acwhite',M=M)
  for i in range(3):u.box((0,.293+.0*i,.175-.0+i*.0+.012*(i-1)),(L-.16,.02,.004),'vent',M=M)
  for i in range(26):u.box((-L/2+.09+i*(L-.18)/25,-.02,-.002),(.008,.30,.006),'vent',M=M)
  u.box((L/2-.16,.325,.105),(.12,.012,.03),'black',M=M)
  for sx in(-1,1):u.tube([(sx*(L/2-.1),-.1,.2),(sx*(L/2-.1),-.1,H-2.86+.02)],.007,'steel',M=M)
  u.tube([(L/2-.02,-.2,.12),(L/2+.10,-.2,.14),(L/2+.12,-.2,H-2.86)],.02,'black',M=M)
ac(-1.9,2.65,math.pi);ac(1.2,2.65,math.pi)
fans=[]
fb=MB('fanblades');fb.lathe([(0,.055),(.05,.05),(.115,.02),(.12,-.02),(.07,-.05),(0,-.055)],'acwhite',n=28)
for k in range(3):
  M=Matrix.Rotation(k*2.0944,4,'Z')@Matrix.Rotation(math.radians(9),4,'X');fb.box((.17,0,0),(.16,.045,.006),'steel',.002,M=M)
  vs=[];n=8
  for i in range(n):t=i/(n-1);wd=.062+.012*math.sin(t*3.1);x=.23+t*.42;e=(1-max(0,(t-.86)/.14)**2*.5);vs+=[(x,-wd*e,-.004),(x,0,.006),(x,wd*e,-.004)]
  fb.add(vs,[[i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1] for i in range(n-1) for j in range(2)],'acwhite',None,True,M=M)
fm=fb.mesh();FA=coll('FANS')
for i,(x,y) in enumerate(((-1.3,-1.5),(1.6,-1.5),(-2.2,.9),(1.2,.9))):u.tube([(x,y,2.90),(x,y,H+.27)],.011,'acwhite');u.lathe([(.055,0),(.05,.05),(.015,.10)],'acwhite',(x,y,2.86),16);inst(fm,f'FAN_{i+1}',FA,(x,y,2.80),R.random()*2)
px,py=-2.42,-1.95;u.box((px,py,2.72),(.33,.28,.11),'acwhite',.02);u.cyl((px,py-.14,2.72),.035,-.02,'monitor',20,axis='Y');u.tube([(px,py,2.77),(px,py,H+.2)],.02,'acwhite');u.obj()
# ---- the NSU chair: honey plywood shell, oval hand slot, black tube frame, wire rack, dark arm (ref 06)
def chair(name,pad='ply',arm=True):
  mb=MB(name);z0=.445
  prof=[(-.235,-.030),(-.232,-.012),(-.215,.0),(-.16,.004),(-.08,-.004),(0,-.010),(.08,-.010),(.135,.002),(.165,.030),(.182,.075),(.196,.14),(.212,.22),(.228,.30),(.243,.37),(.254,.425),(.257,.437)]
  # refine the profile
  P=[];
  for i in range(len(prof)-1):
    a,b=prof[i],prof[i+1];k=2 if 7<=i else 1
    for j in range(k):P.append((a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k))
  P.append(prof[-1]);nv=len(P);nu=24;L=[0]
  for i in range(1,nv):L.append(L[-1]+math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]))
  TT=L[-1];bm=bmesh.new();vv=[];slot=TT-.075
  for i in range(nv):
    row=[];d0=min(L[i],TT-L[i]);w=.215;rr=.055
    if d0<rr:w-=rr-math.sqrt(max(0,rr*rr-(rr-d0)**2))
    for j in range(nu+1):
      s_=(j/nu*2-1);x=s_*w;t=L[i];ex,ey=.055,.017;q=math.hypot(x/ex,(t-slot)/ey)
      yy,zz=P[i];bend=.018*(x/.215)**2*(1 if i>nv*.55 else .4)
      row.append((x,yy-bend*(1 if i>nv*.55 else 0),zz+bend*(0 if i>nv*.55 else 1),t))
    vv.append(row)
  V=[[bm.verts.new((a,b,c+z0)) for a,b,c,t in r] for r in vv];ul=bm.loops.layers.uv.new('UVMap')
  for i in range(nv-1):
    for j in range(nu):
      cxm=(vv[i][j][0]+vv[i][j+1][0])/2;tm=(vv[i][j][3]+vv[i+1][j][3])/2
      f=bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]));f.smooth=True
      for l,(a,b) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))):l[ul].uv=(vv[a][b][3],vv[a][b][0])
  me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
  # slot, cut cleanly
  yb,zb=np.interp(slot,L,[p[0] for p in P]),np.interp(slot,L,[p[1] for p in P])+z0
  k=MB('k');k.cyl((0,-.1,0),.055,.2,pad,28,axis='Y');kme=k.mesh();ko=bpy.data.objects.new('k',kme);bpy.context.scene.collection.objects.link(ko);ko.location=(0,yb,zb);ko.scale=(1,1,.33);ko.rotation_euler=(-.2,0,0)
  so=o.modifiers.new('s','SOLIDIFY');so.thickness=.013;so.offset=0;bo=o.modifiers.new('b','BOOLEAN');bo.object=ko;bo.operation='DIFFERENCE';bo.solver='EXACT';bv=o.modifiers.new('v','BEVEL');bv.width=.0025;bv.segments=2;bv.limit_method='ANGLE';bv.angle_limit=math.radians(50)
  bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();ev.calc_loop_triangles()
  vs=np.array([v.co for v in ev.vertices]);ul=ev.uv_layers[0].data;fs=[list(p.vertices) for p in ev.polygons];uv=[[tuple(ul[l].uv) for l in p.loop_indices] for p in ev.polygons]
  mb.add(vs,fs,pad,uv,True);bpy.data.objects.remove(o);bpy.data.objects.remove(ko)
  # frame
  t=.0115;M='blackmetal'
  for s in(-1,1):
    x=s*.185
    mb.tube([(x*1.12,-.255,.008),(x*1.06,-.225,.20),(x,-.195,.395),(x,-.165,.422),(x,.0,.425),(x,.115,.428),(x*1.0,.155,.45),(x*.98,.180,.50),(x*.98,.205,.62),(x*.98,.215,.68)],t,M,8)
    mb.tube([(x*1.12,.285,.008),(x*1.06,.225,.20),(x,.165,.40),(x,.10,.424)],t,M,8);mb.tube([(x*1.09,-.24,.115),(x*1.09,.255,.115)],t*.8,M,6)
    for y in(-.255,.285):mb.cyl((x*1.12,y,0),.016,.022,'rubber',10)
  for y in(-.12,.10):mb.tube([(-.185,y,.420),(.185,y,.420)],t*.9,M,6)
  for i in range(7):y=-.225+i*.078;mb.tube([(-.2,y,.12+.0),(.2,y,.12)],.0045,M,5)
  for x in(-.07,.07):mb.tube([(x,-.24,.113),(x,.255,.113)],.0045,M,5)
  if arm:  # person faces -Y, so the writing arm is on -X
    mb.tube([(-.185,.02,.425),(-.262,.02,.43),(-.285,.0,.47),(-.285,-.03,.66),(-.27,-.08,.685),(-.20,-.26,.687)],t,M,8);mb.tube([(-.285,-.03,.62),(-.22,-.10,.68),(-.12,-.22,.686)],t*.8,M,6)
    out=[(-.335,.16),(-.345,-.10),(-.345,-.40),(-.315,-.455),(-.26,-.475),(-.03,-.475),(.02,-.455),(.045,-.41),(.035,-.335),(.0,-.29),(-.10,-.265),(-.165,-.215),(-.205,-.13),(-.225,.0),(-.235,.16),(-.255,.195),(-.31,.195)]
    # smooth outline
    Q=[]
    for i in range(len(out)):
      p0,p1,p2,p3=[np.array(out[(i+k)%len(out)]) for k in(-1,0,1,2)]
      for u_ in(0,.33,.66):Q.append(tuple(.5*(2*p1+(p2-p0)*u_+(2*p0-5*p1+4*p2-p3)*u_**2+(3*p1-p0-3*p2+p3)*u_**3)))
    n=len(Q);cc=np.mean(Q,0);vs=[];
    for z,sh in((.694,.0),(.690,.0)):pass
    rings=[(.690,.985),(.692,1.),(.705,1.),(.708,.985)]
    for z,k in rings:vs+=[(cc[0]+(q[0]-cc[0])*k,cc[1]+(q[1]-cc[1])*k,z) for q in Q]
    ar=sum(Q[i][0]*Q[(i+1)%n][1]-Q[(i+1)%n][0]*Q[i][1] for i in range(n));fs=[[r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i] for r in range(3) for i in range(n)]+[list(range(n))[::-1],[3*n+i for i in range(n)]]
    if ar<0:fs=[f[::-1] for f in fs]
    mb.add(vs,fs,'tablet')
  return mb.mesh()
cm=chair('nsu_chair');ck=chair('nsu_chair_black','blackplastic')
XS=[-2.25,-1.5,-.75,0,.75,1.5];YS=[-2.0,-1.0,0,1.0,2.0];k=0;occ=[]
for j,y in enumerate(YS):
  for i,x in enumerate(XS):
    k+=1;h=(y==0 and x in(0,.75));dx,dy_,rz=(0,0,0) if h else (R.gauss(0,.035),R.gauss(0,.06),R.gauss(0,.07))
    nm='CHAIR_HERO' if h and x==0 else 'CHAIR_EMPTY' if h else f'CHAIR_{k:02d}';bl=not h and R.random()<.13
    if(i,j)==(5,4):dx,dy_,rz=.35,.25,.6
    o=inst(ck if bl else cm,nm,CH,(x+dx,y+dy_,0),rz);occ.append((o,h))
# painted inventory codes on the backs
for o,h in occ:
  if o.data==cm:
    cu=bpy.data.curves.new('code','FONT');cu.body=f'NAC {R.randint(101,989)}';cu.size=.032;cu.align_x='CENTER';cu.materials.append(bpy.data.materials['white']);t=bpy.data.objects.new('CODE_'+o.name,cu);CH.objects.link(t);t.parent=o;t.location=(0,.2385,.735);t.rotation_euler=(math.pi/2+.2,0,math.pi)
# ---- what people leave on them
def bag(name,m,c,loc,rz,sc=1.,lean=0,rot=None):
  """soft backpack, 0.45 m, standing on its base"""
  me=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(.31,.17,.43),verts=bm.verts);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
  for v in bm.verts:
    x,y,z=v.co;t=z/.43+.5;v.co.x*=1-.20*max(0,t-.6)**1.5*2.2;v.co.y*=1.12-.35*t;v.co.z+=.035*(1-(x/.155)**2)*(t>.95);v.co+=Vector((math.sin(z*31+y*9),math.sin(x*27+z*17),0))*.004
  bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,-.105,-.08))@Matrix.Diagonal((.24,.06,.20,1)))
  bm.to_mesh(me);bm.free();boxuv(me);o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m if not isinstance(m,str) else bpy.data.materials[m]);
  for p in me.polygons:p.use_smooth=True
  b=o.modifiers.new('b','BEVEL');b.width=.03;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.9;s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1
  x=MB(name+'_straps');
  for q in(-1,1):x.tube([(q*.07,.08,.17),(q*.085,.135,.12),(q*.09,.15,-.02),(q*.10,.12,-.15),(q*.115,.08,-.19)],.017,m,6,flat=.3)
  x.tube([(-.04,.06,.20),(-.03,.06,.245),(.03,.06,.245),(.04,.06,.20)],.007,'black',6);x.tube([(-.13,-.055,.10),(-.09,-.062,.185),(0,-.064,.205),(.09,-.062,.185),(.13,-.055,.10)],.004,'black',5);x.tube([(-.10,-.137,-.0),(.10,-.137,-.0)],.003,'black',5)
  q=x.obj();c.objects.link(q) if q.name not in c.objects else 0;bpy.context.scene.collection.objects.unlink(q);q.parent=o
  o.location=(loc[0],loc[1],loc[2]+.215*sc);o.rotation_euler=rot or (lean,0,rz);o.scale=(sc,)*3;return o
bag('BAG_a','bagblue',PR,(-1.95,-.72,0),.5);bag('BAG_b','baggrey',PR,(-.40,1.35,0),2.1);bag('BAG_c','bagolive',PR,(1.17,-1.25,0),-.5);bag('BAG_d','black',PR,(1.12,.62,0),3.4);bag('BAG_e','bagblue',PR,(-2.6,1.3,0),1.2)
def book(name,w,d,h,cover,loc,rz,spiral=False,open_=False):
  mb=MB(name,PR)
  if open_:
    for s in(-1,1):
      n=8;vs=[]
      for i in range(n+1):
        t=i/n;x=s*t*w;z=h*(1-t)*.9+.008*math.sin(math.pi*min(1,t*1.6))+.002;vs+=[(x,-d/2,z),(x,d/2,z)]
      mb.add(vs,[[i*2,(i+1)*2,(i+1)*2+1,i*2+1][::s] for i in range(n)],'paper',[[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)][::s] for i in range(n)],True)
      mb.box((s*w/2,0,.001),(w+.008,d+.01,.002),cover)
  else:mb.box((0,0,h/2),(w-.004,d-.004,h-.004),'paper');mb.box((0,0,h-.001),(w,d,.002),cover);mb.box((0,0,.001),(w,d,.002),cover)
  if spiral:
    x0=0 if open_ else -w/2
    for i in range(int(d/.012)):
      y=-d/2+.008+i*.012;mb.tube([(x0+.006*math.cos(a),y+.002*a/6,h*.5+.004+.0075*math.sin(a)) for a in np.linspace(0,6.28,9)],.0009,'steel',4,False)
  o=mb.obj(loc,rz);return o
flat('diary','#7A1F2B',.6);flat('kraft','#9B7448',.8);flat('navy','#1B2A4A',.6)
book('DIARY',.128,.19,.012,'diary',(-.13,-.355,.709),.06,open_=True);book('NOTEBOOK',.15,.21,.010,'navy',(-.15,-.36,.709),-.05,True,True).hide_render=True;bpy.data.objects['NOTEBOOK'].hide_viewport=True
for i,(x,y) in enumerate(((-2.25,-1),(-.75,-2),(1.5,-1),(-1.5,1),(.75,1),(-.75,1),(-2.25,2),(1.5,0))):
  c=['kraft','navy','diary','teal'][i%4];book(f'BOOK_{i}',.15,.21,.012,c,(x-.17,y-.33,.709),R.gauss(0,.3),i%2==0,i%3==0)
def bottle(loc,m='bottle'):
  b=MB('BOTTLE',PR);b.lathe([(0,0),(.031,.002),(.033,.02),(.032,.13),(.026,.16),(.014,.175),(.014,.185)],m,n=20);b.lathe([(.016,.183),(.016,.205),(0,.206)],'bagblue',n=16);b.obj(loc)
bottle((-2.45,-1.27,.709));bottle((.35,1-.02,0));bottle((-1.62,1-.36,.709));bottle((-.2,dy+.1,.782))
pn=MB('PEN',PR);pn.tube([(0,0,0),(.12,0,0)],.0042,'navy',10);pn.tube([(.12,0,0),(.137,0,0)],[.004,.001],'steel',8);pn.obj((.0,-.40,.714),.5)
# notices on the back wall: cork board, real prints go here
nb=MB('NOTICE_BOARD',SET);nb.box((-.6,Y1-.02,1.65),(2.7,.03,1.15),'cork');
for z in(1.06,2.24):nb.box((-.6,Y1-.03,z),(2.78,.045,.045),'darkwood',.005)
for x in(-1.97,.77):nb.box((x,Y1-.03,1.65),(.045,.045,1.2),'darkwood',.005)
flat('pinred','#C32020',.3);flat('pinyel','#E2B21C',.3)
for i,(x,z,w,h) in enumerate(((.42,1.86,.40,.30),(-.03,1.90,.20,.30),(-.42,1.82,.42,.28),(-.93,1.90,.28,.36),(-1.42,1.84,.45,.30),(.48,1.42,.28,.40),(.06,1.42,.42,.30),(-.46,1.40,.30,.40),(-.94,1.40,.42,.28),(-1.5,1.42,.36,.27))):
  photo(w,h,(x,Y1-.037-.0015*(i%3),z),-math.pi/2,PH,tilt=R.gauss(0,.025));nb.cyl((x,Y1-.05,z+h/2-.015),.006,.012,('pinred','pinyel')[i%2],8,axis='Y')
nb.obj()
# ---- outside the windows: a wing across, trees, haze
ob=MB('WING_ACROSS',OUT);ox=-22
ob.box((ox-3,0,4),(6,60,30),'brick',along=None)
m=new('farglass');g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap');w1=g.n('TexWhiteNoise',{'Vector':g.n('VectorMath',{0:uv,1:(1.2,3.6,1)},operation='SNAP')}).outputs['Value'];g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('GREATER_THAN',w1,.55),hx('#1a2224'),hx('#8d8b7c')),'Roughness':.12}))
for z in(-8.6,-5.,-1.4,2.2,5.8,9.4,13.):
  for y in range(-27,28,6):
    ob.box((ox+.02,y,z+1.2),(.06,4.5,1.7),'farglass',along=None);ob.box((ox+.12,y,z+.28),(.3,4.9,.12),'trim')
    for q in range(4):ob.box((ox+.06,y-2.25+q*1.5,z+1.2),(.08,.06,1.7),'frame')
for y in(-24,-12,0,12,24):ob.box((ox+.25,y+3,4),(.5,.9,30),'brick_light',along=None)
wo=ob.obj();wo.visible_shadow=False;lf=[leafm('leaf_a','#2F4A17','#6F8A34'),leafm('leaf_b','#3E5C1C','#87A045')];flat('bark','#4A3E34',.9,var=.3)
tm=tree('tree_a',lf,'bark',7.5,5,leaves=14000,leaf=(.17,.055));tm2=tree('tree_b',lf,'bark',7.,8,leaves=12000,leaf=(.16,.05))
for i,(me,x,y,z,r,s_) in enumerate(((tm,-9.5,-3.2,-4.6,.4,1.25),(tm2,-11,1.8,-5.2,2.,1.3),(tm,-10.5,5.5,-4.4,3.3,1.15),(tm2,-13,-8,-5.,1.,1.3))):inst(me,f'TREE_{i}',OUT,(x,y,z),r,s_).visible_shadow=(i==1)
gd=MB('OUT_GROUND',OUT);gd.quad((-60,-60,-9),(-4.4,-60,-9),(-4.4,60,-9),(-60,60,-9),'paver',[(-60,-60),(-4.4,-60),(-4.4,60),(-60,60)]);gd.obj()
# ---- light: hazy morning through the windows, panels on, soft fills for Eevee
sky(1.7);sun(LG,6.5,36,200,'#FFD9A8',1.2);setup(.8)
for i,(a,b) in enumerate(W):
  o=area(LG,f'WIN_FILL_{i+1}',(X0+.02,(a+b)/2,(SI+HE)/2),(X1,(a+b)/2-.3,.6),(HE-SI,b-a),60,'#EAF1F6');o.data.use_shadow=True
for i,(q,r_) in enumerate(lit):area(LG,f'PANEL_{i+1}',(X0+(q+.5)*7/8,Y0+(r_+.5)*.9,H+.05),(X0+(q+.5)*7/8,Y0+(r_+.5)*.9,0),(.55,.55),26,'#FFF3E0')
o=area(LG,'SCREEN_GLOW',(sx,sy+.06,sz),(sx,0,1.),(sw,sh),9,'#DDE8F4')
probe(LG,(X0-.4,Y0-.4,-.4),(X1+.4,Y1+.4,H+.65),(26,32,13))
bpy.context.scene.camera=cam('CAM_door',(2.55,2.9,1.62),(-1.3,-3.2,1.25),20);cam('CAM_hero',(-1.35,-2.05,1.18),(.1,.05,.72),32);cam('CAM_front',(-3.1,-4.4,1.7),(.8,2.5,.9),20);cam('CAM_board',(-.2,1.75,1.35),(.1,-5.6,1.65),26);cam('CAM_chair',(1.25,1.15,1.0),(.1,-.05,.55),35)
save('/tmp/w/out/classroom.blend')
