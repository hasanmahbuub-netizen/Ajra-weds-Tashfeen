# colour for the plaza: painted tent roofs and strings of paper flags over the lane (film helpers in scope)
import random
from mathutils import Vector
def bb(o):
    q=[o.matrix_world@Vector(v) for v in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
def flat(n,c,rough=.75):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    try: b.inputs['Transmission Weight'].default_value=0
    except Exception: pass
    return m
RED,GOLD,PINK,TEAL,ORANGE,CREAM=(.50,.018,.03),(.86,.40,.02),(.74,.06,.22),(.01,.23,.20),(.83,.16,.015),(.9,.78,.55)
def dress():
    bpy.context.view_layer.update(); B=[bpy.data.objects[f'BOOTH_{k}'] for k in range(1,10) if f'BOOTH_{k}' in bpy.data.objects]
    for k,o in enumerate(B):
        o.data=o.data.copy(); c=(GOLD,RED,TEAL,PINK,ORANGE)[k%5]; m=flat(f'roof{k}',c)
        for s in o.material_slots:
            if s.material and s.material.name.split('.')[0]=='tent': s.link='OBJECT'; s.material=m
        lo,hi=bb(o); print('BOOTH',o.name,[round(x,2) for x in lo+hi],flush=True)
    r=bpy.data.objects.get('Ring_paving')
    if r:
        r.data=r.data.copy(); L=[m.name if m else '' for m in r.data.materials]; soft=bpy.data.materials.get('ring_cream'); pav=bpy.data.materials.get('paver')
        for i,n in enumerate(L):
            if n.startswith('blackmetal'): r.data.materials[i]=pav
            if n.startswith('ring_dark'): r.data.materials[i]=soft
def flags(ys,x=4.6,z=4.15,sag=.95,seed=4):
    R=random.Random(seed); M=[flat('flag'+str(i),c) for i,c in enumerate((RED,GOLD,PINK,TEAL,ORANGE,CREAM))]
    for m in M:
        nt=m.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
        t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=b.inputs['Base Color'].default_value; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.5; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    V=[];F=[];K=[]; cord=flat('cord',(.75,.65,.5))
    for j,y in enumerate(ys):
        n=34; skew=R.uniform(-.9,.9); zz=z+R.uniform(-.12,.2); sg=sag*R.uniform(.8,1.15)
        P=[Vector((-x+2*x*i/n,y+skew*(i/n-.5)*2,zz-sg*(1-(2*i/n-1)**2))) for i in range(n+1)]
        cu=bpy.data.curves.new('cord','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.006; s=cu.splines.new('POLY'); s.points.add(n)
        for a,p in zip(s.points,P): a.co=(*p,1)
        o=bpy.data.objects.new('CORD',cu); cu.materials.append(cord); sc.collection.objects.link(o)
        for i in range(n):
            a,b=P[i].lerp(P[i+1],.06),P[i].lerp(P[i+1],.94); h=.27; d=Vector((0,R.uniform(-.09,.09),-h)); q=len(V)
            # cut-paper flags, swallow-tailed
            V+= [a,b,b+d,(a+b)/2+d*.68,a+d]; F.append((q,q+3,q+4)); F.append((q,q+1,q+3)); F.append((q+1,q+2,q+3)); K+=[(i+j*2)%6]*3
    me=bpy.data.meshes.new('FLAGS'); me.from_pydata([tuple(v) for v in V],[],F)
    for m in M: me.materials.append(m)
    for p,k in zip(me.polygons,K): p.material_index=k
    sc.collection.objects.link(bpy.data.objects.new('FLAGS',me))
