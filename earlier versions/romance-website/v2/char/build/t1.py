import sys;sys.path.insert(0,'/tmp/c')
from people import *;from spec import *;from rig0 import *
import time
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;who=sys.argv[1]
c=bpy.data.collections.new('X');sc.collection.children.link(c);t=time.time()
B=Body(AJ if who=='A' else TA);h=head(B,c,1024);print('built',time.time()-t,{o.name:len(o.data.polygons) for o in c.objects})
for o in c.objects:
    if o.data.shape_keys:
        for q in o.data.shape_keys.key_blocks: q.value=0
        for k,v in eval(sys.argv[2]).items():
            q=o.data.shape_keys.key_blocks.get(k)
            if q:q.value=v
studio(12);E=B.eye;L=(0,h.hc[1],E[2]-.015)
shot(f'/tmp/c/{who}1.png',(0,-1.5,E[2]),L,112,(520,520));shot(f'/tmp/c/{who}2.png',(-.95,-1.1,E[2]+.03),L,112,(520,520));shot(f'/tmp/c/{who}5.png',(-1.6,h.hc[1]-.05,E[2]),L,112,(520,520))
