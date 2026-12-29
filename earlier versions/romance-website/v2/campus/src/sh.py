import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU-campus-scene.blend')
import numpy as np
for n in ['Foliage_leaf','Foliage_soft','Foliage_shrub','Foliage_feather','Foliage_boug','Bridge_shell','Bridge_deck','Bridge_glass']:
  o=bpy.data.objects[n];m=o.data;N=len(m.vertices);p=list(range(N))
  def f(a):
    while p[a]!=a:p[a]=p[p[a]];a=p[a]
    return a
  for e in m.edges:a,b=map(f,e.vertices);p[a]=b
  from collections import Counter
  c=Counter(f(i) for i in range(N));print(n,len(m.polygons),'islands',len(c),Counter(c.values()).most_common(3),[len(m.polygons)])
