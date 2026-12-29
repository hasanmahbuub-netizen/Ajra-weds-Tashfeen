import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSUweb.blend')
mats=[];names=[];T=[];N=[];M=[];O=[]
idx={}
for m in bpy.data.materials:
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  em=b.inputs['Emission Strength'].default_value;ec=b.inputs['Emission Color'].default_value
  idx[m.name]=len(mats);mats.append([*b.inputs['Base Color'].default_value[:3],*(em*ec[i] for i in range(3)),b.inputs['Roughness'].default_value]);names.append(m.name)
on=[]
for o in bpy.context.scene.objects:
  if o.type!='MESH' or not len(o.data.polygons): continue
  me=o.data;W=np.array(o.matrix_world);n=len(me.vertices);c=np.empty(n*3,np.float32);me.vertices.foreach_get('co',c);c=c.reshape(-1,3)@W[:3,:3].T+W[:3,3]
  me.calc_loop_triangles();k=len(me.loop_triangles);v=np.empty(k*3,np.int32);me.loop_triangles.foreach_get('vertices',v);l=np.empty(k*3,np.int32);me.loop_triangles.foreach_get('loops',l)
  mi=np.empty(k,np.int32);me.loop_triangles.foreach_get('material_index',mi)
  cn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',cn);R=np.linalg.inv(W[:3,:3])
  nn=cn.reshape(-1,3)[l]@R;nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
  T.append(c[v].reshape(-1,3,3));N.append(nn.reshape(-1,3,3));M.append(np.array([idx[x.name] for x in me.materials])[mi]);O.append(np.full(k,len(on)));on.append(o.name)
np.savez('/tmp/w/tri.npz',T=np.concatenate(T).astype(np.float32),N=np.concatenate(N).astype(np.float32),M=np.concatenate(M),O=np.concatenate(O),mats=np.array(mats,np.float32),names=np.array(names),on=np.array(on))
print('tris',sum(map(len,T)))
