# NSU canteen: slate-clad walls and columns laid on the diamond, cream tables with wooden edges, terrazzo floor (Anik's pictures 14 Feb 2023, 11 Mar 2023, 2 Sep 2023, 24 Mar 2024)
from places import *
fresh();common();R=random.Random(21)
SET=coll('SET');PH=coll('PHOTOS');LG=coll('LIGHT');OUT=coll('OUTSIDE');PR=coll('PROPS');bammats()
pbr('slatew','slatewall',2.7,rot=math.pi/4,tint=(1.22,1.16,1.12,1),nrm=1.);pbr('slatec','slatecol',2.7,rot=math.pi/4,tint=(1.25,1.25,1.2,1),nrm=1.);pbr('clad','cladding',5.,tint=(1.05,1.05,1.08,1));pbr('terra','terrazzo',1.6,tint=(1.12,1.09,1.05,1),grime=.12,streak=False);pbr('white_','plaster',3.,tint=hx('#F6F3EA'),nrm=.4,grime=.05,streak=False);pbr('creamtile','stonegrey',6.,tint=(1.75,1.42,1.12,1),nrm=.5)
flat('lam','#EDE7CC',.28,var=.03);pbr('edge','desk',1.6,tint=(.62,.50,.42,1));flat('down','#FFFFFF',.4,em=9,emc='#FFF4E2');flat('panel','#FFFFFF',.5,em=5.,emc='#FFFAF0');flat('acslot','#8E8E88',.6);flat('louvre','#5A3626',.6);flat('foil','#D5D7D9',.25,1.);flat('kraft','#C98F78',.85,var=.08);flat('orange','#F28A1C',.25);flat('juice','#C9D77A',.15);flat('cupc','#EEF2F2',.1);flat('red','#C22A26',.5);flat('navy','#1C2B52',.55);flat('yel','#E5B52B',.5);flat('green','#3F7A3A',.55);flat('food1','#B5762E',.6,var=.3);flat('food2','#D8A53F',.6,var=.3);flat('food3','#8A3F1E',.6,var=.3);flat('food4','#EFE6CF',.7,var=.1);flat('paper','#EFEBDD',.8)
X0,X1,Y0,Y1,H=-13.,13.,-10.,10.,2.9
# ---- floor and ceiling: white soffit with downlights, a coffered field, a tall clad well
f=MB('FLOOR',SET);f.quad((X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0),'terra',[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]);f.obj()
CF=(-9.,9.,-8.1,1.8);WL=(-7.2,3.6,3.6,8.1);HC=3.2;HW=5.6
c=MB('CEILING',SET)
def sof(a,b,c0,d):c.quad((a,c0,H),(a,d,H),(b,d,H),(b,c0,H),'white_',[(a,c0),(a,d),(b,d),(b,c0)])
sof(X0,X1,Y0,CF[2]);sof(X0,CF[0],CF[2],CF[3]);sof(CF[1],X1,CF[2],CF[3]);sof(X0,X1,CF[3],WL[2]);sof(X0,WL[0],WL[2],WL[3]);sof(WL[1],X1,WL[2],WL[3]);sof(X0,X1,WL[3],Y1)
nx=round((CF[1]-CF[0])/.9);ny=round((CF[3]-CF[2])/.9);lit=[(i,j) for i in range(1,nx,3) for j in range(1,ny,3)];waffle(c,*CF[:2],*CF[2:],HC,'white_',.9,.24,lit,'panel')
for (a,b,y0,y1),z1 in((CF,HC),):
  for v in(((a,y0,H),(b,y0,H),(b,y0,z1),(a,y0,z1)),((b,y1,H),(a,y1,H),(a,y1,z1),(b,y1,z1)),((a,y1,H),(a,y0,H),(a,y0,z1),(a,y1,z1)),((b,y0,H),(b,y1,H),(b,y1,z1),(b,y0,z1))):c.quad(*v,'white_')
a,b,y0,y1=WL;t=.02
for p,q in(((a,y0),(b,y0)),((b,y0),(b,y1)),((b,y1),(a,y1)),((a,y1),(a,y0))):
  u0=p[0]+p[1];L=math.hypot(q[0]-p[0],q[1]-p[1])
  for z0,z1,m in((H,3.4,'white_'),(3.4,HW,'clad')):c.quad((*p,z0),(*q,z0),(*q,z1),(*p,z1),m,[(0,z0),(L,z0),(L,z1),(0,z1)])
c.quad((a,y0,HW),(a,y1,HW),(b,y1,HW),(b,y0,HW),'white_',[(a,y0),(a,y1),(b,y1),(b,y0)])
# brown louvre grilles high in the well
for x in(-5.2,1.6):
  c.box((x,WL[3]-.04,4.6),(1.6,.08,1.5),'louvre',.01)
  for i in range(17):c.box((x,WL[3]-.10,3.95+i*.083),(1.5,.05,.03),'louvre',rot=(.6,0,0))
c.box((0,0,HW+.25),(X1-X0+1,Y1-Y0+1,.2),'concrete');c.obj()
dl=MB('DOWNLIGHTS',SET);DL=[]
def down(x,y,z=H):
  dl.lathe([(.085,-.004),(.105,-.012),(.115,0)],'white_',(x,y,z),20);dl.lathe([(0,-.003),(.085,-.004)],'down',(x,y,z),20);DL.append((x,y,z))
for x in np.arange(-12,12.1,2.):
  for y in(-9.1,2.7,9.1):down(x,y)
for y in np.arange(-7.,8.,2.):
  for x in(-11.8,-10.2,10.2,11.8):down(x,y)
for x in(4.9,6.9,8.6):
  for y in(4.6,6.6):down(x,y)
for x in(-5.4,-1.8,1.8):
  for y in(4.8,6.9):down(x,y,HW)
dl.obj();ac=MB('AC_SLOTS',SET)
for x,y,r_ in((-8.,-9.55,0),(4.,-9.55,0),(-3,2.2,0),(6.,2.2,0),(12.4,-3,1),(12.4,5,1),(-12.4,-5,1),(-12.4,5,1)):
  ac.box((x,y,H-.006),((1.3,.2)[r_],(.2,1.3)[r_],.012),'white_',.004)
  for i in range(5):o_=-.07+i*.035;ac.box((x+(0,o_)[r_],y+(o_,0)[r_],H-.014),((1.2,.012)[r_],(.012,1.2)[r_],.008),'acslot')
ac.obj()
# ---- walls and columns
w=MB('WALLS',SET);T_=.3;ZT=HW+.2
w.box((0,Y1+T_/2,H/2),(X1-X0+2*T_,T_,H),'slatew',along=None)
# west wall: slate with two window bays onto the garden
WB=((-7.6,-4.4),(-2.2,1.0),(4.4,7.6));SI,HE=1.0,2.35;ys=[Y0]+[q for b_ in WB for q in b_]+[Y1]
w.box((X0-T_/2,0,SI/2),(T_,Y1-Y0,SI),'slatew',along=None);w.box((X0-T_/2,0,(HE+H)/2),(T_,Y1-Y0,H-HE),'slatew',along=None)
for i in range(0,len(ys),2):w.box((X0-T_/2,(ys[i]+ys[i+1])/2,(SI+HE)/2),(T_,ys[i+1]-ys[i],HE-SI),'slatew',along=None)
# south wall with the wide entrance
DW=2.4
for s_ in(-1,1):w.box((s_*(DW/2+(X1-DW/2)/2),Y0-T_/2,H/2),(X1-DW/2,T_,H),'slatew',along=None)
w.box((0,Y0-T_/2,(2.4+H)/2),(DW,T_,H-2.4),'white_',along=None);w.box((X1+T_/2,0,H/2),(T_,Y1-Y0,H),'white_',along=None)
for z0 in(.06,):
  w.box((0,Y1-.01,z0),(X1-X0,.02,.12),'granite');w.box((X0+.01,0,z0),(.02,Y1-Y0,.12),'granite')
w.obj();wi=MB('WINDOWS',SET)
for a,b in WB:
  x=X0-.16;wi.box((X0-.1,(a+b)/2,SI+.015),(.3,b-a,.03),'granite',.004)
  for z in(SI+.05,HE-.03):wi.box((x,(a+b)/2,z),(.06,b-a,.05),'frame',.004)
  for i in range(4):wi.box((x,a+(b-a)*i/3,(SI+HE)/2),(.06,.05,HE-SI),'frame',.004)
wi.obj()
co=MB('COLUMNS',SET);COL=[(-9.6,-5.),(-3.7,-3.2),(3.7,-3.2),(9.6,-5.),(-9.6,2.7),(-3.4,2.7),(3.9,2.7),(9.6,2.7)]
for i,(x,y) in enumerate(COL):
  s_=.92;co.box((x,y,H/2+.2),(s_,s_,H+.4),'creamtile' if i in(2,5) else 'slatec',along=None);co.box((x,y,.06),(s_+.03,s_+.03,.12),'granite',.004)
co.obj()
# ---- the long tables and benches
def tset(name,L=2.4):
  b=MB(name);W_=.78
  def slab(y,z,w_,l,t):
    b.box((0,y,z-t/2),(l-.04,w_-.04,t),'lam');
    for s_ in(-1,1):b.box((0,y+s_*(w_/2-.012),z-t/2),(l,.024,t+.004),'edge',.004);b.box((s_*(l/2-.012),y,z-t/2),(.024,w_,t+.004),'edge',.004)
  slab(0,.76,W_,L,.035)
  for s_ in(-1,1):slab(s_*.68,.45,.32,L,.035)
  for x in(-L/2+.16,L/2-.16):
    for y in(-.30,.30):b.box((x,y,.365),(.045,.045,.73),'steel',.003)
    b.box((x,0,.70),(.04,.6,.04),'steel');b.box((x,0,.03),(.04,1.72,.04),'steel',.003)
    for s_ in(-1,1):
      for y in(-.12,.12):b.box((x,s_*.68+y,.22),(.035,.035,.42),'steel',.003)
  return b.mesh()
TS=tset('table_set');TB=[]
for x in(-10.9,-7.2,-4.1,4.1,7.2,10.6):
  for y in(-7.9,-5.9,-.9,1.1) if abs(x)<9 else(-7.3,-2.6,-.4):
    if any(abs(x-a)<1.75 and abs(y-b)<1.45 for a,b in COL):continue
    TB.append((x,y))
for x in(-11.2,-7.4,-4.6,-1.9,1.2):
  for y in(4.7,6.7,8.7):
    if abs(x+1.9)<.1 and 0:continue
    if -1.0<x<1.0 :continue
    if any(abs(x-a)<1.75 and abs(y-b)<1.45 for a,b in COL):continue
    TB.append((x,y))
TB=[p for i,p in enumerate(TB) if not(abs(p[0]-1.2)<.1) and not(abs(p[0]+1.9)<.1 and p[1]<4)]
for i,(x,y) in enumerate(TB):inst(TS,f'TABLE_{i+1:02d}',PR,(x+R.gauss(0,.05),y+R.gauss(0,.04),0),R.gauss(0,.012))
print('tables',len(TB))
# ---- what lunch leaves on them
def mk(n,fn):b=MB(n);fn(b);return b.mesh()
def cup(b):b.lathe([(0,.001),(.030,.001),(.043,.115),(.045,.118),(.042,.116),(.029,.006),(0,.006)],'cupc',n=20);b.lathe([(0,.075),(.0375,.075)],'juice',n=20);b.lathe([(.0300,.008),(.0365,.072)],'juice',n=20);b.tube([(.01,0,.02),(-.02,.005,.17),(-.035,.008,.19)],.0035,'black',6)
def tray(b):
  b.lathe([(0,.002),(.075,.002),(.095,.035),(.102,.036),(.102,.038)],'foil',n=24)
  r=random.Random(2)
  for i in range(26):a=r.uniform(0,6.283);q=r.random()**.5*.075;b.box((math.cos(a)*q,math.sin(a)*q,.015+r.random()*.012),(.026,.018,.012),r.choice(('food2','food4','food1')),.004,rot=(r.random(),r.random(),a))
def plate(b):
  b.lathe([(0,.004),(.08,.004),(.115,.018),(.118,.018),(.08,0)],'white',n=28);r=random.Random(3)
  for i in range(5):
    a=i*1.25;p=Vector((math.cos(a)*.045,math.sin(a)*.045,.012));vs=[p+Vector((math.cos(a+k*2.094)*.034,math.sin(a+k*2.094)*.034,0)) for k in range(3)]+[p+Vector((0,0,.045))];b.add(vs,[[0,1,3],[1,2,3],[2,0,3],[0,2,1]],'food2' if i%2 else 'food1',None,True)
def bagp(b):
  r=random.Random(4);n=14;vs=[]
  for k,(z,q) in enumerate(((0,.9),(.05,1.),(.11,.93),(.16,.72),(.19,.45))):vs+=[(math.cos(j*6.283/n)*.085*q*r.uniform(.85,1.12),math.sin(j*6.283/n)*.055*q*r.uniform(.8,1.15),z+r.gauss(0,.006)*(k>0)) for j in range(n)]
  b.add(vs,[[k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j] for k in range(4) for j in range(n)]+[[4*n+j for j in range(n)]],'kraft')
def botl(b):b.lathe([(0,0),(.028,.002),(.030,.02),(.026,.07),(.030,.11),(.024,.14),(.012,.16),(.012,.168)],'orange',n=18);b.lathe([(.014,.166),(.014,.185),(0,.186)],'red',n=14)
def tea(b):b.lathe([(0,.001),(.022,.001),(.029,.062),(.031,.063),(.027,.06),(.021,.006)],'paper',n=18);b.lathe([(0,.052),(.0262,.052)],'food3',n=18)
IT=[mk(n,fn) for n,fn in(('cup',cup),('tray',tray),('plate',plate),('paperbag',bagp),('bottle',botl),('tea',tea))]
for i,(x,y) in enumerate(TB):
  for _ in range(R.choice((0,2,3,4,6))):
    k=R.choices(range(6),(3,2,2,1.4,2,3))[0];inst(IT[k],IT[k].name.upper(),PR,(x+R.uniform(-1.05,1.05),y+R.choice((-1,1))*R.uniform(.08,.27),.762),R.uniform(0,6))
# ---- serving counter along the east wall
k_=MB('COUNTER',SET);cx=11.35;ya,yb=-8.2,-3.6
for ya,yb,cn in((3.6,8.8,'red'),):
  yc=(ya+yb)/2;L=yb-ya;k_.box((cx,yc,.5),(.75,L,1.),'creamtile',along=None);k_.box((cx-.02,yc,1.02),(.86,L+.08,.05),'granite',.008);k_.box((cx-.385,yc,.96),(.02,L,.09),'edge')
  k_.box((cx+.1,yc,1.42),(.03,L-.2,.02),'steel')
  for y in np.arange(ya+.1,yb,1.02):
    k_.box((cx-.30,y,1.24),(.02,.02,.40),'steel');k_.box((cx+.2,y,1.24),(.02,.02,.40),'steel')
  k_.box((cx-.05,yc,1.45),(.56,L-.16,.014),'glass')
  k_.box((cx+.2,yc,2.55),(1.1,L+.2,.46),cn,.01);k_.box((X1-.02,yc,1.7),(.04,L,1.3),'creamtile',along=None);k_.box((X1-.35,yc,.45),(.6,L,.9),'steel',.01)
k_.obj();fd=MB('FOOD',PR)
for i,y in enumerate(np.arange(4.05,8.5,.68)):
  fd.box((cx-.05,y,1.075),(.42,.56,.05),'foil',.012);m=('food1','food2','food3','food4','green','food2','food1')[i%7]
  for _ in range(70):fd.box((cx-.05+R.uniform(-.17,.17),y+R.uniform(-.24,.24),1.10+R.random()*.035),(.05,.035,.022),m,.006,rot=(R.random(),R.random(),R.uniform(0,3)))
for i in range(6):fd.lathe([(0,0),(.115,0),(.13,.016),(.0,.012)],'white',(X1-.38,4.2+(i%3)*.3,.90+(i//3)*.02),24)
for y,m in((6.4,'steel'),(7.1,'steel'),(7.8,'foil')):fd.lathe([(0,0),(.20,0),(.21,.02),(.21,.30),(.215,.31),(.20,.32),(.05,.38),(.02,.40),(.02,.43),(0,.43)],m,(X1-.36,y,.90),26)
fd.obj()
def text(s,loc,size,face,m,al='CENTER',tilt=0):
  cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size;cu.align_x=al;cu.align_y='CENTER';cu.extrude=.003;cu.materials.append(bpy.data.materials[m]);o=bpy.data.objects.new('TEXT_'+s[:10],cu);PR.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,face+math.pi/2);return o
text('CAFETERIA',(cx-.36,6.2,2.55),.26,math.pi,'white')
# menu board behind the counter (sample dishes)
mb=MB('MENU_BOARD',PR)
for i in range(3):mb.box((X1-.06,4.6+i*1.6,1.92),(.03,1.4,.56),'navy',.006)
mb.obj()
for i,s in enumerate(('Singara\nSamucha\nCha','Khichuri\nBiryani\nFried rice','Noodles\nShawarma\nLemonade')):text(s,(X1-.08,4.6+i*1.6,1.92),.115,math.pi,'white')
# round YES! tags on strings, as in the 2023 pictures, and a clock
tg=MB('HANGING_TAGS',PR)
for i,(x,y) in enumerate(((-6,-6.2),(-1.6,-6.8),(2.6,-5.4),(6.6,-6.6),(-6.6,-1.2),(0.6,-1.4),(6.2,-.6),(-1.6,1.3))):
  z=2.62;tg.tube([(x,y,z+.10),(x,y,HC)],.0015,'black',4);tg.cyl((x,y-.004,z),.10,.008,'white',28,axis='Y');text('YES!',(x,y-.006,z),.075,-math.pi/2,'navy');text('YES!',(x,y+.006,z),.075,math.pi/2,'navy')
tg.obj()
# ---- picture places: framed row on the slate, posters on the columns, screens, table cards
def fr(w_,h_,p,face,m='edge',screen=False):
  M=Matrix.Translation(p)@Matrix.Rotation(face+math.pi/2,4,'Z');q=MB('FRAME',PR);q.box((0,.02,0),(w_+.09,.035,h_+.09),m,.006,M=M);q.obj();o=photo(w_,h_,Vector(p)+Vector((math.cos(face),math.sin(face),0))*.002,face,PH,color='#D9D5CC')
  if screen:o['screen']=1
  return o
for i,x in enumerate((-11.8,-10.3,-8.7,-7.2,-5.7,-4.1,-2.6,-1.1,.5,2.0)):fr((.9,.62)[i%3==1],(.66,.86)[i%3==1],Vector((x,Y1-.045,1.72)),-math.pi/2)
for i,y in enumerate((-9.0,-3.3,2.0,3.5,8.6)):fr(.62,.86,Vector((X0+.045,y,1.7)),0.)
fr(1.5,.85,Vector((6.6,Y1-.05,1.95)),-math.pi/2,'black',True);fr(1.5,.85,Vector((-6.4,Y0+.05,1.95)),math.pi/2,'black',True)
for i,x in enumerate((-11.,-9.4,-3.4,3.2,4.9,6.6,8.4,10.2)):fr((.6,.9)[i%2],(.84,.64)[i%2],Vector((x,Y0+.045,1.7)),math.pi/2)
for i,(x,y) in enumerate(COL):
  for fc in((-math.pi/2,),(-math.pi/2,0.),(-math.pi/2,math.pi),(-math.pi/2,),(math.pi/2,),(-math.pi/2,math.pi/2),(-math.pi/2,),(math.pi/2,))[i]:
    d=Vector((math.cos(fc),math.sin(fc),0));photo(.42,.594,Vector((x,y,1.62))+d*.468,fc,PH,tilt=R.gauss(0,.012))
cd_=MB('TABLE_CARDS',PR)
for i,(x,y) in enumerate(TB[::4]):
  for s_ in(-1,1):photo(.10,.14,(x+.2,y+s_*.022,.833),s_*math.pi/2,PH,lean=.28)
cd_.obj()
# ---- entrance lobby, garden outside the windows
lo=MB('LOBBY',SET);lo.quad((-3,Y0-3.6,0),(3,Y0-3.6,0),(3,Y0,0),(-3,Y0,0),'terra',[(-3,-3.6),(3,-3.6),(3,0),(-3,0)]);lo.box((0,Y0-3.7,1.5),(6.2,.2,3),'brick',along=None)
for s_ in(-1,1):lo.box((s_*3.1,Y0-1.95,1.5),(.2,3.4,3),'brick',along=None);lo.box((s_*(DW/2-.03),Y0-.15,1.2),(.06,.34,2.4),'frame',.004)
lo.box((0,Y0-1.95,3.),(6.2,3.6,.15),'white_');lo.box((0,Y0-.15,2.37),(DW,.34,.06),'frame',.004);lo.obj()
lf=[leafm('gleaf_a','#3E6A1C','#93B23C',.5),leafm('gleaf_b','#5C8326','#B9CB57',.5)];flat('bark','#4A3E34',.9,var=.3);T1=tree('gtree1',lf,'bark',5.,5,leaves=8000,leaf=(.2,.07));BB=bamboo('bamboo0',9,7.,61,.5,3000)
for i in range(7):inst(T1,'GTREE',OUT,(X0-4.6-R.uniform(0,2),-8+i*2.8,-1.2),i*1.3,1.)
for i in range(8):inst(BB,'BAMBOO',OUT,(X0-2.2-R.uniform(0,.6),-8+i*2.3,-1.),i*2.,1.)
flat('hedgeback','#6E8A3A',.95,var=.45);og=MB('GARDEN',OUT);og.box((X0-9.5,0,2),(.3,34,9),'hedgeback');og.quad((X0-10,-17,-1),(X0-.4,-17,-1),(X0-.4,17,-1),(X0-10,17,-1),'hedgeback');og.obj()
# ---- light
sky(2.0,'#9DBBD4','#F2EBDC');sun(LG,8.,40,205,'#FFE2B4',1.)
for i,(x,y) in enumerate(((-7.5,-6.6),(-2.2,-6.6),(2.8,-6.6),(7.6,-6.6),(-7.5,-1.2),(-2.2,-1.2),(2.8,-1.2),(7.6,-1.2))):area(LG,f'COFFER_{i+1}',(x,y,HC-.12),(x,y,0),(2.6,2.6),95,'#FFF3DF')
for i,(x,y) in enumerate(((-10.5,3.),(-10.5,8.2),(6.6,5.6),(10.4,-6.),(10.4,1.),(-11,-8.),(6.6,9.),(0.,-9.2))):area(LG,f'SOFFIT_{i+1}',(x,y,H-.03),(x,y,0),(2.2,1.6),55,'#FFEBCB')
area(LG,'WELL',(-1.8,5.9,HW-.05),(-1.8,5.9,0),(6,2.6),260,'#FFF0D8');area(LG,'COUNTER_GLOW',(11.2,6.2,2.28),(11.2,6.2,0),(.5,4.6),50,'#FFE3B8');area(LG,'LOBBY_L',(0,Y0-2,2.85),(0,Y0-2,0),(2,2),60,'#FFF0DC')
for i,(a,b) in enumerate(WB):area(LG,f'WIN_FILL_{i+1}',(X0-.05,(a+b)/2,(SI+HE)/2),(0,(a+b)/2,.4),(HE-SI,b-a),70,'#EAF2E2')
setup(.55);probe(LG,(X0-.35,Y0-.4,-.4),(X1+.4,Y1+.4,HW+.02),(44,34,12),20).data.intensity=1.35
walk([((0,Y0+.5,1.6),(-2,3,1.6)),((0,-7.6,1.6),(-3,3,1.8)),((0,-5.2,1.6),(4,3,1.6)),((0,-2.6,1.6),(-4,8,2.2)),((0,0,1.6),(-3,8,2.8)),((.1,2.6,1.6),(-3,8,3.2)),((.6,5.0,1.6),(-5,8,3.4)),((.8,7.4,1.6),(-6,Y1,2.2)),((3.2,7.,1.6),(11,6.4,1.6)),((5.6,6.6,1.6),(11.5,6.2,1.5)),((8.2,6.2,1.6),(11.5,6.2,1.4)),((7.4,3.6,1.6),(-2,-4,1.6)),((3.2,4.4,1.6),(-5,7,2.6))])
mark('SPOT_counter',(9.6,6.2,1.6),(11.6,6.2,1.3));mark('SPOT_table',(-1.3,1.0,1.25),(-4.4,-.4,.8));mark('SPOT_wall',(-1.9,9.1-1.6,1.6),(-3,Y1,1.7));mark('DOOR_corridor',(0,Y0-.6,0),(0,Y0-4,0))
k=0
for x,y in TB:
  for s_ in(-1,1):
    for q in(-.6,.6):k+=1;mark(f'SEAT_{k}',(x+q,y+s_*.68,.45),(x+q,y,.45))
bpy.context.scene.camera=cam('CAM_enter',(.9,-9.4,1.6),(-2.4,2,1.5),20);cam('CAM_well',(1.6,2.9,1.55),(-5.,8.6,2.5),20);cam('CAM_table',(-2.4,-2.3,1.25),(-4.6,-.8,.75),30);cam('CAM_counter',(7.6,3.9,1.6),(11.6,6.6,1.5),22)
save('/tmp/w/out/canteen.blend')
