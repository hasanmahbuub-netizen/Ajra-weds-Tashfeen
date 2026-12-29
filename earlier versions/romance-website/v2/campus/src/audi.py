# AUDI 801: raked crimson seats, honey wood walls, terracotta and honey back wall, dark curved ceiling (Anik's pictures 6 Dec 2022). Stage end is a guess.
from places import *
fresh();common();R=random.Random(801)
SET=coll('SET');PH=coll('PHOTOS');LG=coll('LIGHT');SE=coll('SEATS');PR=coll('PROPS')
pbr('honey','honeypanel',4.8,tint=(1.0,.86,.60,1),nrm=1.,rough=.7);pbr('honey2','ply',1.8,tint=(.92,.68,.36,1),rough=.7,nrm=.5);pbr('terrac','ply',1.8,tint=(.62,.25,.12,1),rough=.75,nrm=.5)
pbr('carpet','concrete',1.2,tint=hx('#4A4C50'),nrm=1.6,grime=.1,streak=False,spec=.15);pbr('nosing','concrete',1.2,tint=hx('#2A2B2E'),nrm=1.);pbr('stagewood','slat',2.2,tint=(.95,.72,.52,1),rough=.7)
flat('ceil','#4A2A1E',.20,coat=.35);flat('ceil_edge','#1C100C',.5);flat('down','#FFFFFF',.4,em=14,emc='#F6F4FF');flat('acslot','#C9C2B8',.5);flat('shell','#241511',.42)
def cloth(n,c,sh=.4,sc=900):
  m=flat(n,c,.86,spec=.2,sheen=sh,var=.10);g=G(m.node_tree,False);b=next(x for x in g.t.nodes if x.type=='BSDF_PRINCIPLED');o=g.n('TexCoord').outputs['Object'];bp=g.n('Bump',{'Height':g.noise(o,sc,2),'Strength':.25,'Distance':.001});g.put(b.inputs['Normal'],bp);return m
cloth('crimson','#76060F',.15);cloth('drape','#5E0912',.3,300);cloth('masking','#0C0C0E',.1,300);flat('leather','#1B1B1D',.42,spec=.45);pbr('tabwood','darkwood',1.,tint=(1.25,.95,.8,1),rough=.45,nrm=.4);flat('exit','#1E9A4A',.5,em=2.,emc='#3BE07A')
CY=-22.;R0=25.;N=12;RI=.18;W=11.;RB=39.2;AI=.158;AW=.68
def P(r,x,z):return (x,CY+math.sqrt(r*r-x*x),z)
def pol(r,a,z=0):return Vector((r*math.sin(a),CY+r*math.cos(a),z))
def zf(r):return max(0,min(N,math.floor(r-(R0-.45))))*RI if r>=R0-.45 else 0.
xs=np.linspace(-W-.2,W+.2,45)
f=MB('FLOOR',SET);f.quad((-W-.2,-.3,0),(W+.2,-.3,0),(W+.2,4,0),(-W-.2,4,0),'carpet',[(-W,-.3),(W,-.3),(W,4),(-W,4)])
for k in range(1,N+1):
  r=R0-.45+k;r1=r+1 if k<N else RB+.6;z=k*RI
  for a,b in zip(xs[:-1],xs[1:]):
    q=[P(r,a,z),P(r,b,z),P(r1,b,z),P(r1,a,z)];f.quad(*q,'carpet',[(v[0],v[1]) for v in q]);f.quad(P(r,a,z-RI-.02),P(r,b,z-RI-.02),P(r,b,z),P(r,a,z),'carpet',[(a,0),(b,0),(b,RI),(a,RI)])
    q=[P(r-.004,a,z+.004),P(r-.004,b,z+.004),P(r+.05,b,z+.004),P(r+.05,a,z+.004)];f.quad(*q,'nosing',[(v[0],v[1]) for v in q])
f.obj()
# ---- walls
w=MB('WALLS',SET);TOP=7.4
for s_ in(-1,1):
  a,b=(-.2,18.) ;x=s_*W;q=[(x,a,0),(x,b,0),(x,b,TOP),(x,a,TOP)];q=q if s_<0 else q
  w.quad(*q,'honey',[(a,0),(b,0),(b,TOP),(a,TOP)]);w.box((s_*(W+.16),9,TOP/2),(.3,19,TOP),'concrete')
  w.tube([(x-s_*.03,CY+math.sqrt((R0-.45+k)**2-x*x),k*RI+.14) for k in range(0,N+1)],.0,'shell',4) if 0 else None
w.obj()
bw=MB('BACK_WALL',SET);n=18;am=math.asin((W+.3)/RB);da=2*am/n;ZB=N*RI;DA=.80/RB   # door half-angle
DOORA=(-AI,AI)
for i in range(n):
  a0=-am+i*da;a1=a0+da;mt=('terrac','honey2')[i%2];off=(0,.05)[i%2]
  for j in range(6):
    b0=a0+da*j/6;b1=a0+da*(j+1)/6;mid=(b0+b1)/2;bul=lambda t:RB-off-.07*math.sin(math.pi*t)
    p0,p1=pol(bul(j/6),b0),pol(bul((j+1)/6),b1);lo=ZB
    if any(abs(mid-d)<DA for d in DOORA):lo=ZB+2.35
    bw.add([(p0.x,p0.y,lo),(p1.x,p1.y,lo),(p1.x,p1.y,TOP),(p0.x,p0.y,TOP)],[[0,1,2,3]],mt,[[(b0*RB,lo),(b1*RB,lo),(b1*RB,TOP),(b0*RB,TOP)]],True)
  bw.box(pol(RB+.01,a0,(ZB+TOP)/2),(.03,.05,TOP-ZB),'shell',rz=-a0)
for d in DOORA:   # door jambs, open leaves and a lit lobby behind
  M=Matrix.Translation(pol(RB,d,ZB))@Matrix.Rotation(-d,4,'Z')
  for s_ in(-1,1):bw.box((s_*.80,.08,1.19),(.09,.42,2.42),'darkwood',.004,M=M);bw.box((s_*.74,.68,1.16),(.045,.78,2.3),'darkwood',.006,M=M);bw.cyl((s_*.70,.92,1.05),.012,.0,'steel',8,M=M)
  bw.box((0,.08,2.40),(1.69,.42,.09),'darkwood',.004,M=M)
  bw.box((0,2.6,-.05),(4.4,4.6,.1),'hallfloor',M=M);bw.box((0,4.9,1.6),(4.4,.12,3.3),'wall',M=M);bw.box((0,2.6,3.05),(4.4,4.6,.1),'wall',M=M)
  for s_ in(-1,1):bw.box((s_*2.2,2.6,1.6),(.12,4.6,3.3),'wall',M=M);bw.box((s_*1.55,.34,1.6),(1.4,.06,3.3),'wall',M=M)
  bw.box((0,-.05,2.66),(.42,.04,.17),'exit',.006,M=M)
bw.obj()
# ---- ceiling: five dark glossy waves with slots between
c=MB('CEILING',SET);DL=[];nw=5;y0,y1=-.35,18.;Lw=(y1-y0)/nw;dl=MB('DOWNLIGHTS',SET);ac=MB('AC_SLOTS',SET)
def zc(i,t):y=y0+(i+t)*Lw;return 6.75-.075*y-.42*math.sin(math.pi*min(1,t*1.0))**1.0*(.55+.45*t)+.12*t
for i in range(nw):
  m_=14;pr=[(y0+(i+t)*Lw,zc(i,t)) for t in np.linspace(0,.965,m_)]
  for (a,za),(b,zb) in zip(pr[:-1],pr[1:]):c.add([(-W,a,za),(-W,b,zb),(W,b,zb),(W,a,za)],[[0,1,2,3]],'ceil',[[(-W,a),(-W,b),(W,b),(W,a)]],True)
  b,zb=pr[-1];c.quad((-W,b,zb),(-W,b,zb+.5),(W,b,zb+.5),(W,b,zb),'ceil_edge')
  for t in((.28,.72)):
    y=y0+(i+t)*Lw;z=zc(i,t);sl=(zc(i,t+.02)-zc(i,t-.02))/(.04*Lw)
    for x in np.linspace(-9.2,9.2,8)+(0 if t<.5 else .65):
      M=Matrix.Translation((x,y,z-.004))@Matrix.Rotation(math.atan(sl),4,'X');dl.lathe([(.088,-.004),(.105,-.014),(.118,0)],'white',n=22,M=M);dl.lathe([(0,-.004),(.088,-.005)],'down',n=22,M=M)
  t=.5;y=y0+(i+t)*Lw;z=zc(i,t)
  for x in(-7.6,-2.6,2.6,7.6):
    for q in range(6):ac.box((x,y-.10+q*.04,z-.012+.0),(1.2,.014,.012),'acslot')
c.box((0,9,7.7),(23,20,.2),'black');c.obj();dl.obj();ac.obj()
# ---- stage (guess): timber apron, proscenium, crimson drapes, screen
SH=.80;SX=8.6;SY=-6.2;st=MB('STAGE',SET)
st.quad((-W,SY,SH),(W,SY,SH),(W,.5,SH),(-W,.5,SH),'stagewood',[(-W,SY),(W,SY),(W,.5),(-W,.5)]);st.quad((-SX,.5,0),(SX,.5,0),(SX,.5,SH),(-SX,.5,SH),'honey2',[(-SX,0),(SX,0),(SX,SH),(-SX,SH)]);st.box((0,.485,SH-.02),(2*SX,.07,.05),'darkwood',.006);st.box((0,.515,.05),(2*SX,.03,.10),'shell')
for s_ in(-1,1):
  st.box((s_*(SX+(W-SX)/2),.15,TOP/2),(W-SX,.7,TOP),'honey',along=None);st.box((s_*(SX+.02),.15,TOP/2),(.10,.78,TOP),'terrac',.01,along=2)
  for k in range(4):st.box((s_*7.3,.5+(4-k)*.14,(k+1)*.08),(1.5,(4-k)*.28,(k+1)*.16),'stagewood',.004)
  st.box((s_*(W+.1),-3,3.7),(.2,7,7.6),'masking')
st.box((0,.15,6.45),(2*SX,.7,1.7),'terrac',along=0);st.box((0,SY-.1,3.7),(2*W,.2,7.6),'masking');st.box((0,-3,7.3),(2*W,7,.1),'masking');st.obj()
def drape(name,x0,x1,y,z0,z1,m,fold=.16,amp=.055,seed=1):
  r=random.Random(seed);n=int((x1-x0)/fold*8);nz=9;vs=[];ph=r.random()*6
  for j in range(nz):
    t=j/(nz-1);am_=amp*(1.15-.35*t)
    for i in range(n+1):x=x0+(x1-x0)*i/n;u=(x-x0)/fold*6.283;vs.append((x+.012*math.sin(u*.5+j*.4),y+am_*math.sin(u+ph+.35*math.sin(u*.23)+.12*j*math.sin(u*.11))+.02*math.sin(u*.17),z0+(z1-z0)*t))
  b=MB(name,SET);b.add(vs,[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(nz-1) for i in range(n)],m,None,True);return b.obj()
drape('DRAPE_BACK',-W,W,-5.4,SH+.02,7.,'drape',.22,.07,2);drape('DRAPE_L',-SX,-6.5,-.55,SH+.02,6.6,'drape',.17,.07,3);drape('DRAPE_R',6.5,SX,-.55,SH+.02,6.6,'drape',.17,.07,4);drape('PELMET',-SX,SX,-.42,5.15,6.6,'drape',.2,.05,5)
for i,y in enumerate((-2.,-3.6)):
  drape(f'LEG_L{i}',-W,-7.4,y,SH+.02,7.,'masking',.2,.05,6+i);drape(f'LEG_R{i}',7.4,W,y,SH+.02,7.,'masking',.2,.05,8+i)
s=MB('SCREEN',PR);sw,sh=6.0,3.375;sz=SH+.62+sh/2;s.box((0,-4.98,sz),(sw+.16,.05,sh+.16),'black',.008);s.box((0,-4.98,sz+sh/2+.16),(sw+.4,.12,.12),'white',.02);s.obj();o=photo(sw,sh,(0,-4.95,sz),math.pi/2,PH);o['screen']=1
# lectern, a covered table set back, roll-up banners
l_=MB('LECTERN',PR);l_.box((4.7,-1.5,SH+.54),(.58,.40,1.06),'honey2',.012,along=2);l_.box((4.7,-1.5,SH+1.10),(.70,.52,.045),'darkwood',.01,rot=(-.22,0,0));l_.box((4.7,-1.5,SH+.04),(.66,.48,.08),'darkwood',.01);l_.tube([(4.6,-1.6,SH+1.13),(4.58,-1.62,SH+1.3),(4.6,-1.7,SH+1.42)],.006,'black',8);l_.tube([(4.6,-1.7,SH+1.42),(4.605,-1.73,SH+1.46)],.013,'black',10);l_.obj();photo(.34,.40,(4.7,-1.294,SH+.68),math.pi/2,PH)
for s_ in(-1,1):
  x=s_*5.7;b=MB('ROLLUP',PR);b.box((x,-.05-1.0*0,SH+.05),(.90,.22,.09),'steel',.02);b.tube([(x,-.10,SH+.05),(x,-.10,SH+2.06)],.010,'steel',8);b.box((x,-.07,SH+2.06),(.87,.035,.03),'steel',.004);b.box((x,-.075,SH+1.07),(.85,.006,1.95),'white');b.obj();photo(.85,1.95,(x,-.068,SH+1.07),math.pi/2,PH)
# ---- chairs: folded up, or down with the tablet out
def chair(name,down,tab):
  b=MB(name);t=.20
  T=Matrix.Translation((0,.10,.42))@Matrix.Rotation(-t,4,'X')
  b.box((0,0,.36),(.50,.12,.76),'crimson',.05,M=T,seg=3);b.box((0,.066,.34),(.46,.03,.70),'shell',.012,M=T,seg=2)
  for x in(-.075,0,.075) if 0 else():b.box((x,-.062,.24),(.004,.004,.40),'shell',M=T)
  b.box((0,-.050,.605),(.285,.045,.235),'leather',.02,M=T,seg=3);b.box((0,.0,.735),(.285,.135,.03),'leather',.013,M=T,seg=2)
  for s_ in(-1,1):b.box((s_*.155,-.052,.22),(.010,.018,.44),'shell',.003,M=T);b.box((s_*.205,-.058,.33),(.075,.045,.66),'crimson',.02,M=T,seg=2)
  if down:b.box((0,-.17,.425),(.46,.46,.12),'crimson',.045,seg=3);b.box((0,-.16,.36),(.42,.42,.03),'shell',.01)
  else:
    Q=Matrix.Translation((0,.04,.43))@Matrix.Rotation(-1.20,4,'X');b.box((0,-.20,.0),(.45,.43,.11),'crimson',.045,M=Q,seg=3);b.box((0,-.20,-.062),(.42,.40,.025),'shell',.01,M=Q)
  for s_ in(-1,1):
    x=s_*.285;b.box((x,-.05,.33),(.040,.36,.56),'shell',.012);b.box((x,-.05,.035),(.07,.44,.05),'shell',.012)
    b.box((x,-.09,.635),(.062,.42,.032),'tabwood',.014,seg=2)
  if tab:
    pts=[(.27,-.16),(.27,-.52),(.235,-.56),(-.13,-.56),(-.18,-.52),(-.18,-.42),(-.13,-.36),(.04,-.33),(.10,-.28),(.12,-.16)];k=len(pts)
    vs=[(x,y,z) for z in(.668,.688) for x,y in pts];b.add(vs,[list(range(k))[::-1]*1,[k+i for i in range(k)]]+[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k)],'tabwood');b.tube([(.27,-.2,.63),(.25,-.24,.672)],.011,'steel',8)
  else:b.box((.255,-.10,.47),(.016,.34,.27),'tabwood',.007)
  me=b.mesh();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=.9);return me
CH=[chair('chair_up',0,0),chair('chair_down',1,0),chair('chair_tab',1,1)];PI_=.585;ns=0;open_=[]
for k in range(N):
  r=R0+k+.12;z=k*RI;row=[]
  x0=r*AI+AW;x1=W-1.02;m_=int((x1-x0)/PI_);row+=[s_*(x0+PI_*(j+.5))/r for j in range(m_) for s_ in(-1,1)]
  hw=r*AI-AW;mc=int(2*hw/PI_);row+=[((j-(mc-1)/2)*PI_)/r for j in range(mc)]
  for a in sorted(row):
    p=pol(r,a,z)
    if p.y<2.2:continue
    ns+=1;v=R.random();me=CH[0 if v<.66 else 1 if v<.88 else 2];ob=inst(me,f'CHAIR_{ns}',SE,p,-a);mark(f'SEAT_{ns}',p+Vector((0,-.12,.46)),(0,-2,2.6))
    if me is CH[2]:open_.append((p,a))
print('chairs',ns)
nb=MB('NOTES',PR)
for i,(p,a) in enumerate(open_[::3][:14]):
  M=Matrix.Translation(p)@Matrix.Rotation(-a,4,'Z');b=Matrix.Rotation(.2,4,'Z');nb.box((.06,-.44,.697),(.22,.17,.012),'white',.002,M=M)
  if i%2:nb.lathe([(0,0),(.032,.002),(.033,.10),(.030,.15),(.014,.19),(.013,.205)],'glass',n=16,M=M@Matrix.Translation((-.10,-.47,.689)));nb.lathe([(.015,.203),(.015,.225),(0,.226)],'crimson',n=12,M=M@Matrix.Translation((-.10,-.47,.689)))
  me=photo(.205,.155,(M@Vector((.06,-.44,.7045))),-math.pi/2-a,PH,lean=-math.pi/2)
nb.obj()
# ---- back of the hall: framed places on the panels, camera tripods, sound desk; side wall frames, speakers
def fr(w_,h_,p,face,m='shell'):
  M=Matrix.Translation(p)@Matrix.Rotation(face+math.pi/2,4,'Z');q=MB('FRAME',PR);q.box((0,.02,0),(w_+.05,.03,h_+.05),m,.005,M=M);q.obj();return photo(w_,h_,Vector(p)+Vector((math.cos(face),math.sin(face),0))*.004,face,PH)
for i in range(1,n-1):
  a=-am+(i+.5)*da
  if any(abs(a-d)<DA+.022 for d in DOORA):continue
  fr(.50,.70,pol(RB-.175,a,ZB+1.62),-math.pi/2-a)
for s_ in(-1,1):
  for i,k in enumerate((1.6,4.2,6.8,9.4)):
    y=CY+math.sqrt((R0+k)**2-W*W);fr((.9,.62)[i%2],(.64,.86)[i%2],Vector((s_*(W-.045),y,zf(R0+k)+1.78)),math.pi if s_>0 else 0.)
tp=MB('TRIPODS',PR)
for a in(-.055,.075):
  p=pol(37.6,a,ZB)
  for j in range(3):q=j*2.094+.5;tp.tube([p+Vector((math.cos(q)*.42,math.sin(q)*.42,0)),p+Vector((0,0,1.12))],.013,'black',8)
  tp.tube([p+Vector((0,0,.9)),p+Vector((0,0,1.42))],.014,'black',8);tp.box(p+Vector((0,0,1.52)),(.13,.16,.12),'blackplastic',.015);tp.cyl(p+Vector((0,-.08,1.52)),.042,-.13,'blackplastic',20,axis='Y');tp.tube([p+Vector((0,.05,1.40)),p+Vector((.05,.42,1.26))],.008,'black',8)
tp.obj();sp_=MB('SPEAKERS',PR)
for s_ in(-1,1):
  for i in range(4):sp_.box((s_*9.7,.68+i*.012,4.9-i*.29),(.62,.34,.27),'blackplastic',.02,rot=(-.05*i-.05,0,0))
  for y in(6.,11.5):sp_.box((s_*(W-.17),y,4.9),(.26,.30,.44),'blackplastic',.02,rot=(0,s_*.2,0))
sp_.obj()
def text(st_,loc,size,face,m):
  cu=bpy.data.curves.new('t','FONT');cu.body=st_;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.004;cu.materials.append(bpy.data.materials[m]);o=bpy.data.objects.new('TEXT_'+st_[:8],cu);PR.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,face+math.pi/2)
flat('brass','#C9A25A',.3,1.);text('AUDI 801',(0,.515,6.0),.42,math.pi/2,'brass')
# ---- light
sky(.02,'#101216','#101216')
for i in range(nw):
  y=y0+(i+.5)*Lw;z=zc(i,.5)-.12
  for x in(-7.,0,7.):area(LG,f'HOUSE_{i+1}{"LCR"[int(x/7)+1]}',(x,y,z),(x,y,0),(5.,1.8),170,'#FFF1DE')
for s_ in(-1,1):
  area(LG,f'WASH_{"L" if s_<0 else "R"}',(s_*9.4,9,5.35),(s_*W,9,2.4),(15,.3),150,'#FFE2B0')
  area(LG,f'LOBBY_{"L" if s_<0 else "R"}',pol(41.6,s_*AI,ZB+2.9),pol(41.6,s_*AI,ZB),(2,2),90,'#FFF6E8')
area(LG,'BACK_WASH',(0,14.6,5.1),(0,17.,3.4),(16,.3),160,'#FFE2B8')
for x in(-4.5,0,4.5):area(LG,f'STAGE_{x}',(x,.0,5.0),(x*.8,-3.4,1.2),(1.4,.5),190,'#FFE9CB')
area(LG,'DRAPE_UP',(0,-4.2,6.6),(0,-5.4,3.),(15,.3),220,'#FFD9B8');area(LG,'APRON',(0,3.2,5.9),(0,.6,.6),(10,.6),120,'#FFEFD8')
setup(.35);probe(LG,(-W-.35,-6.5,-.4),(W+.35,17.7,7.3),(32,34,14),25).data.intensity=1.3
wp=[]
for r in(38.,35.6,33.2,30.8,28.4,26.):p=pol(r,-AI,zf(r)+1.6);wp.append((p,(0,-4,2.6)))
wp+=[((-4.2,2.0,1.6),(2,14,2.6)),((-1.8,2.1,1.6),(0,16,2.8)),((1.,2.1,1.6),(0,16,2.8)),((3.6,2.1,1.6),(0,-4,2.8)),((6.,2.0,1.6),(0,-4,2.6)),((7.3,-.05,SH+1.6),(0,-3,2.2)),((5.4,-2.9,SH+1.6),(0,12,2.6)),((2.8,-2.4,SH+1.6),(0,16,2.8)),((0,-1.8,SH+1.6),(0,17,2.8))]
walk(wp);mark('SPOT_stage',(0,-1.2,SH+1.6),(0,17,2.8));mark('SPOT_middle',pol(31.,-AI,zf(31)+1.6),(0,-5,2.8));mark('SPOT_seat',pol(R0+5.1,0,zf(R0+5.1)+1.2),(0,-5,2.7));mark('DOOR_corridor',pol(RB+.4,-AI,ZB),pol(RB+4,-AI,ZB))
bpy.context.scene.camera=cam('CAM_enter',pol(38.4,-AI,ZB+1.65),(1.6,-3,1.6),20);cam('CAM_stage',(1.6,-1.6,SH+1.6),(-.8,14,2.5),20);cam('CAM_seats',pol(R0+4.4,.10,zf(R0+4.4)+1.45),(-5,14.5,2.3),22);cam('CAM_front',(-2.6,8.,3.),(1.2,-5,2.4),22)
save('/tmp/w/out/audi.blend')
