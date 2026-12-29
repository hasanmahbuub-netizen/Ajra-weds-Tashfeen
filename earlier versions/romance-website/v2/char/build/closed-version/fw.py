import re
s=open('/tmp/c/fsee.py').read().replace('_sit_steps','_walk').replace("bpy.ops.mesh.primitive_cube_add();o=bpy.context.object;o.scale=(3,.35,.16);o.location=(0,.22,.16);","").replace('fr1','fr3').replace('fr2','fr4').replace('(0,0,.68)','(0,0,.9)').replace('(1500,560)','(1200,560)').replace("sc.frame_set(60)","sc.frame_set(9)").replace(",62,",",50,")
exec(s)
