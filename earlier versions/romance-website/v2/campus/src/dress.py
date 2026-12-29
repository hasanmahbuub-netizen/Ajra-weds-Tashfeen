# Three dressings for the NSU plaza: DRESS_BOISHAKH, DRESS_FALGUN, DRESS_COMPANY. Same coordinates as plaza.blend; nothing in the plaza itself is changed.
from base import *
import lib
def openp():
  bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/romance-website/v2/campus/plaza.blend');lib._im.clear()
  from mathutils.bvhtree import BVHTree
  global _bv;vs=[];fs=[]
  for n in('Ring_paving','Plaza_paving'):
    for o in bpy.data.objects:
      if o.type=='MESH' and o.name.startswith(n):k=len(vs);vs+=[o.matrix_world@v.co for v in o.data.vertices];fs+=[[k+i for i in f.vertices] for f in o.data.polygons]
  _bv=BVHTree.FromPolygons(vs,fs)
_g={}
def ground(x,y):
  k=(round(x*20),round(y*20))
  if k not in _g:
    h=_bv.ray_cast(Vector((k[0]/20+.003,k[1]/20+.004,.9)),Vector((0,0,-1)));_g[k]=max(-.02,h[0].z-GZ) if h[0] and h[0].z<GZ+.3 else 0.
  return _g[k]
def gmax(x,y,q=.1):return max(ground(x+a,y+b) for a in(-q,0,q) for b in(-q,0,q))
GZ=-.64;V=Vector;R=random.Random(14)
def Tm(x,y,z=0,rz=0,sc=1.):return Matrix.Translation((x,y,GZ+z))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(sc,4)
def paint(name,file,clip=False,rough=.75):
  m=new(name);g=G(m.node_tree);t=g.n('TexImage',{'Vector':g.n('UVMap',uv_map='UVMap')},image=img(file));a=t.outputs[1]
  if clip:a=g.m('GREATER_THAN',a,.5)
  g.out(g.n('BsdfPrincipled',{'Base Color':t.outputs[0],'Roughness':rough,'Alpha':a if file.endswith('png') else 1.,'Specular IOR Level':.25}));m.diffuse_color=(.8,.2,.15,1);return m
def mats():
  flat('d_red','#B3121A',.75,sheen=.1);flat('d_white','#F1ECDF',.8);flat('d_yel','#EDB01C',.75);flat('d_org','#E3661A',.75);flat('d_grn','#2F7A3A',.7);flat('d_blu','#2262A6',.7);flat('d_mag','#C2286F',.75);flat('d_blk','#171516',.6);flat('d_vio','#5A3494',.7);flat('d_sky','#5FA9D8',.6)
  flat('culm_','#C79F55',.5,var=.18);flat('straw','#C9A867',.9,var=.3);flat('mat','#C8A566',.85,var=.12);flat('clay','#A9552E',.8,var=.15);flat('jute','#A58A5C',.9);flat('sweet','#F3E7C9',.4);flat('pitha','#D9AE6B',.7,var=.2);flat('pitha2','#8D5526',.6,var=.25);flat('leaf_','#3F7230',.6,var=.2);flat('gada','#F29A0E',.8,var=.12);flat('gada2','#E85F08',.8,var=.12);flat('gada3','#F7C62B',.8,var=.1);flat('skirt_','#E9E7E2',.8)
def ell(b,M,c,rad,fn,nu=30,nv=18,rot=None):
  Q=M@Matrix.Translation(c)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix());pi=math.pi
  vs=[(rad[0]*math.cos(pi*j/nv),rad[1]*math.sin(pi*j/nv)*math.cos(2*pi*i/nu),rad[2]*math.sin(pi*j/nv)*math.sin(2*pi*i/nu)) for j in range(nv+1) for i in range(nu)];by={}
  for j in range(nv):
    for i in range(nu):by.setdefault(fn(math.cos(pi*(j+.5)/nv),2*pi*(i+.5)/nu,j,i),[]).append([j*nu+i,(j+1)*nu+i,(j+1)*nu+(i+1)%nu,j*nu+(i+1)%nu])
  for k,fs in by.items():
    if k:b.add(vs,fs,k,None,True,M=Q)
def btube(b,M,pts,rad,cols,n=14):  # banded tube
  k=len(pts)-1
  for i in range(k):b.tube([pts[i],pts[i+1]],[rad[i],rad[i+1]],cols[i%len(cols)],n,M=M)
def cat(a,b,sag,n):
  a,b=V(a),V(b);return [a.lerp(b,i/n)-V((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
def along(P,step,st=.0):
  o=[];L=0;nx=st
  for a,b in zip(P[:-1],P[1:]):
    d=(b-a).length
    while nx<=L+d:o.append((a.lerp(b,(nx-L)/d),(b-a).normalized()));nx+=step
    L+=d
  return o
def pole(b,x,y,h,r=.045,m='culm_'):
  P=[];z=0
  b.tube([(x,y,GZ),(x+.02,y,GZ+h*.5),(x,y,GZ+h)],r,m,10)
  for i in range(1,int(h/.42)):b.cyl((x+.02*(1-abs(i*.42/h*2-1)),y,GZ+i*.42),r*1.14,.018,m,10)
def folk(b,i,M,w,bulge=0.,back='mat'):   # one painting of the atlas, slightly domed; faces local -Y
  n=12 if bulge else 1;u0,v0=(i%3)/3,1-(i//3+1)/3;e=.0015
  for s_ in((1,-1) if bulge==0 else (1,)):
    vs=[];uv=[]
    for a in range(n+1):
      for c in range(n+1):x,z=a/n-.5,c/n-.5;q=max(0,1-(2*x)**2)*max(0,1-(2*z)**2);vs.append((x*w,-bulge*q**.6-s_*.003,z*w));uv.append((u0+e+(a/n)*(1/3-2*e),v0+e+(c/n)*(1/3-2*e)))
    fs=[[a*(n+1)+c,(a+1)*(n+1)+c,(a+1)*(n+1)+c+1,a*(n+1)+c+1][::s_] for a in range(n) for c in range(n)];b.add(vs,fs,'folk',[[uv[q] for q in f] for f in fs],True,M=M)
def decal(b,m,x,y,w,h,rz=0,rep=None,dz=.005):   # follows the paving, which steps up about 5 cm onto the rings
  c,s=math.cos(rz),math.sin(rz);nu,nv=max(2,int(w/.12)),max(2,int(h/.12));r=rep or 1;vs=[];uv=[]
  for i in range(nu+1):
    for j in range(nv+1):a,d=(i/nu-.5)*w,(j/nv-.5)*h;X,Y=x+a*c-d*s,y+a*s+d*c;vs.append((X,Y,GZ+gmax(X,Y)+dz));uv.append((i/nu*r,j/nv))
  fs=[[i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1] for i in range(nu) for j in range(nv)];b.add(vs,fs,m,[[uv[q] for q in f] for f in fs])
def sheet(b,M,f,nu,nv,mt):
  vs=[f(a/nu,c/nv) for a in range(nu+1) for c in range(nv+1)];fs=[[a*(nv+1)+c,(a+1)*(nv+1)+c,(a+1)*(nv+1)+c+1,a*(nv+1)+c+1] for a in range(nu) for c in range(nv)]
  if callable(mt):
    by={}
    for k,q in enumerate(fs):by.setdefault(mt(k//nv,k%nv),[]).append(q)
    for m,q in by.items():b.add(vs,q,m,None,True,M=M)
  else:b.add(vs,fs,mt,None,True,M=M)
def tablecloth(b,M,L,ty,cols,edge=None,w=.75):
  b.box((0,ty,.755),(L,w,.03),cols[0],.004,M=M)
  def sk(u,v):
    s=u*(L+1.4);am=.018*(1-v)+.006
    if s<.7:p=(-L/2,ty+w/2-.01-s);n=(-1,0)
    elif s<.7+L:p=(-L/2+s-.7,ty-w/2);n=(0,-1)
    else:p=(L/2,ty-w/2+.03+(s-.7-L));n=(1,0)
    o=am*math.sin(s*46);return (p[0]+n[0]*(o+.012),p[1]+n[1]*(o+.012),.03+v*.73)
  sheet(b,M,sk,220,6,lambda i,j:(edge if edge and j in(0,5) else cols[(i//(220//max(1,len(cols)*9 if len(cols)>1 else 1)))%len(cols)]))
# ---- goods
def pot(b,M,h,m,kind=0):
  p=(((0,0),(.28,.02),(.46,.25),(.50,.45),(.36,.70),(.20,.80),(.22,.92),(.30,1.),(.26,.99),(.16,.82)),((0,0),(.18,.02),(.22,.3),(.30,.55),(.16,.85),(.20,1.),(.17,.98),(.12,.84)),((0,0),(.3,.02),(.55,.28),(.60,.36),(.56,.36),(.28,.08)))[kind]
  b.lathe([(r*h,z*h) for r,z in p],m,n=20,M=M)
  if kind<2:
    for z,r in((.42,.505),(.50,.50)) if kind==0 else((.50,.292),):b.lathe([(r*h,z*h),(r*h*1.004,(z+.03)*h)],'d_white',n=20,M=M)
def pinwheel(b,M,s,ms):
  for k in range(4):Q=M@Matrix.Rotation(k*math.pi/2,4,'Y');b.add([(0,-.01,0),(s,-.01,0),(s*.52,-.05*s*6,s*.48)],[[0,1,2],[2,1,0]],ms[k%2],None,M=Q)
  b.lathe([(0,0),(s*.09,.006),(0,.014)],'d_yel',n=8,M=M@Matrix.Rotation(math.pi/2,4,'X'))
def goods(b,M,L,ty,kind,r):
  z=.77;xs_=np.linspace(-L/2+.2,L/2-.2,8)
  if kind=='clay':
    for i,x in enumerate(xs_):
      for y in(-.18,.16):
        if r.random()<.85:pot(b,M@Matrix.Translation((x+r.gauss(0,.02),ty+y,z)),r.uniform(.16,.34),r.choice(('clay','clay','d_white','d_red')),r.choice((0,0,1,2)))
    for i in range(5):pot(b,M@Matrix.Translation((-L/2+.35+i*.5,ty-.75-r.uniform(0,.12),0)),r.uniform(.34,.5),'clay',0)
  if kind=='sweet':
    for i,x in enumerate(xs_[::1]):
      T=M@Matrix.Translation((x,ty+.04,z));b.lathe([(0,.004),(.12,.004),(.15,.03),(.155,.03),(.12,0)],('steel','clay')[i%2],n=20,M=T);m=('sweet','pitha','pitha2','d_org','pitha','sweet')[i%6];q=0
      for lay,cnt,rr in((0,8,.09),(1,5,.055),(2,1,0)):
        for k in range(cnt):
          a=k*6.283/cnt+lay;p=(rr*math.cos(a),rr*math.sin(a),.03+lay*.038)
          if m in('pitha','pitha2'):b.lathe([(0,-.012),(.032,-.008),(.036,0),(.03,.01),(0,.015)],m,n=10,M=T@Matrix.Translation(p))
          else:b.lathe([(0,-.022),(.018,-.014),(.024,0),(.018,.014),(0,.022)],m,n=9,M=T@Matrix.Translation(p))
  if kind=='bangle':
    for i,x in enumerate(xs_):
      T=M@Matrix.Translation((x,ty+.05,z+.05));b.tube([(0,-.26,0),(0,.26,0)],.02,'culm_',8,M=T);ms=('d_red','d_grn','d_yel','d_mag','d_blu','d_white')
      for k in range(26):
        t=np.linspace(0,6.283,17)[:-1];b.tube([(.036*math.cos(a),-.24+k*.0192,.036*math.sin(a)) for a in t],.0042,ms[(k//4+i)%6],4,closed=True,M=T)
  if kind=='toy':
    for i in range(11):
      x=-L/2+.15+i*(L-.3)/10;h=r.uniform(.35,.62);y=ty+r.uniform(-.2,.2);b.tube([(x,y,z),(x,y-.02,z+h)],.006,'culm_',5,M=M);pinwheel(b,M@Matrix.Translation((x,y-.04,z+h))@Matrix.Rotation(r.uniform(0,1.5),4,'Y'),.11,r.choice((('d_red','d_yel'),('d_blu','d_white'),('d_mag','d_grn'),('d_org','d_sky'))))
    for i,x in enumerate(xs_):b.lathe([(.055,0),(.06,.03),(.06,.09),(.055,.12),(0,.12)],('d_red','d_yel','d_grn')[i%3],n=16,M=M@Matrix.Translation((x,ty+.2,z)))
  if kind=='fan':
    for i,x in enumerate(xs_):folk(b,(8,5,8,6,7,8,5,6)[i],M@Matrix.Translation((x,ty+r.uniform(-.1,.12),z+.16))@Matrix.Rotation(-.28,4,'X')@Matrix.Rotation(r.gauss(0,.12),4,'Y'),.34)
KIND=('clay','sweet','bangle','toy','fan')
POS=[(-7.4,y,math.pi/2) for y in(-15,-18.6,-22.2,-25.8,-29.4)]+[(6.6,y,-math.pi/2) for y in(-20.5,-24.1,-27.7,-31.3)]
def stall(i,x,y,rz,C,kind,pal,photos=True):
  """bamboo stall: thatch or striped cloth over four poles; opens to local -Y"""
  M=Tm(x,y,0,rz);b=MB(f'{C.name[6:]}_STALL_{i+1}',C);w,d,h=3.,2.4,2.3;r=random.Random(i*7+3)
  for sx in(-1,1):
    for sy,hh in((-1,h),(1,h+.0)):b.tube([(sx*w/2,sy*d/2,0),(sx*w/2+.01,sy*d/2,hh+.1)],.042,'culm_',10,M=M)
    b.tube([(sx*w/2,-d/2-.25,h+.03),(sx*w/2,d/2+.2,h+.03)],.034,'culm_',8,M=M);b.tube([(sx*w/2,-d/2-.05,h),(sx*w/2,0,h+.85)],.03,'culm_',8,M=M);b.tube([(sx*w/2,d/2+.05,h),(sx*w/2,0,h+.85)],.03,'culm_',8,M=M)
  for yy,zz in((-d/2-.02,h+.03),(d/2+.02,h+.03),(0,h+.86)):b.tube([(-w/2-.25,yy,zz),(w/2+.25,yy,zz)],.034,'culm_',8,M=M)
  if i%2==0:
    for s_ in(-1,1):
      sheet(b,M,lambda u,v:((u-.5)*(w+.5),s_*(v*(d/2+.32)),h+.93-v*.98),2,2,'straw')
      for k in range(1150):
        v=r.random();v2=min(1.06,v+r.uniform(.2,.34));u=(r.random()-.5)*(w+.62);u2=u+r.gauss(0,.05);q=r.uniform(.008,.02);lift=r.uniform(.012,.06);P=[(u-q,s_*v*(d/2+.32),h+.95-v*.98+lift),(u+q,s_*v*(d/2+.32),h+.95-v*.98+lift),(u2+q*.5,s_*v2*(d/2+.32),h+.95-v2*.98+lift*.6),(u2-q*.5,s_*v2*(d/2+.32),h+.95-v2*.98+lift*.6)];b.add(P,[[0,1,2,3]],'straw',None,M=M)
    b.tube([(-w/2-.3,0,h+1.0),(w/2+.3,0,h+1.0)],.07,'straw',8,M=M)
  else:
    for s_ in(-1,1):
      sheet(b,M,lambda u,v:((u-.5)*(w+.5),s_*(v*(d/2+.28)),h+.93-v*.90-.07*math.sin(math.pi*v)*abs(math.sin(u*math.pi*3))),36,8,lambda a,c:pal[(a//3)%2])
      sheet(b,M,lambda u,v:((u-.5)*(w+.5),s_*(d/2+.285),h+.03-v*(.20+.07*abs(math.sin(u*math.pi*6)))),36,2,lambda a,c:pal[(a//3)%2])
  # woven back and low sides
  b.box((0,d/2-.03,1.2),(w-.08,.02,2.2),'mat',M=M)
  for k in range(15):b.box((-w/2+.1+k*(w-.2)/14,d/2-.045,1.2),(.02,.012,2.2),'culm_',M=M)
  for sx in(-1,1):b.box((sx*(w/2-.02),.25,.62),(.02,d-.7,1.1),'mat',M=M)
  # cloth inside, front valance ornaments
  sheet(b,M,lambda u,v:((u-.5)*w*.94,d/2-.12+.03*math.sin(u*44)*(1-v*.5),h-.02-v*(.30+.22*math.sin(u*math.pi*3)**2)),70,4,pal[0])
  ty=-d/2+.42;L=w-.45;tablecloth(b,M,L,ty,(pal[1],),pal[0]);goods(b,M,L,ty,kind,r)
  if C.name.endswith('BOISHAKH'):
    for k in range(5):b.tube([((k-2)*.62,-d/2-.05,h),((k-2)*.62,-d/2-.05,h-.10)],.004,'jute',4,M=M);folk(b,(8,5,2,5,8)[k],M@Matrix.Translation(((k-2)*.62,-d/2-.05,h-.27)),.40)
  b.obj()
  if photos:
    for px,pz,pw,ph in((-.95,1.42,.50,.38),(-.30,1.50,.38,.52),(.32,1.40,.52,.38),(.98,1.48,.38,.50)):photo(pw,ph,M@V((px,d/2-.085,pz)),rz-math.pi/2,C,tilt=r.gauss(0,.03))
    photo(.21,.15,M@V((L/2-.16,ty-.27,.86)),rz-math.pi/2,C,lean=-.22)
def runners(C,h=4.5,y0=-4.6,y1=-33.4,xl=-5.75,xr=5.0,m='culm_',rad=.045):
  b=MB(C.name[6:]+'_POLES',C)
  for y in np.linspace(y0,y1,7):
    for x in(xl,xr):pole(b,x,y,h+.1,rad,m) if m=='culm_' else b.tube([(x,y,GZ),(x,y,GZ+h+.1)],rad,m,10)
  for x in(xl,xr):b.tube([(x,y0-.0,GZ+h),(x,y1,GZ+h)],.007,'jute',5)
  b.obj()
def board(C,name,y,w,h,zc_,tex,post,px,poles=True):
  b=MB(name,C)
  if poles:
    for s_ in(-1,1):
      for q in(0,.16):pole(b,s_*(px+q),y+q*.3,zc_+h/2+.35,.055)
    for z in(zc_-h/2-.05,zc_+h/2+.05):b.tube([(-px-.4,y,GZ+z),(px+.4,y,GZ+z)],.045,'culm_',10)
  for s_ in(1,-1):
    yy=y-s_*.055;P=[(-s_*w/2,yy,GZ+zc_-h/2),(s_*w/2,yy,GZ+zc_-h/2),(s_*w/2,yy,GZ+zc_+h/2),(-s_*w/2,yy,GZ+zc_+h/2)];b.add(P,[[0,1,2,3]],tex,[[(0,0),(1,0),(1,1),(0,1)]])
  return b
# ============================================================ BOISHAKH
def horse(b,M):
  for sx in(-1,1):
    b.tube([(sx*.72,-.52,.27),(sx*.72,.52,.27)],.03,'culm_',8,M=M)
    for sy in(-1,1):
      T=M@Matrix.Translation((sx*.72,sy*.50,.27))@Matrix.Rotation(math.pi/2,4,'X')
      for r0,r1,m in((0,.09,'d_yel'),(.09,.19,'d_grn'),(.19,.27,'d_red')):b.lathe([(r0,-.035),(r1,-.035),(r1,.035),(r0,.035)],m,n=28,M=T)
      btube(b,M,[(sx*.62,sy*.24,z) for z in(.36,.55,.62,.85,.92,1.3)],(.10,.095,.10,.105,.115,.15),('d_blk','d_yel','d_red','d_yel','d_white'))
  b.box((0,0,.34),(1.9,.62,.05),'d_red',.01,M=M)
  sad=lambda c,a,j,i:('d_red' if abs(c)<.26 and math.sin(a)>-.25 else 'd_white' if abs(c)<.36 and math.sin(a)>-.35 else 'd_red' if .62<abs(c)<.70 else 'd_yel')
  ell(b,M,(0,0,1.52),(.98,.40,.44),sad,36,28)
  for s_ in(-1,1):
    for k in range(5):b.lathe([(0,.0),(.045,.004),(.05,.0)],'d_yel',n=10,M=M@Matrix.Translation((-.2+k*.1,s_*.40,1.55))@Matrix.Rotation(-s_*math.pi/2,4,'X'))
  btube(b,M,[(.66,0,1.62),(.78,0,1.88),(.84,0,1.95),(.94,0,2.2),(.98,0,2.27),(1.04,0,2.52)],(.30,.25,.235,.20,.195,.17),('d_yel','d_red','d_yel','d_white','d_yel'))
  ell(b,M,(1.24,0,2.50),(.43,.155,.19),lambda c,a,j,i:'d_red' if c>.72 else 'd_white' if .10<c<.24 or .60<c<.72 else 'd_yel',24,18,(0,.45,0))
  for s_ in(-1,1):b.lathe([(.055,0),(.04,.10),(0,.20)],'d_red',n=10,M=M@Matrix.Translation((1.0,s_*.09,2.62)));b.lathe([(0,.012),(.045,.008),(.05,0)],'d_white',n=14,M=M@Matrix.Translation((1.16,s_*.15,2.58))@Matrix.Rotation(-s_*math.pi/2,4,'X'));b.lathe([(0,.02),(.022,.016),(.025,0)],'d_blk',n=12,M=M@Matrix.Translation((1.16,s_*.152,2.58))@Matrix.Rotation(-s_*math.pi/2,4,'X'))
  for k in range(9):t=k/8;b.box((.62+.34*t,0,1.98+.66*t),(.16,.05,.10),'d_blk',.015,rot=(0,-.9,0),M=M)
  b.tube([(-.92,0,1.62),(-1.14,0,1.6),(-1.26,0,1.3),(-1.24,0,.95)],[.05,.07,.09,.03],'d_blk',10,M=M)
def eleph(b,M):
  for sx in(-1,1):
    for sy in(-1,1):btube(b,M,[(sx*.62,sy*.40,z) for z in(0,.12,.5,.58,1.1)],(.22,.21,.20,.205,.24),('d_blk','d_blu','d_yel','d_blu'),18)
  ell(b,M,(0,0,1.62),(1.12,.68,.74),lambda c,a,j,i:'d_red' if abs(c)<.34 and math.sin(a)>-.15 else 'd_yel' if abs(c)<.44 and math.sin(a)>-.25 else 'd_white' if .74<abs(c)<.79 else 'd_blu',40,30)
  ell(b,M,(1.18,0,2.0),(.46,.42,.50),lambda c,a,j,i:'d_red' if c>.0 and math.sin(a)>.80 else 'd_blu',28,20)
  pts=[(1.52,0,1.95),(1.76,0,1.7),(1.86,0,1.4),(1.86,0,1.1),(1.93,0,.86),(2.08,0,.74),(2.22,0,.80)];btube(b,M,pts,(.20,.17,.145,.125,.11,.095,.08),('d_blu','d_white','d_blu','d_red'),16)
  for s_ in(-1,1):
    T=M@Matrix.Translation((1.05,s_*.42,2.02))@Matrix.Rotation(s_*.45,4,'Z')
    for r0,r1,m in((0,.24,'d_red'),(.24,.31,'d_yel'),(.31,.48,'d_blu')):
      n=26;vs=[(-rr*.75*math.cos(6.283*q/n)-.22,s_*(.05+.0*rr),rr*1.12*math.sin(6.283*q/n)) for rr in(r0,r1) for q in range(n)];b.add(vs,[f for q in range(n) for f in([q,(q+1)%n,n+(q+1)%n,n+q],[n+q,n+(q+1)%n,(q+1)%n,q])],m,None,M=T)
    b.tube([(1.5,s_*.20,1.72),(1.78,s_*.26,1.62),(1.95,s_*.27,1.74)],[.05,.04,.012],'d_white',10,M=M);b.lathe([(0,.012),(.05,.008),(.06,0)],'d_white',n=14,M=M@Matrix.Translation((1.42,s_*.345,2.12))@Matrix.Rotation(-s_*math.pi/2+s_*.25,4,'X'));b.lathe([(0,.024),(.024,.02),(.028,0)],'d_blk',n=12,M=M@Matrix.Translation((1.42,s_*.35,2.12))@Matrix.Rotation(-s_*math.pi/2+s_*.25,4,'X'))
  b.tube([(-1.08,0,1.8),(-1.24,0,1.5),(-1.22,0,1.1)],[.04,.03,.05],'d_blk',8,M=M)
  for k in range(16):a=-.35+k*(math.pi+.7)/15;b.lathe([(0,-.05),(.028,-.03),(.03,0),(0,.02)],'d_yel',n=8,M=M@Matrix.Translation((.0+(.46 if k%2 else -.46),.63*math.cos(a),1.62+.68*math.sin(a))))
def peacock(b,M):
  b.box((0,0,.10),(1.0,.8,.2),'d_red',.02,M=M);b.box((0,0,.215),(.86,.66,.03),'d_yel',.01,M=M)
  for s_ in(-1,1):b.tube([(.05,s_*.13,.2),(.02,s_*.13,.95)],.045,'d_yel',10,M=M)
  ell(b,M,(0,0,1.25),(.66,.34,.40),lambda c,a,j,i:('d_grn','d_blu')[(i//3+j)%2] if c<.35 else 'd_blu',36,24,(0,-.45,0))
  btube(b,M,[(.42,0,1.45),(.58,0,1.75),(.62,0,1.82),(.62,0,2.1),(.60,0,2.16),(.62,0,2.36)],(.24,.17,.16,.125,.12,.12),('d_blu','d_yel','d_blu','d_white','d_blu'))
  ell(b,M,(.68,0,2.45),(.20,.13,.14),lambda c,a,j,i:'d_blu',18,12);b.lathe([(.06,0),(.03,.12),(0,.24)],'d_yel',n=10,M=M@Matrix.Translation((.84,0,2.44))@Matrix.Rotation(1.75,4,'Y'))
  for s_ in(-1,1):b.lathe([(0,.012),(.035,.008),(.04,0)],'d_white',n=12,M=M@Matrix.Translation((.74,s_*.115,2.49))@Matrix.Rotation(-s_*math.pi/2,4,'X'));b.lathe([(0,.02),(.016,.016),(.018,0)],'d_blk',n=10,M=M@Matrix.Translation((.745,s_*.12,2.49))@Matrix.Rotation(-s_*math.pi/2,4,'X'))
  for k in(-1,0,1):b.tube([(.62,0,2.55),(.56+k*.05,k*.05,2.76)],.008,'d_grn',5,M=M);b.lathe([(0,-.03),(.03,0),(0,.03)],'d_yel',n=8,M=M@Matrix.Translation((.56+k*.05,k*.05,2.77)))
  for lay,(n_,Lr,off) in enumerate(((13,1.95,-.40),(12,1.45,-.33))):
    for k in range(n_):
      a=-1.25+2.5*(k+.5*(n_==12)+.0)/(12);T=M@Matrix.Translation((off,0,1.1))@Matrix.Rotation(-.12,4,'Y')@Matrix.Rotation(a,4,'X')
      for w_,l0,l1,m,dx in((.20,.1,1.,'d_grn',0),(.135,.52,.97,'d_yel',.008),(.095,.62,.93,'d_blu',.016),(.05,.70,.87,'d_red',.024)):
        q=12;pt=[(w_*(Lr/1.9)*math.sin(math.pi*t/q)**.7*(.35+.65*t/q),Lr*(l0+(l1-l0)*t/q)) for t in range(q+1)];pt=pt+[(-u,v) for u,v in pt[::-1][1:-1]]
        for s_ in(1,-1):vs=[(s_*dx,u,v) for u,v in pt];b.add(vs,[list(range(len(vs)))[::s_]],m,None,M=T)
def boishakh():
  C=coll('DRESS_BOISHAKH');paint('folk','folk.png',True);paint('alpona_a','alpona_round.png');paint('alpona_b','alpona_band.png');paint('alpona_c','alpona_fan.png');paint('txt_b','txt_boishakh.jpg');lib._ph[0]=100
  a=MB('ALPONA',C)
  for y,s_ in((-6.9,7.2),(-20.6,6.4),(-34.2,6.2)):decal(a,'alpona_a',0,y,s_,s_,.1)
  for y0,y1 in((-11.0,-17.0),(-24.2,-30.6)):
    L=y0-y1
    for s_ in(-1,1):
      decal(a,'alpona_b',s_*2.15,(y0+y1)/2,L,1.0,math.pi/2,L/4)
      for k in range(3):decal(a,'alpona_c',s_*(2.72+.5),y1+L*(k+.5)/3,2.,1.,-s_*math.pi/2,dz=.0085)
    for k in range(3):decal(a,'alpona_a',0,y1+L*(k+.5)/3,1.75,1.75,k*.3)
  A0,A1=math.radians(-39.5),math.radians(37.5)     # painted risers of the round steps
  for k in range(1,6):
    r0=14.+(k-2)*.85-.012;z0=GZ+.32*k+.035;z1=z0+.215;n=70;L=(A1-A0)*r0;vs=[];
    for i in range(n+1):t=A0+(A1-A0)*i/n;vs+=[(r0*math.sin(t),-14+r0*math.cos(t),z0),(r0*math.sin(t),-14+r0*math.cos(t),z1)]
    a.add(vs,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(n)],'alpona_b',[[(L*i/n/.9,0),(L*(i+1)/n/.9,0),(L*(i+1)/n/.9,1),(L*i/n/.9,1)] for i in range(n)])
  a.obj()
  PAL=('d_red','d_white')
  for i,(x,y,rz) in enumerate(POS):stall(i,x,y,rz,C,KIND[i%5],PAL)
  for n,f,x,y,rz,sc_ in(('HORSE',horse,3.7,-9.6,math.radians(125),.95),('ELEPHANT',eleph,-4.3,-10.4,math.radians(20),.88),('PEACOCK',peacock,3.9,-16.6,math.radians(120),.95),('HORSE_SMALL',horse,-4.1,-34.6,math.radians(60),.72)):
    b=MB('BOISHAKH_'+n,C);f(b,Tm(x,y,0,rz,sc_));b.obj()
  g=board(C,'BOISHAKH_GATE',-12.6,5.4,1.35,4.15,'txt_b',True,3.0)
  for s_ in(1,-1):
    T=Tm(0,-12.6,5.65,0 if s_>0 else math.pi)@Matrix.Translation((0,-.10,0));folk(g,2,T,1.7,.12)
    for q in(-1,1):
      folk(g,7,Tm(q*1.9,-12.6,5.25,0 if s_>0 else math.pi)@Matrix.Translation((0,-.08,0)),1.0)
      for k,i in enumerate((5,8,5)):folk(g,i,Tm(q*3.08,-12.6,2.95-k*.62,0 if s_>0 else math.pi)@Matrix.Translation((0,-.13,0)),.56)
  g.obj()
  mk_=MB('BOISHAKH_MASKS',C);j=0
  for y in(-4.9,-18.6,-22.6,-27.0,-31.2):
    for s_ in(-1,1):
      x=s_*(2.75 if y<-10 else 2.95);pole(mk_,x,y,2.5,.035)
      for f in(0,1):
        i=(0,1,3,4,2,0,4,1,3,2,1,0,3,4,0,2,1,3,4,0,2,1,0,3)[j];j+=1;T=Tm(x,y,2.75,s_*.28*(1 if f else -1)+f*math.pi)@Matrix.Translation((0,-.05,0));folk(mk_,i,T,1.35,.20)
      # ribbon tails
      for q in range(5):
        xx=x-.24+q*.12;L=.55+.12*(q%3);sheet(mk_,Matrix(),lambda u,v:(xx+(u-.5)*.05+.02*math.sin(v*6+q),y+.03*math.sin(v*5+q*2),GZ+2.18-v*L),1,8,('d_red','d_yel','d_white','d_grn','d_red')[q])
  mk_.obj();runners(C);st=MB('BOISHAKH_STRINGS',C);r=random.Random(5)
  for k,y in enumerate(np.arange(-5.8,-33.,-1.75)):
    if -17.2<y<-10.2:continue
    P=cat((-5.75,y,GZ+4.5),(5.0,y-.25,GZ+4.5),.55,26);st.tube(P,.004,'jute',4)
    for q,(p,t) in enumerate(along(P,.27,.2)):
      if q%6==3 and k%2==0:
        i=(7,6,8,5)[(q//6+k)%4];st.tube([p,p-V((0,0,.22))],.002,'jute',3);folk(st,i,Matrix.Translation(p-V((0,0,.22+.25)))@Matrix.Rotation(r.uniform(-.6,.6),4,'Z'),.58)
      else:
        s_=.115;m=('d_red','d_white','d_red','d_yel')[q%4] if k%2 else('d_red','d_white')[q%2];w=r.gauss(0,.03);st.add([p+V((-s_,0,0)),p+V((s_,0,0)),p+V((s_,w,-.20)),p+V((0,w,-.14)),p+V((-s_,w,-.20))],[[0,1,2,3,4],[4,3,2,1,0]],m)
  st.obj();print('boishakh photos to',lib._ph[0]);return C
# ============================================================ FALGUN
def marig(sd,m1):
  b=MB(f'gada_{sd}');r=random.Random(sd);vs=[];n=9
  for z,q in((-.6,.55),(-.25,.95),(.1,1.),(.45,.72),(.62,.3)):vs+=[(math.cos((j+.5*(z>0))*6.283/n)*q*r.uniform(.8,1.12),math.sin((j+.5*(z>0))*6.283/n)*q*r.uniform(.8,1.12),z*r.uniform(.85,1.15)) for j in range(n)]
  return vs,[[k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j] for k in range(4) for j in range(n)]+[[j for j in range(n)][::-1],[4*n+j for j in range(n)]]
def falgun():
  C=coll('DRESS_FALGUN');paint('txt_f','txt_falgun.jpg');paint('folk','folk.png',True);lib._ph[0]=200;r=random.Random(9);F=[marig(i,0) for i in range(5)]
  def flower(b,p,s,m):
    vs,fs=r.choice(F);b.add(vs,fs,m,None,False,M=Matrix.Translation(p)@Matrix.Rotation(r.uniform(0,6),4,'Z')@Matrix.Rotation(r.uniform(-.6,.6),4,'X')@Matrix.Scale(s,4))
  def garland(b,P,s=.036,cols=('gada','gada','gada2','gada3')):
    for q,(p,t) in enumerate(along(P,s*1.55)):flower(b,p,s*r.uniform(.88,1.1),cols[(q//9)%len(cols)])
  runners(C,4.6,xl=-5.75);g=MB('FALGUN_GARLANDS',C)
  for k,y in enumerate(np.arange(-6.4,-33.,-3.4)):garland(g,cat((-5.75,y,GZ+4.55),(5.0,y,GZ+4.55),.75,40),.05)
  ys=np.linspace(-4.6,-33.4,7)
  for x in(-5.75,5.0):
    for a,b_ in zip(ys[:-1],ys[1:]):
      garland(g,cat((x,a,GZ+4.5),(x,b_,GZ+4.5),.55,24),.04)
    for y in ys:
      P=[V((x+.075*math.cos(t*2.2),y+.075*math.sin(t*2.2),GZ+4.4-t*.105)) for t in range(32)];garland(g,P,.036,('gada3','gada2'))
  g.obj()
  # booth fronts keep their navy boards: garland curtains, orange cloth, paper flowers
  bf=MB('FALGUN_BOOTH_TRIM',C);pap=('d_mag','d_yel','d_org','d_vio','d_red')
  def paperflower(b,M,s,m):
    for k in range(9):
      a=k*6.283/9;T=M@Matrix.Rotation(a,4,'Y');b.add([(0,-.01,0),(s*.28,-.03,s*.55),(0,-.055,s),(-s*.28,-.03,s*.55)],[[0,1,2,3],[3,2,1,0]],m,None,M=T)
    b.lathe([(0,.05),(s*.2,.035),(s*.26,.0)],'d_yel' if m!='d_yel' else 'd_org',n=12,M=M@Matrix.Rotation(math.pi/2,4,'X'))
  for i,(x,y,rz) in enumerate(POS):
    M=Tm(x,y,0,rz);h=2.35;yy=-1.42
    for k in range(5):
      a=M@V((-1.5+k*.6,yy,h-.20));b_=M@V((-.9+k*.6,yy,h-.20));garland(bf,cat(a,b_,.20,10),.030)
    for sx in(-1,1):
      for q in range(3):garland(bf,[M@V((sx*(1.46-q*.09),yy,h-.2)),M@V((sx*(1.46-q*.09),yy,h-1.25-.25*(2-q)))],.030,(('gada','gada3'),('gada2','gada'),('gada3','gada2'))[q])
    sheet(bf,M,lambda u,v:((u-.5)*3.05,-1.40-.02*math.sin(u*60),h-.18-v*(.16+.10*abs(math.sin(u*math.pi*5)))),60,2,('d_org','d_yel','d_mag')[i%3])
    for q in range(4):paperflower(bf,M@Matrix.Translation((-1.25+q*.83,-1.45,h+.02)) if 0 else M@Matrix.Translation(((-1.52,-1.40,1.40,1.52)[q],-1.47,h+(.24,.05,.05,.24)[q])),.19,pap[(q+i)%5])
  bf.obj()
  # the wrapped mast with strings of balloons and little flags (Anik's picture, 14 Feb)
  hub=V((3.3,-15.6,GZ+7.6));b=MB('FALGUN_MAST',C);P=[V((3.3,-15.6,GZ+t*.38)) for t in range(21)];b.tube(P,[.075+.018*math.sin(t*2.1) for t in range(21)],'d_white',12);b.tube([V((3.3+.085*math.cos(t*.9),-15.6+.085*math.sin(t*.9),GZ+t*.076)) for t in range(100)],.012,'d_white',5);b.obj()
  bl=MB('FALGUN_BALLOONS',C);prof=lambda q:[(0,-1.25*q),(.55*q,-.95*q),(q,-.1*q),(.92*q,.45*q),(.5*q,.9*q),(0,1.02*q)]
  for k in range(15):
    a=6.283*k/15+.1;L=9.5+1.2*math.sin(k*2);e=hub+V((L*math.cos(a),L*math.sin(a),-2.2));e.x=max(-6.9,min(6.2,e.x));P=cat(hub,e,.5,18);bl.tube(P,.004,'jute',4)
    for q,(p,t) in enumerate(along(P,.42,.8)):
      if q%4==1:
        for j in range(3):bl.lathe(prof(r.uniform(.10,.13)),('d_sky','d_vio','d_white','d_blu')[(q//4+j+k)%4],p+V((r.gauss(0,.08),r.gauss(0,.08),-.06-j*.03)),14)
      else:s_=.07;bl.add([p-t*s_,p+t*s_,p-V((0,0,.15))],[[0,1,2],[2,1,0]],('d_red','d_grn','d_yel','d_org')[q%4])
  for j in range(16):bl.lathe(prof(r.uniform(.11,.15)),('d_sky','d_vio','d_white','d_blu')[j%4],hub+V((r.gauss(0,.2),r.gauss(0,.2),r.gauss(-.05,.14))),14)
  bl.obj()
  # palash: bare grey branches carrying flame-colored flowers, fallen petals under them
  for m_,a_,c_ in(('palash_a','#C93406','#F26A12'),('palash_b','#B52A08','#EE5510')):leafm(m_,a_,c_,.35)
  T_=tree('palash_tree',[bpy.data.materials['palash_a'],bpy.data.materials['palash_b']],'bark',5.2,77,leaves=24000,leaf=(.062,.034),trunk=.12,spread=.60);pet=MB('FALGUN_PETALS',C);pb=MB('FALGUN_TREE_RINGS',C)
  for i,(x,y,s_) in enumerate(((-4.6,-9.2,.95),(4.3,-9.9,.85),(4.2,-18.3,.80),(-4.4,-33.6,.95))):
    o=inst(T_,f'PALASH_{i+1}',C,(x,y,GZ+.35),i*1.7,s_);pb.lathe([(.62,0),(.62,.42),(.50,.42),(.50,.34),(0,.36)],'terracotta' if 'terracotta' in bpy.data.materials else 'clay',(x,y,GZ),28);garland(pb,[V((x+.64*math.cos(t*.2),y+.64*math.sin(t*.2),GZ+.38)) for t in range(33)],.032)
    for _ in range(420):
      q=abs(r.gauss(0,1.35));a=r.uniform(0,6.283);s=r.uniform(.022,.045);p=V((x+q*math.cos(a),y+q*math.sin(a),0));p.z=GZ+gmax(p.x,p.y,.04)+.004+r.random()*.012;u=V((math.cos(a*7),math.sin(a*7),r.uniform(-.1,.3)))*s;v=V((-math.sin(a*7),math.cos(a*7),r.uniform(-.1,.3)))*s*.45;pet.add([p-u,p+v+V((0,0,.006)),p+u,p-v+V((0,0,.006))],[[0,1,2,3]],r.choice(('d_org','gada2','d_red')))
  for _ in range(1500):
    x=r.uniform(-4.5,4.5);y=r.uniform(-33,-4);s=r.uniform(.012,.028);a=r.uniform(0,6);p=V((x,y,GZ+gmax(x,y,.04)+.004+r.random()*.006));u=V((math.cos(a),math.sin(a),r.uniform(0,.3)))*s;v=V((-math.sin(a),math.cos(a),0))*s*.6;pet.add([p-u,p+v,p+u,p-v],[[0,1,2,3]],r.choice(('gada','gada3','gada2','gada')))
  pet.obj();pb.obj()
  # yellow and orange cloth running down the lane, kites, honeycomb balls
  cl=MB('FALGUN_CLOTH',C)
  for x,m,ph in((-4.1,'d_yel',0),(3.6,'d_org',2)):
    for a,b_ in zip(np.linspace(-17.6,-33.2,5)[:-1],np.linspace(-17.6,-33.2,5)[1:]):
      def f(u,v,x=x,a=a,b_=b_):sag=.45*4*u*(1-u);w=.95*(.35+.65*math.sin(math.pi*u)**.6);q=v-.5;return (x+q*w,a+(b_-a)*u,GZ+4.35-sag-abs(q)*w*.25+.05*math.sin(v*17+ph)*(.4+w))
      sheet(cl,Matrix(),f,30,9,m)
  for k,y in enumerate(np.linspace(-17.6,-33.2,5)):cl.tube([(-5.75,y,GZ+4.5),(5.0,y,GZ+4.5)],.005,'jute',4)
  cl.obj();kt=MB('FALGUN_KITES',C)
  for k in range(20):
    x=r.uniform(-4.6,4.);y=-7.5-k*1.28;z=GZ+r.uniform(3.7,4.25) if abs(x)>1.5 else GZ+r.uniform(3.8,4.2);T=Matrix.Translation((x,y,z))@Matrix.Rotation(r.uniform(-.7,.7),4,'Z')@Matrix.Rotation(r.uniform(-.5,.5),4,'X');s=.30;c1,c2=r.choice((('d_sky','d_white'),('d_mag','d_yel'),('d_white','d_blu'),('d_org','d_vio'),('d_yel','d_red')))
    kt.add([(0,0,s),(s,0,0),(0,0,-s),(-s,0,0)],[[0,1,2],[2,1,0]],c1,None,M=T);kt.add([(0,0,s),(0,0,-s),(-s,0,0)],[[0,1,2],[2,1,0]],c2,None,M=T);kt.tube([(0,-.01,s),(0,-.01,-s)],.003,'culm_',4,M=T);kt.tube([(-s,-.01,0),(0,-.03,s*.42),(s,-.01,0)],.003,'culm_',4,M=T)
    sheet(kt,T,lambda u,v:((u-.5)*.05+.05*math.sin(v*9+k),.03*math.sin(v*7),-s-v*.62),1,10,c2);kt.tube([T@V((0,0,s*.4)),V((x,y+.1,GZ+4.5))],.002,'jute',3)
  for k in range(12):
    y=-6.2-k*2.3;x=(-3.3,3.1)[k%2]+r.gauss(0,.3);z=GZ+3.55+r.uniform(-.1,.3);c1,c2=pap[k%5],pap[(k+2)%5]
    for j in range(20):
      T=Matrix.Translation((x,y,z))@Matrix.Rotation(j*6.283/20,4,'Z');n=10;q=.17;kt.add([(q*math.sin(math.pi*t/n),0,q*math.cos(math.pi*t/n)) for t in range(n+1)],[list(range(n+1)),list(range(n+1))[::-1]],(c1,c2)[j//2%2],None,M=T)
    kt.tube([(x,y,z+.17),(x,y,GZ+4.5)],.002,'jute',3)
  kt.obj()
  g=board(C,'FALGUN_GATE',-12.6,5.4,1.35,4.15,'txt_f',True,3.0)
  for s_ in(-1,1):
    for q in range(5):garland(g,[V((s_*(2.95-q*.11),-12.6,GZ+3.42)),V((s_*(2.95-q*.11),-12.6,GZ+(1.0,1.35,1.75,2.15,2.55)[q]))],.036,(('gada','gada2'),('gada3','gada'))[q%2])
    garland(g,[V((s_*3.08+.09*math.cos(t*1.9),-12.57+.09*math.sin(t*1.9),GZ+.1+t*.075)) for t in range(60)],.036)
  for yy in(-12.68,-12.52):garland(g,cat((-2.75,yy,GZ+4.88),(2.75,yy,GZ+4.88),.0,8),.045);garland(g,cat((-2.75,yy,GZ+3.45),(0,yy,GZ+3.45),.22,12),.036);garland(g,cat((0,yy,GZ+3.45),(2.75,yy,GZ+3.45),.22,12),.036)
  g.obj()
  # red cut-out picture frame people hold up (Anik's picture), on two feet
  fr=MB('FALGUN_PHOTO_PROP',C);T=Tm(-3.7,-6.6,.42,math.radians(150))
  o_=[(-1.0,0),(-1.05,.5),(-.96,.62),(-1.02,.72),(-1.0,1.5),(-.85,1.62),(.0,1.57),(.92,1.64),(1.0,1.45),(.96,.9),(1.06,.8),(1.0,.68),(1.02,.05),(.88,-.06),(0,-.02),(-.88,-.05)];i_=[(x*.86,(z-.79)*.84+.79) for x,z in o_];n=len(o_)
  vs=[(x,y,z) for y in(-.02,.02) for ring in(o_,i_) for x,z in ring]
  fr.add(vs,[f for q in range(n) for f in([q,(q+1)%n,n+(q+1)%n,n+q],[3*n+q,3*n+(q+1)%n,2*n+(q+1)%n,2*n+q],[2*n+q,2*n+(q+1)%n,(q+1)%n,q],[n+q,n+(q+1)%n,3*n+(q+1)%n,3*n+q])],'d_red',None,M=T)
  for s_ in(-1,1):fr.box((s_*.7,0,-.22),(.05,.05,.46),'culm_',M=T);fr.box((s_*.7,0,-.40),(.06,.7,.05),'culm_',.005,M=T)
  fr.obj();stall(20,6.7,-16.6,-math.pi/2,C,'sweet',('d_org','d_yel'));print('falgun photos to',lib._ph[0]);return C
# ============================================================ COMPANY FAIR (names: exhibitors listed by The Financial Express for NSU's 10th National Career Fair; set in plain type, no logos)
COM=(('bKash','#C2185B'),('PATHAO','#C8202B'),('BRAC','#A0156A'),('CITY BANK','#1D3F7A'),('MARICO','#1C6FA8'),('ACI','#1A6B52'),('MGH GROUP','#22324A'),('MGI','#B5571B'),('BEXIMCO PHARMACEUTICALS','#23508F'))
def rollup(b,x,y,face,C,w=.85,h=2.0):
  f=face+math.pi/2;M=Tm(x,y,0,f);b.box((0,.03,.045),(w+.05,.20,.08),'steel',.02,M=M);b.tube([(0,.03,.08),(0,.03,h+.06)],.009,'steel',8,M=M);b.box((0,.01,h+.06),(w+.02,.035,.03),'steel',.004,M=M);b.box((0,.006,.08+h/2),(w,.004,h-.04),'white',M=M);photo(w,h-.04,M@V((0,-.001,.08+h/2)),face,C)
def company():
  C=coll('DRESS_COMPANY');lib._ph[0]=300;r=random.Random(77);flat('c_panel','#F2F1ED',.5);flat('c_floor','#3B3F46',.95,var=.08);flat('c_carpet','#24467E',.95,var=.08);flat('c_screen','#0E1013',.2);flat('c_spot','#FFFFFF',.4,em=8,emc='#FFF1DC');flat('c_plant','#3C6B2F',.6,var=.2);flat('c_chrome','#C9CCD0',.18,1.)
  for i,(x,y,rz) in enumerate(POS):
    nm,col=COM[i];mc=f'c_brand{i+1}';flat(mc,col,.45);M=Tm(x,y,0,rz);w,d,h=3.,2.5,2.5;b=MB(f'COMPANY_BOOTH_{i+1}',C)
    b.box((0,0,.03),(w,d,.06),'c_floor',M=M)
    for sx in(-1,1):
      for yy in(-d/2+.02,0,d/2-.02):b.box((sx*(w/2-.02),yy,h/2+.03),(.04,.04,h),'c_chrome',.006,M=M)
      b.box((sx*(w/2-.02),d/4,h/2),(.012,d/2-.05,h-.12),'c_panel',M=M);b.box((sx*(w/2-.02),-d/4,.55),(.012,d/2-.05,1.0),'c_panel',M=M);b.box((sx*(w/2-.02),0,h),(.04,d,.04),'c_chrome',M=M)
    b.box((0,d/2-.02,h/2),(w-.06,.012,h-.10),mc,M=M)
    for q in(-.5,.5):b.box((q,d/2-.03,h/2),(.03,.03,h),'c_chrome',M=M)
    b.box((0,-d/2,h+.12),(w,.05,.42),mc,.006,M=M);b.box((0,-d/2-.028,h-.10),(w,.008,.03),'white',M=M);b.box((0,d/2-.02,h),(w,.04,.04),'c_chrome',M=M)
    for q in(-1,0,1):
      b.tube([(q*.95,-d/2+.02,h+.28),(q*.95,-d/2-.32,h+.42)],.008,'black',6,M=M);b.cyl((q*.95,-d/2-.34,h+.34),.045,.11,'black',14,M=M);b.cyl((q*.95,-d/2-.34,h+.332),.038,.006,'c_spot',14,M=M)
    # counter, brochures, laptop, CV box, stools
    ty=-d/2+.36;b.box((-.35,ty,.53),(1.9,.55,.94),'c_panel',.02,M=M);b.box((-.35,ty-.28,.53),(1.84,.012,.84),mc,.004,M=M);b.box((-.35,ty,1.02),(2.0,.64,.04),'white',.012,M=M);z=1.04
    for q in range(3):
      for s in range(10):b.box((-1.1+q*.30+r.gauss(0,.004),ty+.02+r.gauss(0,.004),z+.002+s*.004),(.148,.21,.003),('paper',mc,'white')[(q+(s==9)*1)%3] if s==9 else 'white',rz=r.gauss(0,.08),M=M)
    b.box((-.10,ty+.06,z+.012),(.33,.23,.016),'steel',.006,M=M);b.box((-.10,ty-.06,z+.13),(.33,.012,.22),'steel',.006,rot=(-.25,0,0),M=M)
    b.box((.36,ty,z+.14),(.26,.22,.28),mc,.008,M=M);b.box((.36,ty,z+.283),(.16,.02,.004),'black',M=M)
    for q in range(5):b.lathe([(0,0),(.018,.002),(.022,.012),(.016,.02),(0,.022)],mc,n=10,M=M@Matrix.Translation((.10+r.uniform(-.07,.07),ty-.2+r.uniform(-.03,.05),z)))
    for q in(-.8,.1):
      T=M@Matrix.Translation((q,.25,.06));b.lathe([(0,0),(.20,0),(.21,.015),(.03,.03),(.025,.66)],'c_chrome',n=24,M=T);b.lathe([(0,.66),(.17,.66),(.185,.70),(.17,.735),(0,.74)],mc,n=24,M=T)
    T=M@Matrix.Translation((1.2,d/2-.35,.06));b.lathe([(0,0),(.13,0),(.17,.34),(.15,.34),(0,.30)],'white',n=20,M=T)
    for q in range(26):
      a=r.uniform(0,6.283);L=r.uniform(.35,.75);t=r.uniform(.15,.6);tip=V((math.cos(a)*L*t,math.sin(a)*L*t,.32+L));sd_=V((-math.sin(a),math.cos(a),0))*.045;mid=V((math.cos(a)*L*t*.4,math.sin(a)*L*t*.4,.32+L*.6));b.add([V((0,0,.3)),mid+sd_,tip,mid-sd_],[[0,1,2,3],[3,2,1,0]],'c_plant',None,M=T)
    b.box((0,d/2-.045,1.72),(1.12,.04,.67),'c_screen',.008,M=M);b.obj()
    o=photo(1.06,.60,M@V((0,d/2-.069,1.72)),rz-math.pi/2,C);o['screen']=1
    for px,pw,ph in((-1.05,.62,.88),(1.05,.62,.88)):photo(pw,ph,M@V((px,d/2-.031,1.62)),rz-math.pi/2,C)
    text(nm,.21,'white',C,M@V((0,-d/2-.03,h+.12)),rz,.004,f'COMPANY_NAME_{i+1}',width=w-.3)
  b=MB('COMPANY_CARPET',C);decal(b,'c_carpet',0,-22.6,3.6,19.2,dz=.012)
  for s_ in(-1,1):decal(b,'c_chrome',s_*1.82,-22.6,.05,19.2,dz=.016)
  b.obj()
  # box-truss gate
  b=MB('COMPANY_GATE',C)
  def truss(p,q,s=.29):
    p,q=V(p),V(q);d=(q-p).normalized();u=d.orthogonal().normalized();v=d.cross(u);cs=[(u*a+v*c)*s/2 for a,c in((1,1),(-1,1),(-1,-1),(1,-1))];L=(q-p).length;n=int(L/.4)
    for c in cs:b.tube([p+c,q+c],.022,'c_chrome',8)
    for i in range(n):
      for j in range(4):b.tube([p+d*(L*i/n)+cs[j],p+d*(L*(i+1)/n)+cs[(j+1)%4]],.009,'c_chrome',5)
  gy=-12.4
  for s_ in(-1,1):truss((s_*3.1,gy,GZ+.04),(s_*3.1,gy,GZ+4.6));b.box((s_*3.1,gy,GZ+.02),(.8,.8,.04),'steel',.006)
  truss((-3.24,gy,GZ+4.6),(3.24,gy,GZ+4.6));flat('c_head','#17325F',.5);b.box((0,gy,GZ+4.0),(5.7,.36,.86),'c_head',.01);b.box((0,gy,GZ+3.54),(5.7,.37,.05),'d_yel');b.obj()
  for s_ in(1,-1):text('NATIONAL CAREER FAIR',.40,'white',C,(0,gy-s_*.185,GZ+4.10),0 if s_>0 else math.pi,.004,'GATE_TEXT',width=5.1);text('NORTH SOUTH UNIVERSITY',.17,'white',C,(0,gy-s_*.185,GZ+3.74),0 if s_>0 else math.pi,.004,'GATE_TEXT2')
  b=MB('COMPANY_STANDS',C)
  for x,y,dg in((-3.0,-14.4,-15),(3.0,-15.2,195),(-3.1,-20.4,-12),(3.2,-22.3,192),(-3.1,-27.6,-10),(3.2,-29.5,190),(-2.9,-6.4,-40),(2.9,-7.2,220)):rollup(b,x,y,math.radians(dg),C)
  # registration desk, feather flags, high tables
  M=Tm(4.6,-10.2,0,-math.pi/2-.35);tablecloth(b,M,2.4,0,('c_brand4',),None);b.box((0,-.02,.773),(2.4,.75,.006),'white',M=M)
  for q in range(4):
    for s in range(14):b.box((-.9+q*.3,.05,.78+s*.004),(.21,.297,.003),'white',rz=r.gauss(0,.05),M=M)
  for q in range(7):b.tube([(.45+q*.07,-.2,.78),(.45+q*.07+.01,-.06,.785)],.005,('d_blu','d_blk')[q%2],6,M=M)
  text('REGISTRATION',.16,'white',C,M@V((0,-.42,.45)),-math.pi/2-.35,.002,'REG_TEXT')
  for k,(x,y) in enumerate(((-3.9,-9.4),(-4.0,-13.6),(3.9,-18.6),(-3.9,-24.),(3.9,-25.9),(-3.9,-31.4),(3.9,-33.))):
    m=f'c_brand{k+1}';T=Tm(x,y,0,(-.5,.5)[x>0]);b.box((0,0,.03),(.45,.45,.05),'steel',.01,M=T);P=[(0,0,0),(0,0,2.6),(.06,0,3.1),(.25,0,3.45),(.52,0,3.5)];b.tube(P,.012,'steel',8,M=T)
    for s_ in(1,-1):
      vs=[(0.01,s_*.003,.75),(.62,s_*.003,1.0),(.66,s_*.003,2.7),(.53,s_*.003,3.48),(.26,s_*.003,3.44),(.07,s_*.003,3.08),(.01,s_*.003,2.6)];b.add(vs,[list(range(7))[::s_]],m,None,M=T)
  for x,y in((-3.3,-17.2),(3.4,-20.0),(-3.4,-30.2)):
    T=Tm(x,y);b.lathe([(0,0),(.24,0),(.25,.015),(.035,.04),(.03,1.04)],'c_chrome',n=24,M=T);b.lathe([(0,1.04),(.32,1.04),(.33,1.055),(.32,1.075),(0,1.075)],'white',n=32,M=T)
    for q in range(3):b.lathe([(.024,0),(.033,.085),(.031,.085),(.022,.006)],'paper',n=14,M=T@Matrix.Translation((.12*math.cos(q*2),.12*math.sin(q*2),1.075)))
  b.obj()
  ba=MB('COMPANY_BALLOONS',C)
  for s_ in(-1,1):
    for k in range(17):
      for j in range(4):a=j*math.pi/2+k*.6;q=.135;c=(s_*3.62+.15*math.cos(a),gy+.15*math.sin(a),GZ+.16+k*.21);ba.lathe([(0,-1.2*q),(.6*q,-.95*q),(q,-.1*q),(.92*q,.45*q),(.5*q,.9*q),(0,1.02*q)],('d_blu','d_white','d_yel','d_white')[(j+k)%4],c,14)
  ba.obj();print('company photos to',lib._ph[0]);return C
if __name__=='__main__':
  import sys
  openp();mats();CS=[boishakh(),falgun(),company()];bpy.context.view_layer.update()
  for c in CS:
    c['hide_with']='' ;tri=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in c.objects if o.type=='MESH');print(c.name,len(c.objects),'objects',tri//1000,'k tris')
    lo=[(o.name,) for o in c.objects if o.type=='MESH' and 0]
  # keep-clear check along the walk line
  for c in CS:
    bad=set()
    for o in c.objects:
      if o.type!='MESH':continue
      M=np.array(o.matrix_world);co=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3];k=(np.abs(co[:,0])<1.2)&(co[:,1]<-3)&(co[:,1]>-30.3)&(co[:,2]>GZ+.05)&(co[:,2]<GZ+2.6)
      if k.any():bad.add((o.name,round(float(co[k][:,2].min()-GZ),2)))
    print('CLEAR',c.name,bad)
  bpy.data.libraries.write('/tmp/w/out/plaza_dress.blend',set(CS),fake_user=True,compress=True);print('lib',os.path.getsize('/tmp/w/out/plaza_dress.blend')//1024,'KB')
  for c in CS:c.hide_render=True
  bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/out/dress_test.blend',compress=True)
