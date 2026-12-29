import bpy, math
from mathutils import Vector
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for o in bpy.data.objects:
    if not o.name.startswith('CHAIR_') or o.type!='MESH': continue
    b=[o.matrix_world@Vector(c) for c in o.bound_box]; x0,x1=min(v.x for v in b),max(v.x for v in b); y0,y1=min(v.y for v in b),max(v.y for v in b); z0,z1=min(v.z for v in b),max(v.z for v in b); cx,cy=(x0+x1)/2,(y0+y1)/2
    if -5.4<cx<1.8 and 5.3<cy<9.4: print('CHAIR',o.name,'c',round(cx,2),round(cy,2),'z',round(z0,2),round(z1,2),'loc',[round(v,2) for v in o.matrix_world.translation],'rot',round(math.degrees(o.matrix_world.to_euler().z)),'tab' if o.get('tablet') else '',[k for k in o.keys()][:4])
for x in(-.3,0,.3):
    r=[]
    for k in range(56,90,1):
        y=k/10; h,l,_,_,ob,_=sc.ray_cast(dg,Vector((x,y,3.4)),Vector((0,0,-1))); r.append(f'{y}:{l.z:.2f}{"" if ob.name=="FLOOR" else "*"}')
    print('CUT',x,' '.join(r))
