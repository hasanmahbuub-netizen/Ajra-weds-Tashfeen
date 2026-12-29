# shared by gallery, canteen, auditorium: marks for the browser, bamboo, soft props
from lib import *
import lib
def mark(name,p,to=None,**kw):
  c=coll('MARKS');o=bpy.data.objects.new(name,None);o.empty_display_size=.25;o.empty_display_type='ARROWS';c.objects.link(o);o.location=p
  if to is not None:o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
  for k,v in kw.items():o[k]=v
  return o
def walk(pts,step=1.3):
  """evenly spaced standing points along the given path, view turning gently from one target to the next"""
  P=[(Vector(p),Vector(t)) for p,t in pts];out=[]
  for (a,ta),(b,tb) in zip(P[:-1],P[1:]):
    n=max(1,round((b-a).length/step));out+=[(a.lerp(b,i/n),ta.lerp(tb,i/n)) for i in range(n)]
  for i,(p,t) in enumerate(out+[P[-1]]):mark(f'WALK_{i+1:02d}',p,t)
def bamboo(name,n,h,seed,spread=.55,leaves=5200):
  r=random.Random(seed);mb=MB(name);tips=[]
  for i in range(n):
    a=r.uniform(0,6.283);q=spread*r.random()**.6;p=Vector((math.cos(a)*q,math.sin(a)*q*.6,0));H=h*r.uniform(.72,1.05);ln=Vector((r.gauss(0,.10),r.gauss(0,.10),0))+Vector((math.cos(a),math.sin(a),0))*.10;rad=r.uniform(.020,.034);pts=[]
    for j in range(15):t=j/14;pts.append(p+Vector((0,0,H*t))+ln*H*t**2.4)
    mb.tube(pts,[rad*(1-.75*j/14) for j in range(15)],r.choice(('culm','culm','culm_dry')),7,cap=False)
    k=.42
    while k<H*.96:
      t=k/H;c=p+Vector((0,0,k))+ln*H*t**2.4;mb.cyl(c,rad*(1-.75*t)*1.16,.014,'culm_node',7)
      if t>.28 and r.random()<.85:
        b=r.uniform(0,6.283);L=r.uniform(.5,1.3)*(1.2-.5*t);d=Vector((math.cos(b),math.sin(b),r.uniform(.25,.8))).normalized();e=[c+d*L*u-Vector((0,0,.35*L*u*u)) for u in(0,.35,.7,1)];mb.tube(e,.0045,'culm',4,cap=False);tips+=e[1:]
      k+=r.uniform(.30,.42)
  for i in range(leaves):
    t=r.choice(tips)+Vector((r.gauss(0,.10),r.gauss(0,.10),r.gauss(0,.08)));a=r.uniform(0,6.283);d=Vector((math.cos(a),math.sin(a),r.uniform(-1.1,.1))).normalized();l=r.uniform(.10,.20);w=l*.13;s_=d.cross(Vector((r.gauss(0,.4),r.gauss(0,.4),1))).normalized();u=s_.cross(d)
    mb.add([t,t+d*l*.4+s_*w*.5+u*w*.2,t+d*l-u*l*.12,t+d*l*.4-s_*w*.5+u*w*.2],[[0,1,2],[0,2,3]],r.choice(('bam_a','bam_a','bam_b','bam_c')),[((0,0),(1,.5),(0,1)),((0,0),(0,1),(1,.5))],True)
  return mb.mesh()
def bammats():
  flat('culm','#5F7A35',.4,var=.25);flat('culm_dry','#9C8A4E',.5,var=.2);flat('culm_node','#A3A77C',.6);leafm('bam_a','#5C8A22','#B4CF4A',.6);leafm('bam_b','#7DA52E','#D2DE62',.6);leafm('bam_c','#3E6A1C','#86AB38',.55)
