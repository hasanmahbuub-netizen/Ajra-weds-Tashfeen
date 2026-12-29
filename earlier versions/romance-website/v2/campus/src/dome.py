from lib import *
def dome(center,r,zen,hor,k,flr=False):
  """a glowing sky shell that exists only while the light volume bakes (the bake misses the open sky otherwise)"""
  m=new('BAKE_SKY');g=G(m.node_tree);z=g.m('ABSOLUTE',g.n('SeparateXYZ',{0:g.n('NewGeometry').outputs['Normal']}).outputs[2]);e=g.n('Emission',{'Color':g.mix(g.sm(z,0,.75),hx(hor),hx(zen)),'Strength':k});g.out(e)
  me=bpy.data.meshes.new('BAKE_SKY');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=24,radius=r);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.05*r],context='VERTS');bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.materials.append(m)
  o=bpy.data.objects.new('BAKE_SKY',me);bpy.context.scene.collection.objects.link(o);o.location=center;return o
