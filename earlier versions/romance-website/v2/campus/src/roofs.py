# ---- the two long roofs: worn membrane in several tones, and terraces with timber, benches, plants and string lights
R2=random.Random(77)
TERR=[(1.,-26.5,14.,-13.6),(16.5,-26.5,29.5,-13.6),(-24.,-26.5,-9.,-13.6),(-9.,13.6,8.,23.6),(12.,13.6,30.,23.6)]   # x0,y0,x1,y1
RZ=35.2
for nm in('SAC_roof','NAC_roof','SAC_penthouses','NAC_penthouses'):      # clear the small vents and strips where a terrace goes
  o=bpy.data.objects[nm];bm=bmesh.new();bm.from_mesh(o.data);seen=set();kill=[]
  for v0 in bm.verts:
    if v0 in seen:continue
    st=[v0];isl=[];seen.add(v0)
    while st:
      v=st.pop();isl.append(v)
      for e in v.link_edges:
        w=e.other_vert(v)
        if w not in seen:seen.add(w);st.append(w)
    P=[o.matrix_world@v.co for v in isl];c=sum(P,Vector())/len(P);sx=max(p.x for p in P)-min(p.x for p in P);sy=max(p.y for p in P)-min(p.y for p in P)
    if c.z>RZ+.02 and max(p.z for p in P)<RZ+1.6 and max(sx,sy)<3 and any(a<c.x<x1 and b<c.y<d for a,b,x1,d in TERR):kill+=isl
  print(nm,'vents removed',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free()
pbr('membrane_a','concrete',5.,tint=hx('#8E867C'),grime=.75,streak=False);pbr('membrane_b','concrete',4.,tint=hx('#6C6A6B'),grime=.7,streak=False);pbr('membrane_c','terracotta',2.4,tint=hx('#B99F90'),grime=.5,streak=False);pbr('membrane_d','concrete',4.,tint=hx('#A79A86'),grime=.8,streak=False)
pbr('decking','slat',1.8,tint=(1.15,1.16,1.12,1),grime=.35,streak=False);flat('planter','#4A4744',.7,var=.15);flat('cushion','#B8563A',.9,sheen=.3);flat('cushion2','#D9B24A',.9,sheen=.3);flat('soil2','#2A211A',.95);flat('bulbroof','#FFD9A0',.3,em=16,emc='#FFBE70')
RT=MB('ROOF_SURFACES',RF)
def sheet(x0,y0,x1,y1,m,z):RT.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
for y0,y1,xa,xb in((-27.9,-12.75,-60.6,30.2),(12.75,24.4,-60.6,50.),(-36.6,-28.1,-1.2,-27.8),(-36.6,-28.1,15.8,30.2),(24.6,36.6,-32.8,-7.),(24.6,36.6,9.7,50.)):
  if xa>xb:xa,xb=xb,xa
  x=xa;k=0
  while x<xb-.1:
    w=min(R2.choice((4.5,6.,7.5,9.)),xb-x);ys=[y0,y0+(y1-y0)*R2.uniform(.35,.65),y1]
    for a,b in zip(ys[:-1],ys[1:]):sheet(x+.03,a+.03,x+w-.03,b-.03,R2.choice(('membrane_a','membrane_a','membrane_b','membrane_b','membrane_c','membrane_d')),RZ+.012)
    x+=w
RT.obj()
TM=MB('ROOF_TERRACES',RF);BU=MB('ROOF_BULBS',RF)
lfr=[leafm('leaf_roof_a','#2C4A1C','#6F9040'),leafm('leaf_roof_b','#46602A','#93A94E')]
cr=[clump(f'roof_shrub{i}',lfr,230,(.42,.22),170+i,fl=.3,flat_=.75) for i in range(3)];tr=[tree(f'roof_tree{i}',lfr,'bark',3.4,40+i,crown=1.3,leaves=2600,leaf=(.22,.08),trunk=.06) for i in range(2)]
def bench(M,cu):
  for q in(-.17,0,.17):TM.box((0,q,.44),(1.8,.14,.05),'decking',.008,M=M)
  for q in(-.7,.7):TM.box((q,0,.21),(.07,.44,.42),'blackmetal',M=M)
  TM.box((R2.uniform(-.5,.5),0,.52),(.46,.42,.12),cu,.04,M=M)
def swag(a,b,sag,step=.62):
  n=max(6,int((b-a).length/step));pt=[a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)];TM.tube(pt,.012,'black',4)
  for p in pt[1:-1]:BU.lathe([(0,-.065),(.04,-.035),(.04,0),(0,.045)],'bulbroof',p-Vector((0,0,.06)),6)
for k,(x0,y0,x1,y1) in enumerate(TERR):
  z=RZ+.16;TM.box(((x0+x1)/2,(y0+y1)/2,RZ+.08),(x1-x0,y1-y0,.15),'decking',.01)
  for j in range(4):   # a tiled path across the timber
    TM.box((x0+(x1-x0)*(.14+.24*j),(y0+y1)/2,z+.01),(1.1,(y1-y0)*.62,.03),'membrane_d',.004)
  for x in(x0+.5,x1-.5):
    for i in range(3):
      y=y0+1.6+i*(y1-y0-3.2)/2;TM.box((x,y,z+.24),(.62,2.1,.48),'planter',.02);TM.box((x,y,z+.485),(.52,2.,.02),'soil2')
      for u in(-.65,0,.65):inst(R2.choice(cr),'ROOF_SHRUB',RF,(x,y+u,z+.72),R2.uniform(0,6),R2.uniform(.42,.6))
  nx=max(2,int((x1-x0-4)/3.6))
  for i in range(nx):
    x=x0+3.+i*(x1-x0-6)/max(1,nx-1)
    for y,r in((y0+1.3,0),(y1-1.3,math.pi)):bench(Matrix.Translation((x,y,z))@Matrix.Rotation(r+R2.uniform(-.06,.06),4,'Z'),R2.choice(('cushion','cushion2')))
  for x,y in((x0+1.8,y1-1.),(x1-1.8,y0+1.),((x0+x1)/2,(y0+y1)/2)):
    TM.lathe([(0,0),(.42,0),(.52,.55),(.47,.55),(.44,.48),(0,.48)],'planter',(x,y,z),16);inst(R2.choice(tr),'ROOF_TREE',RF,(x,y,z+.45),R2.uniform(0,6),R2.uniform(.8,1.05))
  C=[Vector((x,y,z+3.1)) for x in(x0+.25,(x0+x1)/2,x1-.25) for y in(y0+.25,y1-.25)]
  for c in C:TM.cyl(Vector((c.x,c.y,z)),.035,3.15,'blackmetal',8)
  for a,b in((0,3),(1,2),(2,5),(3,4),(0,2),(2,4),(1,3),(3,5),(2,3)):swag(C[a],C[b],.55)
TM.obj();BU.obj()
