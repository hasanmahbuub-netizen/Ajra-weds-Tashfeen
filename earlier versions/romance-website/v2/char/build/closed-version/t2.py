import sys;sys.path.insert(0,'/tmp/c')
from dress import *;from spec import *;from rig0 import *
import time;t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;who=sys.argv[1]
c=bpy.data.collections.new('X');sc.collection.children.link(c)
B=Body(AJ if who=='A' else TA);R=Rig(B,c);T=Tailor(R);g=(ajra if who=='A' else tash)(T);print('dressed',time.time()-t,{o.name:len(o.data.polygons) for o in c.objects if o.type=='MESH'})
if who=='T':
    for o in g['coat' if len(sys.argv)<3 else 'shirt']: o.hide_render=True
mesh('b',T.V,T.F,c,matP('sk',(.55,.33,.2)))
studio(10);z=B.spec['H']/2
shot(f'/tmp/c/{who}3.png',(0,-6,z+.1),(0,0,z),95,(420,620));shot(f'/tmp/c/{who}4.png',(3.6,-4.8,z+.3),(0,0,z),95,(420,620));print(time.time()-t)
