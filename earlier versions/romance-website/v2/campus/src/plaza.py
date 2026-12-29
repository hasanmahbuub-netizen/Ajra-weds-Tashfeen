from base import *
T0=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((-57,-3.5,-.64))     # campus frame -> set frame: seat at origin looking down the canyon
GZ=-.64
BAS,FOL,lf,sh=load(T0,46,drop=('Amphitheatre_steps','Bollards','Library_front_planters','Upper_terrace_x','Round_bench','Canteen','Lower_hall','Gallery_stage'),skip=lambda c:(c.x**2+(c.y+14)**2)**.5<20.3 and c.y>-9 and c.z<8 and abs(math.atan2(c.x,c.y+14))<.9 or(-7.6<c.x<8.8 and -3.4<c.y<13 and c.z<8))
R=random.Random(5);W=lambda x,y,z=0:T0@Vector((x,y,z))
SET=coll('SET');BO=coll('BOOTHS');PH=coll('PHOTOS');PR=coll('PROPS');LM=coll('LIGHT_MORNING');LD=coll('LIGHT_DUSK')
flat('groove','#4C4A48',.9);flat('navy','#1C2A55',.5);flat('tent','#EDEBE6',.75);flat('skirtcloth','#E9E7E2',.8);flat('zig','#B3202A',.7);flat('yellow','#F0AE1E',.75);flat('violet','#3B2466',.75);flat('creamcloth','#EADCC3',.75);flat('pink','#D9437A',.7);flat('orange','#E8742A',.7);flat('green','#4E8C3A',.7);flat('sky','#58A6C9',.7);flat('bin','#1F56A8',.4);flat('paper','#EFEBDD',.8);flat('kraft','#A97F52',.85);flat('tin','#7C8F9E',.3,.8);flat('bagred','#8A1118',.8,var=.12);flat('bagdark','#5E0E13',.8);flat('navycloth','#20304F',.8);flat('vinyl','#EFEFEC',.4)
# ---- granite steps: curved slabs, eased nosing, anti-slip grooves (ref 04)
CX,CY,RS=0,-14.,14.;TR,RI=.85,.32;A0,A1=math.radians(-40),math.radians(38)
st=MB('STEPS',SET);bk=MB('STEPS_JOINTS',SET)
def P(r,a,z):return (CX+r*math.sin(a),CY+r*math.cos(a),z)
for k in range(6):                       # tread tops at -.32 0 .32 .64 .96 1.28 ; seat tier k=2 has its front edge at y=0
  z=GZ+RI*(k+1);r0=RS+(k-2)*TR;r1=r0+TR+.02 if k<5 else r0+TR;L=(A1-A0)*r0;n=round(L/1.25);off=.5*(k%2)
  ed=[A0]+[A0+(A1-A0)*(i+off)/n for i in range(0 if off else 1,n)]+[A1]
  for a,b in zip(ed[:-1],ed[1:]):
    g=.0016/r0;m=4;ph=R.uniform(0,9);pv=R.uniform(0,9);dz=R.gauss(0,.0007)
    prof=[(r0+.012,z-RI),(r0+.012,z-.075),(r0,z-.070),(r0,z-.008),(r0+.003,z-.002),(r0+.009,z),(r1,z)]
    vs=[];uv=[];d=[0]
    for i in range(1,len(prof)):d.append(d[-1]+math.hypot(prof[i][0]-prof[i-1][0],prof[i][1]-prof[i-1][1]))
    for i in range(m+1):
      t=a+g+(b-a-2*g)*i/m;vs+=[P(r,t,q+dz) for r,q in prof];
    q=len(prof);fs=[];us=[]
    for i in range(m):
      for j in range(q-1):
        fs.append([i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1]);u0=ph+(b-a)*r0*i/m;u1=ph+(b-a)*r0*(i+1)/m;us.append([(u0,pv+d[j]),(u1,pv+d[j]),(u1,pv+d[j+1]),(u0,pv+d[j+1])])
    st.add(vs,fs,'granite',us,False)
  m=60
  for e in(.085,.100,.115):
    vs=[];
    for i in range(m+1):t=A0+(A1-A0)*i/m;vs+=[P(r0+e,t,z+.0012),P(r0+e+.0045,t,z+.0012)]
    bk.add(vs,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(m)],'groove')
  vs=[]
  for i in range(m+1):t=A0+(A1-A0)*i/m;vs+=[P(r0+.013,t,z-RI),P(r0+.013,t,z-.004),P(r1,t,z-.004)]
  bk.add(vs,[[3*i+j,3*i+3+j,3*i+4+j,3*i+1+j] for i in range(m) for j in range(2)],'groove')
# cut the old terrace away under the steps
wd=MB('cut');n=24;a0,a1=A0-.03,A1+.03;rr=RS+3*TR+TR+1.0
vs=[(CX+2*math.sin(0),CY+2,-3.)]+[P(rr,a0+(a1-a0)*i/n,-3.) for i in range(n+1)];k=len(vs);vs+=[(x,y,4.) for x,y,z in vs]
wd.add(vs,[list(range(k)),list(range(k,2*k))[::-1]]+[[i,k+i,k+(i+1)%k,(i+1)%k] for i in range(k)],'granite');co=wd.obj()
for nm in('Upper_terrace',):
  o=bpy.data.objects[nm];md=o.modifiers.new('c','BOOLEAN');md.object=co;md.operation='DIFFERENCE';md.solver='EXACT';bpy.context.view_layer.update()
  me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
bpy.data.objects.remove(co)
# cheek walls, back planter
re=RS+3*TR+TR
for a,sg in((A0,-1),(A1,1)):
  for k in range(6):
    r0=RS+(k-2)*TR;c=P(r0+TR/2+.0,a+sg*.17/r0,GZ+(RI*(k+1)+.10)/2);st.box(c,(.30,TR+.03,RI*(k+1)+.10),'granite',.008,rz=-a,along=None)
m=44;pw=MB('PLANTER',SET)
for r0,r1,z0,z1,mt in((re,re+.28,GZ,1.28+.42,'creamstone'),(re+1.75,re+2.03,GZ-.2,1.28+.42,'creamstone')):
  vs=[];uv=[]
  for i in range(m+1):t=A0+(A1-A0)*i/m;vs+=[P(r0,t,z0),P(r0,t,z1),P(r1,t,z1),P(r1,t,z0)]
  for i in range(m):
    for j in range(3):
      u0,u1=[(A1-A0)*q/m*re for q in(i,i+1)];w=[z0,z1,z1+.28,z1+.28+z1-z0];uv.append([(u0,w[j]),(u1,w[j]),(u1,w[j+1]),(u0,w[j+1])])
  pw.add(vs,[[4*i+j,4*i+4+j,4*i+5+j,4*i+1+j] for i in range(m) for j in range(3)],mt,uv)
  vs=[]
  for i in range(m+1):t=A0+(A1-A0)*i/m;vs+=[P(r0-.03,t,z1),P(r0-.03,t,z1+.05),P(r1+.03,t,z1+.05),P(r1+.03,t,z1)]
  pw.add(vs,[[4*i+j,4*i+4+j,4*i+5+j,4*i+1+j] for i in range(m) for j in range(3)]+[[4*i+3,4*i+7,4*i+4,4*i] for i in range(m)],'granite')
vs=[]
for i in range(m+1):t=A0+(A1-A0)*i/m;vs+=[P(re+.2,t,1.60),P(re+1.8,t,1.60)]
pw.add(vs,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(m)],'soil')
for a in(A0,A1):
  c=P(re+1.02,a,(GZ+1.75)/2);pw.box(c,(.25,2.06,1.75-GZ),'creamstone',along=None,rz=-a)
st.obj();bk.obj();pw.obj()
cl=[clump(f'hero_shrub{i}',sh,420,(.24,.13),70+i,fl=.18,flat_=.7) for i in range(4)]
for i in range(46):
  t=A0+(A1-A0)*(i+.5)/46+R.gauss(0,.006);r=re+R.uniform(.35,1.65);q=R.uniform(.32,.55);inst(R.choice(cl),'H_shrub',FOL,P(r,t,1.62+q*.55),sc=q,rot=(0,0,R.uniform(0,6)))
t1=tree('hero_tree1',lf,'bark',6.6,21,leaves=20000,leaf=(.17,.050),trunk=.11);t2=tree('hero_tree2',lf,'bark',5.8,33,leaves=17000,leaf=(.16,.05),trunk=.10)
for me,a,s_,r in((t1,-.40,1.0,.4),(t2,.13,1.02,2.),(t1,.50,.95,4.1),(t2,-.14,.86,1.1)):inst(me,'HERO_TREE',FOL,P(re+1.0,a,1.58),r,s_)
# ---- things that live on the plaza
pl=MB('PLAZA_THINGS',SET)
for i,(x,y,r,a) in enumerate(((5.6,-10.6,.95,.3),(6.5,-11.2,.8,-.5),(7.3,-10.3,.62,.9),(6.2,-9.7,.45,1.5),(8.3,-11.0,.5,.1),(5.0,-11.6,.55,-1.))):   # ring sculpture (ref 03)
  pl.tube([(x+r*math.cos(t)*math.cos(a),y+r*math.cos(t)*math.sin(a),GZ+.02+r+r*math.sin(t)) for t in np.linspace(0,6.283,49)[:-1]],.026,'steel',10,closed=True)
pl.obj()
bn=MB('bench')
for i in range(5):bn.box((0,-.18+i*.09,.45),(1.8,.075,.035),'slat',.005)
for x in(-.75,.75):
  for y in(-.17,.17):bn.box((x,y,.215),(.045,.045,.43),'blackmetal')
  bn.box((x,0,.42),(.045,.40,.035),'blackmetal')
bm_=bn.mesh()
for x,y,rz in((-9.6,-6.5,1.35),(-10.2,-11,1.57),(10.6,-15,1.57)):inst(bm_,'BENCH',SET,(x,y,GZ),rz)
bi=MB('BIN',SET);bi.lathe([(0,0),(.20,0),(.24,.62),(.25,.63),(.25,.70),(.20,.86),(.08,.93),(0,.94)],'bin',(-9.9,-4.9,GZ),24);bi.obj()
# ---- club booths (ref 09): white bays, navy fascia, pleated skirts, things on every table
CLUBS=['LAW AND MOOTING SOCIETY','HUMAN RESOURCES CLUB','PHOTOGRAPHY CLUB','SOCIAL SERVICES CLUB','CINE AND DRAMA CLUB','COMPUTER AND ENGINEERING CLUB','DEBATE CLUB','YOUNG ENTREPRENEURS SOCIETY','SHANGSKRITIK SHANGATHAN','INTERNATIONAL BUSINESS CLUB']
def booth(i,x,y,rz):
  M=Matrix.Translation((x,y,GZ))@Matrix.Rotation(rz,4,'Z');b=MB(f'BOOTH_{i+1}',BO);w,d,h=3.0,2.6,2.35;r=random.Random(i)      # opens to local -Y
  for sx in(-1,1):
    for sy in(-1,1):b.tube([(sx*w/2,sy*d/2,0),(sx*w/2,sy*d/2,h+.1)],.022,'white',8,M=M)
  def sheet(f,nu,nv,mt,sm=True):
    vs=[f(a/nu,c/nv) for a in range(nu+1) for c in range(nv+1)];b.add(vs,[[a*(nv+1)+c,(a+1)*(nv+1)+c,(a+1)*(nv+1)+c+1,a*(nv+1)+c+1] for a in range(nu) for c in range(nv)],mt,None,sm,M=M)
  sheet(lambda u,v:((u-.5)*w,d/2-.02+.02*math.sin(u*37),.05+v*(h-.05)),40,2,'tent')
  for sx in(-1,1):sheet(lambda u,v:(sx*(w/2-.01+.012*math.sin(u*31)),(u-.5)*d,.05+v*(h-.05)),30,2,'tent')
  # pagoda roof with scalloped valance
  def roof(u,v):
    a=(u-.5)*2;c=(v-.5)*2;q=max(abs(a),abs(c));return (a*(w/2+.06),c*(d/2+.06),h+.05+1.05*(1-q)**1.35)
  sheet(roof,18,18,'tent')
  for sx in(-1,1):sheet(lambda u,v:(sx*(w/2+.065),(u-.5)*(d+.12),h+.05-v*(.16+.05*abs(math.sin(u*math.pi*6)))),36,1,'tent')
  b.box((0,-d/2-.05,h+.02),(w+.06,.035,.42),'navy',M=M)
  # table, pleats, zigzag
  ty=-d/2+.42;b.box((0,ty,.755),(w-.5,.75,.03),'skirtcloth',.004,M=M);L=w-.5
  def sk(u,v):
    s=u*(L+1.4);am=.018*(1-v)+.006
    if s<.7:p=(-L/2,ty+.36-s+0,0);n=(-1,0)
    elif s<.7+L:p=(-L/2+s-.7,ty-.37,0);n=(0,-1)
    else:p=(L/2,ty-.34+(s-.7-L),0);n=(1,0)
    o=am*math.sin(s*46);return (p[0]+n[0]*(o+.012),p[1]+n[1]*(o+.012),.03+v*.73)
  sheet(sk,230,3,'skirtcloth')
  zz=[];n=26
  for k in range(n):x0=-L/2+L*k/n;b.add([(x0,ty-.408,.772),(x0+L/n/2,ty-.412,.665),(x0+L/n,ty-.408,.772)],[[0,1,2]],'zig',M=M)
  # table life: boxes, tin, cups, flyers, flowers, jars
  for k in range(9):
    px=-L/2+.18+k*(L-.36)/8+r.gauss(0,.03);py=ty+r.uniform(-.22,.22);t=r.random()
    if t<.28:b.box((px,py,.77+.05),(r.uniform(.12,.22),.13,.10),r.choice(('kraft','orange','tin','pink','sky')),.004,rz=r.gauss(0,.3),M=M);b.box((px,py,.77+.13),(.12,.10,.05),r.choice(('paper','green','yellow')),.003,rz=r.gauss(0,.4),M=M)
    elif t<.5:
      for q in range(8):b.box((px+r.gauss(0,.006),py+r.gauss(0,.006),.772+q*.004),(.148,.21,.003),'paper',rz=r.gauss(0,.12),M=M)
    elif t<.7:
      b.lathe([(.05,0),(.055,.12),(.05,.125),(.045,.01)],'tin',M=M@Matrix.Translation((px,py,.77)),n=16)
      for q in range(7):
        a=r.uniform(0,6.28);e=(px+.10*math.cos(a),py+.10*math.sin(a),.77+r.uniform(.24,.36));b.tube([(px,py,.80),e],.0025,'green',4,False,M=M);fm=r.choice(('pink','orange','yellow','zig'))
        b.lathe([(0,-.02),(.03,0),(.036,.016),(.018,.012),(0,.022)],fm,M=M@Matrix.Translation(e),n=9)
    else:
      for q in range(3):b.lathe([(.024,0),(.033,.085),(.031,.085),(.022,.006)],'paper',M=M@Matrix.Translation((px+q*.075-.07,py+r.gauss(0,.03),.77)),n=14)
  # bunting of cut paper and balloons
  for row,zz_ in((0,h-.23),):
    for k in range(22):
      x0=-w/2+.07+k*(w-.14)/21;s_=.07;z=zz_-.05*math.sin(k/21*math.pi);b.add([(x0-s_*.6,-d/2-.03,z),(x0+s_*.6,-d/2-.03,z),(x0,-d/2-.035,z-s_*1.5)],[[0,1,2],[2,1,0]],r.choice(('pink','yellow','orange','sky','green')),M=M)
  for sx in(-1,1):
    for k in range(4):
      c=(sx*(w/2-.02)+r.gauss(0,.07),-d/2-.10+r.gauss(0,.05),h-.22-k*.17);q=.10+r.uniform(-.015,.02);b.lathe([(0,-1.25*q),(.55*q,-.95*q),(q,-.1*q),(.92*q,.45*q),(.5*q,.9*q),(0,1.02*q)],('white','black','white','yellow')[(k+i)%4],M=M@Matrix.Translation(c),n=14)
  # draped cloth inside the back
  sheet(lambda u,v:((u-.5)*w*.94,d/2-.10+.03*math.sin(u*44)*(1-v*.5),h-.1-v*(.35+.28*math.sin(u*math.pi*3)**2)),70,4,r.choice(('pink','violet','yellow','orange')))
  b.obj()
  o=text(CLUBS[i%len(CLUBS)],.155,'white',BO,M@Vector((0,-d/2-.075,h+.02)),rz,.002,f'FASCIA_{i+1}',width=w-.25)
  for k,(px,pz,pw,ph) in enumerate(((-.85,1.42,.50,.38),(-.22,1.50,.38,.52),(.35,1.40,.52,.38),(.95,1.48,.38,.50))):photo(pw,ph,M@Vector((px,d/2-.14,pz)),rz-math.pi/2,PH,tilt=r.gauss(0,.03))
  for px in(-.55,.62):   # small framed prints standing on the table
    photo(.21,.15,M@Vector((px,ty-.12,.86)),rz-math.pi/2,PH,lean=-.22)
k=0
for y in(-15,-18.6,-22.2,-25.8,-29.4):booth(k,-7.4,y,math.pi/2);k+=1     # north side, opening to +X
for y in(-20.5,-24.1,-27.7,-31.3):booth(k,6.6,y,-math.pi/2);k+=1        # south side
# X-banners
xb=MB('xb');
xb.tube([(-.30,.05,.12),(0,.02,.85),(.30,.0,1.72)],.007,'blackmetal',6);xb.tube([(.30,.05,.12),(0,.02,.85),(-.30,.0,1.72)],.007,'blackmetal',6);xb.tube([(0,.02,.85),(0,.42,.0)],.009,'blackmetal',6);xb.tube([(-.30,.05,.12),(-.31,-.16,0)],.007,'blackmetal',6);xb.tube([(.30,.05,.12),(.31,-.16,0)],.007,'blackmetal',6);xm=xb.mesh()
BN=[(-4.9,-7.2,-55),(4.4,-8.0,-118),(-5.2,-12.6,-20),(-5.3,-16.8,-10),(-5.2,-20.4,5),(-5.4,-24.,-8),(4.6,-18.4,188),(4.5,-22.3,172),(4.6,-26.,184),(-5.3,-31.6,-15),(4.7,-33.2,180),(-2.2,-36.5,-80)]
print('banners from PHOTO',__import__('lib')._ph[0]+1)
for x,y,dg in BN:
  f=math.radians(dg);d=Vector((math.cos(f),math.sin(f),0));p=Vector((x,y,GZ));inst(xm,'XBANNER_STAND',SET,p,f+math.pi/2);photo(.62,1.62,p+d*.012+Vector((0,0,.93)),f,PH,lean=-.03)
# event vinyls: on the bridge, on the court railing
bz=10.0-.64
photo(8.6,4.9,W(20.86,1.2,10.0-2.35),math.pi/2,PH);photo(7.2,1.05,W(8.0,0,.55)+Vector((0,-.06,0)),-math.pi/2,PH)
print('last PHOTO',__import__('lib')._ph[0])
# ---- the red backpack that keeps the place, with a folded note
from bagmod import bag,idcard
bag('BAG',PR,(.95,.42,.32),.25,note=True)
idcard('ID_1',PR,(1.72,.28,.325));idcard('ID_2',PR,(1.9,.45,.325))
cp=MB('CUPS',PR)
for x,y in((1.36,.24),(1.47,.36)):cp.lathe([(0,.004),(.022,0),(.031,.078),(.033,.08),(.029,.078),(.021,.012),(0,.012)],'paper',(x,y,.32),20)
cp.obj()
# ---- festival cloth and bulbs: swags fanning from the top of the round column (photo 23.42.29 (2))
HUB=Vector((-8.4,3.2,5.0));fd=MB('DRAPES',LD);wr=MB('BULB_WIRES',LD);bu=MB('BULBS',LD);flat('bulb','#FFD9A0',.3,em=38,emc='#FFB45E')
ends=[(9.6,4.7,4.0),(9.9,3.6,3.7),(9.8,1.6,4.5),(9.6,-.6,5.6),(8.4,-4.6,5.2),(4.8,-8.6,5.6),(-4.4,-9.4,5.5),(-7.2,-8.2,5.8)]
def cat(a,b,sag,n):
  a,b=Vector(a),Vector(b);return [a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
def swag(a,b,sag,wid,mt,sd):
  n=44;P_=cat(a,b,sag,n);r=random.Random(sd);ph=r.uniform(0,6);vs=[];m=9
  d=(Vector(b)-Vector(a)).normalized();sv=d.cross(Vector((0,0,1))).normalized()
  for i,p in enumerate(P_):
    t=i/n;w=wid*(.25+.75*math.sin(math.pi*t)**.6)
    for j in range(m+1):
      q=j/m-.5;fold=.055*math.sin(j*2.4+ph+t*3)*(.4+w);vs.append(p+sv*(q*w)+Vector((0,0,-abs(q)*w*.22+fold)))
  fd.add(vs,[[i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1] for i in range(n) for j in range(m)],mt,None,True)
bl=[]
for i,e in enumerate(ends):
  swag(HUB,e,.85+.2*(i%3),.95,('yellow','violet','creamcloth')[i%3],i);e2=(e[0]+R.uniform(-1.6,1.6),e[1]+R.uniform(-1.4,1.4),e[2]-.1)
  q=cat(HUB+Vector((0,0,-.25)),e2,1.25+.15*(i%2),40);wr.tube(q,.006,'black',5);L=0;nx=.4
  for a,b in zip(q[:-1],q[1:]):
    L+=(b-a).length
    if L>nx:
      nx+=.62;p=b;wr.cyl(p-Vector((0,0,.07)),.016,.06,'black',8);bu.lathe([(0,-.075),(.022,-.06),(.034,-.03),(.028,0),(.014,.025),(0,.03)],'bulb',p-Vector((0,0,.085)),10);bl.append(p)
for i in range(0,len(bl),8):
  l=bpy.data.lights.new('BULB_L','POINT');l.energy=42;l.color=hx('#FFCF9A')[:3];l.shadow_soft_size=.25;o=bpy.data.objects.new('BULB_L',l);LD.objects.link(o);o.location=bl[i]-Vector((0,0,.35))
fd.obj();wr.obj();bu.obj().visible_shadow=False
# posts that hold the far ends
ps=MB('DRAPE_POSTS',LD)
for e in ends+[tuple(HUB)]:ps.tube([(e[0],e[1],GZ),(e[0],e[1],e[2]+.1)],.03,'steel',8)
ps.obj()
# railing garlands of cloth (dusk)
# ---- light
MW=sky2(2.3,'#4F82BC','#86ACD2','#F3DFC6','#EBD9C6',((-.80,.10,.45),'#FFE3B4',7.),.50);MW.name='WORLD_MORNING';MW.use_fake_user=True
sun(LM,9.,29,174,'#FFD7A6',1.6,'SUN_MORNING')
DW=sky(.30,'#1C2450','#C98A78',((-.25,-.95,.10),'#FFA868',3.));DW.name='WORLD_DUSK';DW.use_fake_user=True
sun(LD,.35,14,262,'#FF9E66',6.,'SUN_DUSK');area(LD,'DUSK_WARM_FILL',(-1.5,-3.6,4.6),(.3,.6,.7),(5,3),125,'#FFE0BC').data.use_shadow=True
# ---- long cloth banners on the walls that face the opening shot
HB=coll('HANGING_BANNERS');bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();flat('teal','#1E6B70',.75);flat('maroon','#7A1E2C',.75);flat('mustard','#D79A22',.75)
def hang(x,top,h,w,mt,tx,body):
  o_=Vector((0,-22,top-h/2));ok,pt,n,_,ob_,_=bpy.context.scene.ray_cast(dg,o_,(Vector((x,30,top-h/2))-o_).normalized())
  if not ok or abs(n.z)>.3:print('no wall for',body);return
  if n.dot(o_-pt)<0:n=-n
  n.z=0;n.normalize();a=math.atan2(n.y,n.x);M=Matrix.Translation(Vector((pt.x,pt.y,top))+n*.55)@Matrix.Rotation(a+math.pi/2,4,'Z');b=MB('HANG_'+body[:8],HB);nu,nv=10,28;vs=[]
  for i in range(nu+1):
    for j in range(nv+1):u=i/nu-.5;v=j/nv;vs.append((u*w*(1-.03*math.sin(v*3.1)),.05*math.sin(v*5+x)*v+.018*math.sin(u*17+v*4),-v*h))
  b.add(vs,[[i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1][::-1] for i in range(nu) for j in range(nv)],mt,None,True,M=M);b.tube([(-w/2-.08,0,0),(w/2+.08,0,0)],.022,'steel',8,M=M);b.tube([(-w/2,.03,-h),(w/2,.03,-h)],.018,'steel',8,M=M)
  for q in(-1,1):b.tube([(q*w*.4,0,0),(q*w*.4,.5,.25)],.012,'steel',6,M=M)
  b.box((0,-.075,-.55),(w*.55,.004,.05),tx,M=M);b.box((0,-.075,-h+.45),(w*.55,.004,.05),tx,M=M);b.obj()
  t=text(body,w*.52,tx,HB,M@Vector((0,-.095,-h/2)),a+math.pi/2,.001,'HANGTXT_'+body[:8]);t.rotation_euler=(M.to_3x3()@Matrix.Rotation(math.pi/2,3,'Y')@Matrix.Rotation(math.pi/2,3,'X')).to_euler();ww=max(v.co.x for v in t.data.vertices)-min(v.co.x for v in t.data.vertices)
  if ww>h-1.5:t.scale=((h-1.5)/ww,)*3
for q in((1.6,6.7,4.3,1.0,'maroon','creamcloth','DEBATE CLUB'),(18.2,6.7,4.3,1.1,'mustard','navy','PHOTOGRAPHY'),(11.,6.7,4.3,1.0,'navy','white','CINE AND DRAMA'),(-24.,14.,7.,1.4,'teal','white','SOCIAL SERVICES'),(-30.,14.,7.,1.4,'creamcloth','maroon','SHANGSKRITIK')):hang(*q)
s=bpy.context.scene;s.world=MW;LD.hide_render=True;LD.hide_viewport=True;setup(.55)
split_world(MW,1.9,.34);sky_suns(LM,2.3,1.0,.8);split_world(DW,.42,.10);sky_suns(LD,.42,.14,.06,'#8E93D8','#E8A487','#7C86C8')
s['exp_morning']=.3;s['exp_dusk']=1.1;setup(.3)
s.camera=cam('CAM_open',(.35,-3.6,.75),(.1,.6,.72),32);cam('CAM_rise',(1.2,-17,4.4),(0,4,1.5),24);cam('CAM_canyon',(-1.0,3.2,2.6),(0,-30,3.2),22);cam('CAM_booth',(-1.2,-13.2,.95),(-7.6,-19.8,.7),26);cam('CAM_high',(3,-36,13.5),(-2,0,1),20);cam('CAM_dusk',(.4,-3.4,1.25),(.1,1.0,1.55),24);cam('CAM_far',(2,-26,11),(0,.5,1.5),26)
save('/tmp/w/out/plaza.blend')
