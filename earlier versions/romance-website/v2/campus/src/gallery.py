# NSU "gallery": the tall open hall with tan tiled stepped seats, grey stone wall, bamboo behind (Anik's pictures 20 Oct 2022, 14 Feb 2023, 18 May 2023)
from places import *
fresh();common();R=random.Random(12)
SET=coll('SET');PH=coll('PHOTOS');LG=coll('LIGHT');OUT=coll('OUTSIDE');PR=coll('PROPS');bammats()
pbr('tan','tantile',3.2,tint=(1.0,1.04,1.12,1));pbr('tanhall','tantile',4.2,tint=(.98,1.0,1.06,1),grime=.12,streak=False);pbr('stone','stonegrey',3.,tint=(1.45,1.42,1.38,1),nrm=1.2,grime=.12);pbr('stonelow','stonegrey',3.,tint=(1.5,1.36,1.2,1),nrm=1.2,grime=.1)
pbr('cream','plaster',3.,tint=hx('#F2DFB4'),grime=.35);pbr('beam','plaster',3.,tint=hx('#F0DCB0'),nrm=2.,grime=.55);flat('panelblack','#2B2728',.75,var=.1);flat('benchgrey','#6E6A62',.8);flat('ochre','#D9A84E',.7,var=.05)
# paint that has come off the old window bay
m=new('peel');g=G(m.node_tree);p=g.n('NewGeometry').outputs['Position'];k=g.sm(g.noise(p,2.6,7,.68),.50,.53);g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(k,hx('#8F8A7E'),hx('#EAD6A6')),'Roughness':.85,'Normal':g.n('Bump',{'Height':k,'Strength':.35,'Distance':.01})}))
m=new('newsprint');g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap');l=g.n('TexNoise',{'Vector':g.n('Mapping',{'Vector':uv,'Scale':(40,220,1)}),'Scale':1.,'Detail':2});p=g.n('NewGeometry').outputs['Random Per Island'];g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('MULTIPLY',g.sm(l.outputs[0],.52,.62),.45),g.mix(p,hx('#C7A273'),hx('#E6CFA4')),hx('#5D4A38')),'Roughness':.85}))
W=7.;RISE,GO,NT=.42,.98,7;TOP=NT*RISE;YT=NT*GO;YB=YT+2.0;H=9.6;Y0=-16.
# ---- seats: seven wide tiers, two flights of half steps cut in
S=MB('SEAT_STEPS',SET);AIS=((-1.05,.95),(4.3,6.0))
def top(a,b,y0,y1,z):S.quad((a,y0,z),(b,y0,z),(b,y1,z),(a,y1,z),'tan',[(a,y0),(b,y0),(b,y1),(a,y1)])
def front(a,b,y,z0,z1):S.quad((a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1),'tan',[(a,z0),(b,z0),(b,z1),(a,z1)])
for i in range(NT):
  y=i*GO;z=(i+1)*RISE;xs=[-W]+[q for a in AIS for q in a]+[W]
  for a,b in zip(xs[::2],xs[1::2]):
    S.box(((a+b)/2,y+GO/2+.01,z-.012),(b-a,GO+.02,.024),'tan',.006,along=None);front(a,b,y,z-RISE,z-.02)
  for a,b in AIS:
    front(a,b,y+.0,z-RISE,z-RISE/2);top(a,b,y,y+GO/2,z-RISE/2);front(a,b,y+GO/2,z-RISE/2,z);top(a,b,y+GO/2,y+GO,z)
    for x in(a,b):S.quad((x,y,z-RISE),(x,y+GO,z-RISE),(x,y+GO,z),(x,y,z),'tan',[(y,z-RISE),(y+GO,z-RISE),(y+GO,z),(y,z)])
top(-W,W,YT,YB+.3,TOP);S.obj()
# ---- shell
F=MB('HALL_FLOOR',SET);F.quad((-W-4,Y0-1.5,0),(W+4,Y0-1.5,0),(W+4,0,0),(-W-4,0,0),'tanhall',[(-W-4,Y0-1.5),(W+4,Y0-1.5),(W+4,0),(-W-4,0)]);F.obj()
w=MB('SIDE_WALLS',SET)
# left wall: cream, with stone cladding rising along the seats
w.box((-W-.15,(Y0+YB)/2,H/2+.5),(.3,YB-Y0+.6,H+1),'cream',along=None)
sl=lambda y:max(2.5,2.5+(y/GO)*RISE*.98)
ys=[-3.2,0,YT,YB+.02]
for a,b in zip(ys[:-1],ys[1:]):
  za,zb=sl(a),sl(b);v=[(-W+.05,b,max(0,b/GO*RISE*.0)-.02),(-W+.05,a,-.02),(-W+.05,a,za),(-W+.05,b,zb)];w.quad(*v,'stone',[(q[1],q[2]) for q in v]);t=[(-W,b,zb),(-W+.05,b,zb),(-W+.05,a,za),(-W,a,za)];w.quad(*t,'trim')
w.quad((-W,-3.2,0),(-W+.05,-3.2,0),(-W+.05,-3.2,2.5),(-W,-3.2,2.5),'trim')
w.box((-W+.13,YT/2+.9,7.1),(.26,YB+.6,.55),'beam',.02,along=None)
# right wall: open bays onto the bamboo beside the seats, closed cream wall further down with a bright panel
PR_=(YB,4.6,.4,-3.8)
for y in PR_:w.box((W+.2,y,H/2+.5),(.6,.6,H+1),'beam',.015,along=None)
for a,b in zip(PR_[1:],PR_[:-1]):
  y=(a+b)/2;L=b-a-.6;zb=max(1.05,(max(0,min(b,YT))/GO)*RISE+1.0);w.box((W+.2,y,zb/2),(.34,L,zb),'stonelow',along=None);w.box((W+.2,y,zb+.03),(.42,L,.06),'trim',.01);w.box((W+.2,y,6.1),(.45,L,.8),'beam',.015,along=None);w.box((W+.2,y,H+.0),(.45,L,2.),'beam',.015,along=None)
  for k in(.28,.52):w.tube([(W+.15,a+.3,zb+k),(W+.15,b-.3,zb+k)],.022,'steel',8)
w.box((W+.2,(Y0-3.8)/2+.0,H/2+.5),(.3,-3.8-Y0-.3,H+1),'cream',along=None);w.obj()
# back wall: piers, low stone wall, rail, one blocked bay with old paint
b=MB('BACK_WALL',SET);px=(-W,-3.6,0.,3.6,W)
for x in px:b.box((x,YB+.2,H/2+.5),(.62,.6,H+1),'beam',.015,along=None)
for i,(a,c) in enumerate(zip(px[:-1],px[1:])):
  x=(a+c)/2;L=c-a-.62;b.box((x,YB+.2,6.15),(L,.45,.75),'beam',.015,along=None);b.box((x,YB+.2,H+.0),(L,.45,1.9),'beam',.015,along=None)
  if i==0:
    b.box((x,YB+.25,(TOP+5.8)/2),(L,.2,5.8-TOP),'cream',along=None);b.box((x+.1,YB+.12,TOP+1.75),(1.5,.08,1.7),'peel',along=None)
    for q in(-1,1):b.box((x+.1+q*.8,YB+.08,TOP+1.75),(.1,.14,1.9),'beam')
    for q in(-1,1):b.box((x+.1,YB+.08,TOP+1.75+q*.9),(1.7,.14,.1),'beam')
    b.box((x,YB+.25,7.6),(L,.15,2.2),'peel',along=None)
  else:
    b.box((x,YB+.2,TOP+.5),(L,.34,1.0),'stonelow',along=None);b.box((x,YB+.2,TOP+1.03),(L,.44,.07),'trim',.012)
    for k in(.30,.56):b.tube([(a+.3,YB+.2,TOP+1.03+k),(c-.3,YB+.2,TOP+1.03+k)],.024,'steel',10)
b.obj()
# ceiling: deep beams with flaking cream paint
c=MB('CEILING',SET);c.box((0,(Y0+YB)/2,H+.95),(2*W+1.2,YB-Y0+1.2,.3),'beam',along=None)
for y in(YB-.2,4.6,.4,-3.8,-8.,-12.2,Y0+.2):c.box((0,y,H+.35),(2*W+.4,.45,1.0),'beam',.02,along=None)
for x in(-3.6,0,3.6):c.box((x,(Y0+YB)/2,H+.5),(.35,YB-Y0,.7),'beam',.02,along=None)
c.obj()
# ---- far side: brick pillars, the curved brown balcony, court beyond
f=MB('FAR_SIDE',SET);ZB=4.3
for x in(-6.6,-2.3,2.3,6.6):f.box((x,Y0,H/2+.5),(.8,.8,H+1),'brick',along=None)
f.box((0,Y0-.6,ZB),(2*W+1,2.6,.35),'beam',.02,along=None)
n=28;pts=[]
for i in range(n+1):
  t=i/n;x=-3.2+t*(W+3.0);yy=Y0+.9+2.6*math.sin(math.pi*min(1,t*1.05))**.8;pts.append((x,yy))
flat('bronze','#4B3328',.45,.2,var=.1)
for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
  f.quad((x0,y0,ZB-.2),(x1,y1,ZB-.2),(x1,y1,ZB+.75),(x0,y0,ZB+.75),'bronze',[(x0,0),(x1,0),(x1,1),(x0,1)]);f.quad((x0,y0-.12,ZB+.75),(x1,y1-.12,ZB+.75),(x1,y1-.12,ZB-.2),(x0,y0-.12,ZB-.2),'cream',[(x0,1),(x1,1),(x1,0),(x0,0)])
  f.quad((x0,y0,ZB+.75),(x1,y1,ZB+.75),(x1,y1-.12,ZB+.75),(x0,y0-.12,ZB+.75),'bronze');f.quad((x0,Y0-.2,ZB-.19),(x1,Y0-.2,ZB-.19),(x1,y1,ZB-.19),(x0,y0,ZB-.19),'cream',[(x0,0),(x1,0),(x1,2),(x0,2)]);f.quad((x0,y0,ZB+.0),(x1,y1,ZB),(x1,Y0-.2,ZB),(x0,Y0-.2,ZB),'terracotta',[(x0,y0),(x1,y1),(x1,Y0),(x0,Y0)])
f.tube([(x,y-.05,ZB+1.0) for x,y in pts],.025,'steel',8)
for i in range(0,n+1,3):f.tube([(pts[i][0],pts[i][1]-.05,ZB+.75),(pts[i][0],pts[i][1]-.05,ZB+1.0)],.012,'steel',6)
for k in(.45,.75,1.05):f.tube([(-W,Y0+.68,ZB+k),(-3.2,Y0+.68,ZB+k)],.02,'steel',8)
f.obj()
# ---- the ochre panel with the framed map-like relief on the hall wall
e=MB('OCHRE_PANEL',SET);e.box((-W+.03,-9.3,3.9),(.06,4.4,3.4),'ochre',.01,along=None);e.box((-W+.08,-9.3,3.95),(.05,2.7,2.0),'trim',.01)
for i in range(9):
  for j in range(7):
    if R.random()<.8:e.box((-W+.11,-9.3+(i-4)*.29,3.95+(j-3)*.27),(.02,R.uniform(.12,.27),R.uniform(.12,.25)),R.choice(('stonelow','cream','trim','stone')),.004,along=None)
e.obj()
# ---- black board with three big paper flowers, hung in the middle bay
q=MB('PAPER_FLOWER_BOARD',PR);BX,BY=1.8,YB-.12;q.box((BX,BY,TOP+2.75),(1.75,.10,3.3),'panelblack',.006,along=None)
def flower(cx,cz,r):
  for lay,(n_,r0,r1,dy) in enumerate(((34,.42,1.,.03),(28,.25,.78,.075),(20,.10,.52,.12),(12,.0,.28,.16))):
    for i in range(n_):
      a=i*6.283/n_+R.gauss(0,.04)+lay*.1;l=r*r1*R.uniform(.92,1.05);d=Vector((math.cos(a),0,math.sin(a)));wd=r*r1*7.2/n_
      A=Vector((cx,BY-.05-dy,cz))+d*r*r0*.5;Z=Vector((cx,BY-.055-dy*.75-R.uniform(0,.03),cz))+d*l;s_=Vector((-d.z,0,d.x))
      vs=[];N_=7
      for P_,rr in((A,wd*.12),(Z,wd*.5)):vs+=[P_+s_*rr*math.cos(j*6.283/N_)+Vector((0,-1,0))*rr*.45*math.sin(j*6.283/N_) for j in range(N_)]
      q.add(vs,[[j,(j+1)%N_,N_+(j+1)%N_,N_+j] for j in range(N_)],'newsprint',[[(j/N_*.2,0),((j+1)/N_*.2,0),((j+1)/N_*.2,l),(j/N_*.2,l)] for j in range(N_)],True)
flower(BX-.32,TOP+1.78,.44);flower(BX+.36,TOP+2.66,.44);flower(BX-.25,TOP+3.62,.44);q.obj()
# ---- pictures: prints on the hall wall, on easels, and pegged on strings over the stone
def frame(w_,h_,p,face,m='blackmetal'):
  M=Matrix.Translation(p)@Matrix.Rotation(face+math.pi/2,4,'Z');fr=MB('FRAME',PR)
  for z in(-h_/2-.02,h_/2+.02):fr.box((0,.012,z),(w_+.08,.03,.04),m,.004,M=M)
  for x in(-w_/2-.02,w_/2+.02):fr.box((x,.012,0),(.04,.03,h_),m,.004,M=M)
  fr.box((0,.02,0),(w_,.01,h_),m,M=M);fr.obj();photo(w_,h_,Vector(p)+Vector((math.cos(face),math.sin(face),0))*.004,face,PH)
for i,y in enumerate((-4.4,-5.6,-13.0,-14.2)):frame(.75,1.0,Vector((-W+.04,y,1.65)),0.)
for i,y in enumerate((-5.4,-7.0,-8.6,-10.2,-11.8,-13.4)):frame((1.1,.8)[i%2],(.8,1.05)[i%2],Vector((W+.0,y,1.7)),math.pi)
for i,(x,y,r_) in enumerate(((-3.6,-6.2,.5),(-4.2,-9.8,.2),(3.8,-8.,-.6),(4.2,-11.6,-.25))):
  a=-math.pi/2-r_*.9;ea=MB('EASEL',PR);M=Matrix.Translation((x,y,0))@Matrix.Rotation(a+math.pi/2,4,'Z')
  for s_ in(-1,1):ea.tube([(s_*.42,.0,0),(s_*.12,.10,1.95)],.018,'darkwood',6,M=M)
  ea.tube([(0,.62,0),(0,.12,1.9)],.018,'darkwood',6,M=M);ea.box((0,.02,.78),(.95,.06,.04),'darkwood',.004,M=M);ea.obj()
  d=Vector((math.cos(a),math.sin(a),0));frame((1.0,.75)[i%2],(.75,1.0)[i%2],Vector((x,y,1.33 if i%2 else 1.21))+d*.05,a,'darkwood')
st=MB('PRINT_STRINGS',PR)
for k,dz in enumerate((1.95,1.38)):
  P0=Vector((-W+.12,.6,.6/GO*RISE+dz));P1=Vector((-W+.12,6.6,6.6/GO*RISE+dz));L=[P0.lerp(P1,i/24)-Vector((0,0,.10*4*(i/24)*(1-i/24))) for i in range(25)];st.tube(L,.004,'black',4)
  for i in range(7):
    t=(i+.5)/7+R.gauss(0,.008);p=P0.lerp(P1,t)-Vector((0,0,.10*4*t*(1-t)));w_,h_=((.42,.30),(.28,.38))[(i+k)%2];photo(w_,h_,p+Vector((.012,0,-h_/2-.01)),0.,PH,tilt=R.gauss(0,.03));st.box(p+Vector((.012,0,-.012)),(.014,.012,.05),'ply')
st.obj()
# ---- things that stand about: slatted benches, pots, a wooden lectern, bins
pr=MB('BENCHES',PR)
for x,y,r_ in((-5.6,-7.6,math.pi/2),(5.5,-6.2,math.pi/2),(5.5,-10.6,math.pi/2),(-5.6,-12.8,math.pi/2)):
  M=Matrix.Translation((x,y,0))@Matrix.Rotation(r_,4,'Z')
  for i in range(5):pr.box((0,-.2+i*.1,.44),(1.8,.075,.035),'slat',.006,M=M)
  for s_ in(-.7,.7):pr.box((s_,0,.21),(.06,.42,.42),'blackmetal',.004,M=M)
pr.obj()
le=MB('LECTERN',PR);le.box((5.9,-2.3,.55),(.55,.45,1.1),'desk',.01);le.box((5.9,-2.36,1.13),(.62,.55,.05),'desk',.01,rot=(-.25,0,0));le.obj()
sh=[leafm('pot_a','#2F5A1E','#7FA63E'),leafm('pot_b','#4B7A26','#A3C04E')];cl=[clump(f'potplant{i}',sh,260,(.34,.14),20+i,fl=.35,flat_=1.) for i in range(3)];po=MB('POTS',PR)
for i,(x,y) in enumerate(((-6.4,-3.9),(6.4,-4.4),(-6.4,-15.1),(6.3,-15.1),(-6.4,YB-.45),(6.3,YB-.45),(-1.9,YB-.4))):
  z=TOP if y>0 else 0;po.lathe([(0,0),(.20,0),(.27,.40),(.29,.40),(.29,.46),(.25,.46),(.24,.40),(0,.40)],'redbrick',(x,y,z),20);inst(cl[i%3],'POTPLANT',PR,(x,y,z+.78),R.uniform(0,6),R.uniform(.40,.52))
po.obj()
# ---- outside: bamboo close behind the rail, garden trees, light sky; the court on the far side
B=[bamboo(f'bamboo{i}',11,9.5-.5*i,60+i,.6,5200) for i in range(3)]
for i in range(11):inst(B[i%3],'BAMBOO',OUT,(-4.5+i*1.35+R.gauss(0,.2),YB+1.6+R.uniform(0,.8),TOP-1.2),R.uniform(0,6),R.uniform(.9,1.1))
for i in range(9):inst(B[i%3],'BAMBOO',OUT,(W+1.7+R.uniform(0,.9),YB-.2-i*1.45,-.1),R.uniform(0,6),R.uniform(.95,1.15))
lf=[leafm('gleaf_a','#3E6A1C','#93B23C',.5),leafm('gleaf_b','#5C8326','#B9CB57',.5)];flat('bark','#4A3E34',.9,var=.3);T1=tree('gtree1',lf,'bark',8.,5,leaves=15000,leaf=(.24,.085));T2=tree('gtree2',lf,'bark',8.5,9,leaves=15000,leaf=(.22,.08))
for i in range(9):inst((T1,T2)[i%2],'GTREE',OUT,(-10+i*2.9+R.gauss(0,.5),YB+5.8+R.uniform(0,2.5),-1.),R.uniform(0,6),R.uniform(1.,1.3))
for i in range(6):inst((T1,T2)[i%2],'GTREE',OUT,(W+5.8+R.uniform(0,2),YB-i*3.2,-1.),R.uniform(0,6),R.uniform(1.,1.3))
flat('hedgeback','#5C7A2E',.95,var=.45);og=MB('GARDEN',OUT);og.box((0,YB+12,4),(60,.4,12),'hedgeback');og.box((W+13,0,4),(.4,50,12),'hedgeback');og.quad((-30,YB+.5,-1),(30,YB+.5,-1),(30,YB+14,-1),(-30,YB+14,-1),'hedgeback');og.quad((W+.5,-20,-.6),(30,-20,-.6),(30,YB+1,-.6),(W+.5,YB+1,-.6),'hedgeback')
og.quad((-45,-60,-.02),(45,-60,-.02),(45,Y0-1.4,-.02),(-45,Y0-1.4,-.02),'paver',[(-45,-60),(45,-60),(45,Y0),(-45,Y0)]);oy=-52
og.box((0,oy-3,14),(90,6,34),'brick',along=None);m=new('farpane');g=G(m.node_tree);ri=g.n('NewGeometry').outputs['Random Per Island'];g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('GREATER_THAN',ri,.5),hx('#1A2122'),hx('#A79F8B')),'Roughness':.3}))
for z in(1.2,4.8,8.4,12.,15.6,19.2,22.8):
  for x in range(-40,41,6):
    for k in range(3):og.quad((x-2.2+k*1.5,oy+.02,z),(x-2.2+k*1.5+1.42,oy+.02,z),(x-2.2+k*1.5+1.42,oy+.02,z+1.8),(x-2.2+k*1.5,oy+.02,z+1.8),'farpane')
    og.box((x,oy+.2,z-.12),(5.,.4,.13),'trim');og.box((x,oy+.2,z+1.9),(5.,.4,.13),'trim')
for x in range(-43,44,12):og.box((x,oy+.4,14),(1.,.9,34),'brick_light',along=None)
og.obj()
for i,(x,y) in enumerate(((-9,-24),(10,-27),(-16,-34),(18,-36))):inst((T1,T2)[i%2],'CTREE',OUT,(x,y,-.2),i,1.1)
# ---- light: late morning, sun through the bamboo side onto the stone wall
sky(2.2,'#8FB2D2','#F4EBD6',((.55,.45,.6),'#FFE9C4',4.));split_world(bpy.context.scene.world,2.2,1.5);sun(LG,9.,46,28,'#FFE2B0',1.)
for i,(a,c_) in enumerate(zip(px[1:-1],px[2:])):area(LG,f'BACK_FILL_{i}',((a+c_)/2,YB+.45,TOP+2.2),((a+c_)/2,0,1.),(2.9,2.2),170,'#EDF2D8')
area(LG,'COURT_FILL',(0,Y0-1.2,4.6),(0,0,1.5),(13,8),1700,'#F6F1E6');area(LG,'SIDE_FILL',(W+.5,2.2,4.2),(-3,1.5,1.5),(8,3),520,'#EFF2DA');setup(.75)
probe(LG,(-W-.35,Y0-1.6,-.4),(W+.6,YB+.7,H+1.),(26,42,18),30).data.intensity=2.6
# ---- where to stand, sit, go
walk([((0,Y0-.2,1.6),(0,0,2.4)),((0,-13.6,1.6),(-2,0,2.4)),((-.6,-11.2,1.6),(-W,-9.3,3.2)),((-.4,-8.7,1.6),(1.5,5,3.2)),((0,-6.2,1.6),(-3,5,3.)),((0,-3.7,1.6),(1.6,YB,4.4)),((-.05,-1.3,1.6),(1.8,YB,4.6)),((-.05,1.23,1.6+2.5*RISE),(-W,4,3.4)),((-.05,3.19,1.6+3.5*RISE),(1.8,YB,5.)),((-.05,5.15,1.6+5.5*RISE),(1.8,YB,5.4)),((.2,YT+.9,1.6+TOP),(0,-8,1.5)),((3.0,YT+.9,1.6+TOP),(-3,-6,1.5)),((-3.2,YT+.9,1.6+TOP),(3,-6,1.5))])
mark('SPOT_flowers',(.9,YT-.5,TOP+1.5),(BX,YB,TOP+2.7));mark('SPOT_stonewall',(-3.4,3.3,1.6+3*RISE),(-W,3.6,3.3));mark('SPOT_prints',(3.4,-9.,1.6),(W,-9,1.7));mark('DOOR_plaza',(0,Y0-1.2,0),(0,Y0-5,0))
k=0
for i in(1,2,3,4):
  for x in(-5.8,-4.6,-3.4,-2.2,1.9,3.1):k+=1;mark(f'SEAT_{k}',(x,i*GO+.28,(i+1)*RISE),(x,-20,(i+1)*RISE))
bpy.context.scene.camera=cam('CAM_enter',(-1.,-12.6,1.6),(.6,4,3.),20);cam('CAM_seats',(3.2,-1.6,1.5),(-3.6,6.5,3.4),22);cam('CAM_flowers',(-.6,4.6,TOP+.6),(1.8,YB,TOP+2.),28);cam('CAM_top',(3.,YT+1.,TOP+1.6),(-3.5,-9,1.2),20)
save('/tmp/w/out/gallery.blend')
