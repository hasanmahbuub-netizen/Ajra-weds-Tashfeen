import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/root/b/NSU-campus-scene.blend');d=bpy.context.evaluated_depsgraph_get();S=bpy.context.scene
def r(p,v):
  h=S.ray_cast(d,Vector((p[0],-p[2],p[1])),Vector((v[0],-v[2],v[1])));return (round(h[1][0],2),round(h[1][2],2),round(-h[1][1],2),h[4].name) if h[0] else None
for y in(6.2,7,8,9,10,11):print(y,[(x,(r((x,y,0),(0,0,-1)) or [0]*4)[2],(r((x,y,0),(0,0,1)) or [0]*4)[2]) for x in(-22,-18,-14,-10,-6,-2,2,6,10)])
for z in(-14,-12,-10,-8,-4,0,4,8,12,14):print('col',z,r((-134,4,z),(1,0,0)),r((-134,.9,z),(1,0,0)))
print('br',[r((18.7,12.7,0),(0,0,s)) for s in(1,-1)]);print('sign',r((-134,20,0),(1,0,0)))
for q in((37,2.2,1.5),(45,2,-3),(-134,1.8,8),(0,6.4,0),(70,60,50)):print(q,[r(q,v) for v in((0,-1,0),(1,0,0),(0,0,-1))])
