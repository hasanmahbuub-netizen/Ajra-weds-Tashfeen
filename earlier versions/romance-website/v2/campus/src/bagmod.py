from lib import *
def bag(name,c,loc,rz,note=False,mat='bagred'):
  """0.44 m backpack: body, front pocket, piping, zips, handle, straps"""
  me=bpy.data.meshes.new(name);bm=bmesh.new()
  def blob(cx,cy,cz,w,d,h,cut,px=2.6):
    g=bmesh.ops.create_cube(bm,size=2);vs=g['verts'];ed=list({e for v in vs for e in v.link_edges});r=bmesh.ops.subdivide_edges(bm,edges=ed,cuts=cut,use_grid_fill=True);vs=list({v for f in bm.faces for v in f.verts if v.tag is False})
    for v in vs:
      x,y,z=v.co;n=(abs(x)**px+abs(y)**px+abs(z)**px)**(1/px);m=max(abs(x),abs(y),abs(z));k=m/n if n else 1;x,y,z=x*k,y*k,z*k
      t=z*.5+.5;x*=1-.16*max(0,t-.55)**1.4*2;y*=1.08-.30*t
      wr=.010*math.sin(z*9+x*5)*(1-t)+.006*math.sin(x*13+z*7)
      v.co=(cx+x*w/2,cy+y*d/2+(-wr if y<0 else 0),cz+z*h/2);v.tag=True
  blob(0,0,.22,.31,.17,.44,9,3.4);blob(0,-.098,.135,.245,.085,.215,7,3.6)
  bm.to_mesh(me);bm.free();boxuv(me);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(name,me);c.objects.link(o)
  x=MB(name+'_DETAIL',c)
  arc=lambda w,z0,z1,y,n=16:[(w*math.cos(t)*(1 if abs(math.cos(t))<.98 else 1),y,z0+(z1-z0)*math.sin(t)) for t in np.linspace(.12,math.pi-.12,n)]
  x.tube(arc(.138,.24,.425,-.040),.0045,'bagdark',6);x.tube(arc(.138,.24,.425,-.052),.0022,'black',5);x.tube(arc(.108,.13,.222,-.128),.004,'bagdark',6);x.box((.09,-.137,.185),(.008,.006,.03),'steel',.002);x.box((-.085,-.07,.385),(.008,.006,.03),'steel',.002,rot=(0,.5,0))
  x.tube([(-.035,.055,.425),(-.034,.055,.462),(-.015,.055,.482),(.015,.055,.482),(.034,.055,.462),(.035,.055,.425)],.008,'bagdark',8,flat=.6)
  for q in(-1,1):x.tube([(q*.055,.07,.40),(q*.075,.112,.385),(q*.088,.135,.30),(q*.095,.13,.19),(q*.108,.105,.09),(q*.12,.07,.045)],[.022,.028,.03,.028,.016,.012],'bagdark',8,flat=.32)
  x.tube([(-.158,-.02,.30),(-.10,-.112,.292),(0,-.128,.29),(.10,-.112,.292),(.158,-.02,.30)],.011,'bagdark',6,flat=.25)
  x.box((0,-.1235,.33),(.05,.004,.022),'black',.002)
  d=x.obj();d.parent=o
  if note:
    n=MB('NOTE',c)   # folded card tucked under the front strap; the face is PHOTO-style 0-1 UV
    n.add([(-.055,-.003,-.0375),(.055,-.003,-.0375),(.055,0,.0375),(-.055,0,.0375)],[[0,1,2,3]],'paper',[((0,0),(1,0),(1,1),(0,1))]);n.add([(-.055,.001,-.036),(.054,.004,-.036),(.055,.001,.0375),(-.055,.001,.0375)],[[0,1,2,3]],'paper');e=n.obj((0,-.136,.262));e.rotation_euler=(-.10,.06,0);e.parent=o
  o.location=loc;o.rotation_euler=(-.10,0,rz);return o
def idcard(name,c,loc):
  flat('lanyard','#1E4FB0',.6);x=MB(name,c);x.quad((-.027,-.043,.002),(.027,-.043,.002),(.027,.043,.002),(-.027,.043,.002),flat(name+'_FACE','#F2F2EE',.35));x.box((0,0,.0008),(.060,.094,.0014),'white');x.box((0,.05,.002),(.014,.006,.003),'steel')
  p=[(0,.052,.003),(.02,.10,.003),(.09,.16,.003),(.13,.24,.003),(.08,.33,.003),(-.03,.32,.004),(-.08,.24,.004),(-.05,.15,.005),(-.01,.09,.004),(0,.052,.003)];q=[]
  for i in range(len(p)-1):
    for t in(0,.5):q.append(tuple(a+(b-a)*t for a,b in zip(p[i],p[i+1])))
  x.tube(q,.0075,'lanyard',6,False,flat=.12);return x.obj(loc,.4)
