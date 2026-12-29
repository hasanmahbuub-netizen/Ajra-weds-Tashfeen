from lib import *
import lib
bpy.ops.wm.open_mainfile(filepath='/tmp/w/out/plaza.blend');s=bpy.context.scene;lib._ph[0]=0
T0=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((-57,-3.5,-.64));XF=Matrix.Translation((-18.7,-.05,-11.))@T0.inverted()
kill=[o for o in bpy.data.objects if o.name.startswith(('Bridge_','CAM_','BAG','NOTE','ID_','CUPS','Round_col_x')) or o.type in('LIGHT','CAMERA') or any(c.name.startswith('LIGHT_') for c in o.users_collection)]
for o in kill:bpy.data.objects.remove(o)
for n in('LIGHT_DUSK','LIGHT_MORNING'):bpy.data.collections.remove(bpy.data.collections[n])
for w in list(bpy.data.worlds):bpy.data.worlds.remove(w)
for o in list(s.objects):
  if o.parent is None:
    if o.name.startswith('PHOTO_67'):bpy.data.objects.remove(o);continue
    o.matrix_world=XF@o.matrix_world
  if o.name.startswith('PHOTO_'):o.name='FAR_'+o.name
R=random.Random(4);B=coll('BRIDGE');PH=coll('PHOTOS');LG=coll('LIGHT');W,H,L=1.6,3.2,13.
flat('steelgreen','#4A5052',.45,.4,var=.1);flat('tube2','#FFFFFF',.5,em=3.2,emc='#FFF1DA');glass('bglass','#DCE4E2',.0,.9);flat('bolt','#5A5E60',.35,.9);flat('gasket','#141516',.7);flat('mat','#2B2C30',.95,var=.2);flat('alu','#C9CBCB',.35,.9)
pbr('tilefloor','floorcream',2.4,grime=.15,streak=False);pbr('panelwhite','plaster',3.,tint=hx('#F3EEE4'),nrm=.3,grime=.06,streak=False)
f=MB('BRIDGE_FLOOR',B);y0,y1=-L-3.6,L+3.6
f.quad((-W+.3,y0,0),(W-.3,y0,0),(W-.3,y1,0),(-W+.3,y1,0),'tilefloor',[(-W+.3,y0),(W-.3,y0),(W-.3,y1),(-W+.3,y1)])
for q in(-1,1):a,b=sorted((q*W,q*(W-.3)));f.quad((a,y0,0),(b,y0,0),(b,y1,0),(a,y1,0),'terracotta',[(a,y0),(b,y0),(b,y1),(a,y1)])
f.box((0,0,-.5),(2*W+.5,2*L+1.2,.96),'panelwhite',.01,along=None);f.obj()
r=MB('BRIDGE_ROOF',B);n=26;CUT=2*L/n*2
for q in(-1,1):r.box((0,q*(CUT+(L+.6-CUT)/2),H+.42),(2*W+.5,L+.6-CUT,.75),'panelwhite',.004,along=None)
rc_=MB('ROOF_CUT',B);rc_.box((0,0,H+.42),(2*W+.5,2*CUT,.75),'panelwhite',.004,along=None);rc_.obj()
for i in range(n+1):
  y=-L+i*2*L/n;r.box((0,y,H+.035),(2*W,.012,.006),'gasket')
for x in(-.8,.8):r.box((x,0,H+.036),(.012,2*L,.006),'gasket')
for i in range(6):
  y=(-10.6,-7.,-4.,4.,7.,10.6)[i];r.box((0,y,H-.012),(.16,1.9,.05),'alu',.01);r.quad((-.065,y-.92,H-.038),(-.065,y+.92,H-.038),(.065,y+.92,H-.038),(.065,y-.92,H-.038),'tube2')
r.obj()
t=MB('BRIDGE_TRUSS',B);g=MB('BRIDGE_GLASS',B);bay=2*L/8
for q in(-1,1):
  x=q*(W-.06)
  t.box((x,0,.13),(.13,2*L,.24),'steelgreen',.008);t.box((x,0,H-.11),(.13,2*L,.22),'steelgreen',.008)
  for i in range(9):t.box((x,-L+i*bay,H/2),(.12,.14,H-.3),'steelgreen',.006)
  for i in range(8):
    a=-L+i*bay;b=a+bay;(p,k)=((a,b) if i<4 else (b,a));A,Bb=Vector((x,p+.07*(1 if p<k else -1),.28)),Vector((x,k-.07*(1 if p<k else -1),H-.26));d=Bb-A;an=math.atan2(d.z,d.y)
    t.box((A+Bb)/2,(.075,d.length,.11),'steelgreen',.005,rot=(an,0,0))
    for e in(A,Bb):
      t.box((x-q*.045,e.y,e.z),(.012,.34,.30),'steelgreen',.004)
      for u in(-.1,0,.1):
        for v in(-.08,.08):t.cyl((x-q*.051,e.y+u,e.z+v),.013,-q*.012,'bolt',6,axis='X')
  xg=q*(W+.07)
  for i in range(17):t.box((xg,-L+i*bay/2,H/2),(.07,.05,H),'frame',.004)
  for z in(.30,1.28,2.72):t.box((xg,0,z),(.06,2*L,.045),'frame',.004)
  for i in range(16):
    a=-L+i*bay/2+.025;b=a+bay/2-.05
    for z0,z1 in((.32,1.26),(1.30,2.70),(2.74,H)):g.quad((xg,a,z0),(xg,b,z0),(xg,b,z1),(xg,a,z1),'bglass')
  t.tube([(q*(W-.24),-L+.1,1.02),(q*(W-.24),L-.1,1.02)],.021,'steel',12)
  for i in range(17):y=-L+.1+i*(2*L-.2)/16;t.tube([(q*(W-.24),y,1.02),(q*(W-.20),y,.95),(q*(W-.10),y,.93)],.008,'steel',6)
t.obj();gg=g.obj();gg.hide_render=True;gg.hide_viewport=True
# cheap glass: a few slanting streaks of reflected sky, dithered, no shadow
m=new('glass_streak');n_=G(m.node_tree);uv=n_.n('SeparateXYZ',{0:n_.n('UVMap',uv_map='UVMap')});ed_=n_.m('MULTIPLY',n_.sm(uv.outputs[0],0.,.35),n_.m('SUBTRACT',1.,n_.sm(uv.outputs[0],.65,1.)));al=n_.m('MULTIPLY',n_.m('MULTIPLY',ed_,n_.m('ADD',.35,n_.m('MULTIPLY',uv.outputs[1],.65))),.15)
x_=n_.n('MixShader',{0:al});n_.put(x_.inputs[1],n_.n('BsdfTransparent'));n_.put(x_.inputs[2],n_.n('Emission',{'Color':hx('#DDE9F2'),'Strength':.9}));n_.out(x_);m.surface_render_method='DITHERED';m.use_transparent_shadow=False
rf=MB('BRIDGE_REFLECTIONS',B)
for q in(-1,1):
  xg=q*(W+.045)
  for i in range(16):
    if R.random()<.3:continue
    a=-L+i*bay/2+.04;w=bay/2-.08
    for _ in range(R.choice((1,2))):
      s0=R.uniform(.0,.45)*w;sw=R.uniform(.10,.34)*w;sl=.30*w
      rf.add([(xg,a+s0,1.31),(xg,a+s0+sw,1.31),(xg,a+min(w,s0+sw+sl),2.69),(xg,a+min(w-.02,s0+sl),2.69)],[[0,1,2,3]],'glass_streak',[((0,0),(1,0),(1,1),(0,1))])
ro=rf.obj();ro.visible_shadow=False;bpy.data.materials['bglass'].surface_render_method='DITHERED'
# portals into the two wings, doors standing open, a lit lobby beyond
for q in(-1,1):
  p=MB('PORTAL_'+('N' if q>0 else 'S'),B);y=q*(L+.12);dw,dh=2.1,2.45
  for v in(-1,1):p.box((v*(dw/2+.45),y,H/2+.1),(.9,.24,H+.4),'brick',along=None);p.box((v*(dw/2-.03),y,dh/2),(.07,.28,dh),'frame',.005)
  p.box((0,y,(dh+H+.5)/2),(dw,.24,H+.5-dh),'brick',along=None);p.box((0,y,dh-.03),(dw,.28,.07),'frame',.005)
  for v in(-1,1):
    M=Matrix.Translation((v*(dw/2-.07),y+q*.10,0))@Matrix.Rotation((-v if q>0 else v)*math.radians(84),4,'Z');w=dw/2-.09
    for u in(.04,w-.04):p.box((-v*u,0,1.19),(.08,.045,2.36),'frame',.005,M=M)
    for z in(.09,1.05,2.33):p.box((-v*w/2,0,z),(w,.045,.10),'frame',.005,M=M)
    p.quad((-v*.08,0,.14),(-v*(w-.08),0,.14),(-v*(w-.08),0,2.28),(-v*.08,0,2.28),'bglass',M=M)
  ye=q*(L+3.5);p.box((0,ye,1.6),(5,.2,3.6),'wall',along=None)
  for v in(-1,1):p.box((v*2.35,q*(L+1.9),1.6),(.2,3.4,3.6),'wall',along=None)
  waffle(p,-2.25,2.25,min(q*(L+.24),q*(L+3.4)),max(q*(L+.24),q*(L+3.4)),3.1,'waffle',.78,.24);p.box((0,q*(L+1.9),3.6),(4.7,3.4,.1),'concrete')
  p.quad((-2.25,q*(L+.2),.001),(2.25,q*(L+.2),.001),(2.25,q*(L+3.5),.001),(-2.25,q*(L+3.5),.001),'terracotta',[(-2.25,0),(2.25,0),(2.25,3.3),(-2.25,3.3)] if 1 else None)
  p.box((0,q*(L-.55),.006),(1.7,.9,.012),'mat',.004)
  p.obj()
  photo(1.5,1.0,(0,ye-q*.11,1.65),-q*math.pi/2,PH);area(LG,'LOBBY_'+('N' if q>0 else 'S'),(0,q*(L+1.9),3.0),(0,q*(L+1.9),0),(2.4,1.6),70,'#FFE9CC')
  for v in(-1,1):photo(.42,.594,(v*(dw/2+.32),q*(L-.004),1.62),-q*math.pi/2,PH)
s.world=None;w=sky(1.9,'#7FA3C9','#F3E3CC',((-.88,-.1,.42),'#FFD79A',4.));split_world(w,1.9,.36);sun(LG,9.,25,182,'#FFCF96',1.1);sky_suns(LG,2.3,.9,.9,azw=180,aze=0);setup(1.1)
for q in(-1,1):area(LG,'GLASS_FILL_'+str(q),(q*(W+.05),0,1.7),(0,0,1.5),(2.6,25),210,'#EDF1F2')
probe(LG,(-W-.45,-L-.6,-.35),(W+.45,L+.6,H+.35),(8,50,8),12)
bpy.data.objects['GI_VOLUME'].data.intensity=2.1
s.camera=cam('CAM_axis',(0,-11.5,1.5),(0,8,1.4),24);cam('CAM_low',(.9,-4,.75),(-.6,6,1.5),22);cam('CAM_out',(-1.0,3,1.6),(1.7,-1.5,1.2),20);cam('CAM_east',(-.9,0,1.65),(12,-1,-2.),20)
save('/tmp/w/out/bridge.blend')
