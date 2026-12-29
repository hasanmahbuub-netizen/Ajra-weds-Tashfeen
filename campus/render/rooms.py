# the indoor places: which prints hang, and small things that belong to the two of them
import random
from mathutils import Vector
W_=bpy.data.materials.new('blankprint')
def photo(name,c,right,w,h,tilt=0,up=(0,0,1)):
    r=Vector(right).normalized(); u=Vector(up).normalized(); a=math.radians(tilt); R=r*math.cos(a)+u*math.sin(a); U=u*math.cos(a)-r*math.sin(a); c=Vector(c); R*=w/2; U*=h/2
    return quad(name,[tuple(c-R-U),tuple(c+R-U),tuple(c+R+U),tuple(c-R+U)],W_)
def pin(p,n,c=(.7,.03,.03)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.009,segments=14,ring_count=8,location=Vector(p)+Vector(n)*.006); o=bpy.context.object; o.name='PIN'; o.data.materials.append(mat('pin%s'%(c,),c,rough=.3))
def boards():
    """Two notice boards of the group, prints at a size one can really look at."""
    for i in range(1,107):
        o=bpy.data.objects.get(f'PHOTO_{i}')
        if o: o.hide_render=True; o.hide_viewport=True
    R=random.Random(12); n=0
    for y0,y1 in((2.98,9.62),(12.13,18.86)):
        for z,sz in((1.88,1.0),(1.28,1.0)):
            y=y0+(.05 if z>1.5 else .2)
            while True:
                w,h=R.choice(((.70,.525),(.70,.525),(.42,.56),(.62,.465))); g=R.uniform(.05,.12)
                if y+w>y1: break
                n+=1; c=(-1.425+R.uniform(0,.004),y+w/2,z+R.uniform(-.03,.03)); photo(f'PHOTO_H{n}',c,(0,1,0),w,h,R.uniform(-2.6,2.6)); pin((c[0],c[1],c[2]+h/2-.025),(1,0,0),R.choice(((.7,.03,.03),(.9,.5,.02),(.02,.3,.32),(.75,.08,.25)))); y+=w+g
def ball(loc,r=.11,rot=.4):
    """A football: the old black and white one."""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); old=set(bm.verts)
    bmesh.ops.bevel(bm,geom=list(bm.verts),offset=.3334,offset_type='PERCENT',segments=1,affect='VERTICES') if False else None
    ico=[v.co.normalized() for v in bm.verts]; bm.free()
    # colour by the nearest of the twelve corners: black patches with dark seams between the white ones
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=r,location=loc); o=bpy.context.object; o.name='FOOTBALL'; o.rotation_euler=(rot,.3,rot*2)
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); phi=(1+5**.5)/2
    C=[Vector(v).normalized() for v in[(0,s,t*phi) for s in(1,-1) for t in(1,-1)]+[(s,t*phi,0) for s in(1,-1) for t in(1,-1)]+[(t*phi,0,s) for s in(1,-1) for t in(1,-1)]]
    F=[(C[i]+C[j]+C[k]).normalized() for i in range(12) for j in range(i) for k in range(j) if (C[i]-C[j]).length<1.06 and (C[j]-C[k]).length<1.06 and (C[i]-C[k]).length<1.06]
    for i,v in enumerate(o.data.vertices):
        d=v.co.normalized(); q=sorted([(math.acos(max(-1,min(1,d.dot(c)))),0) for c in C]+[(math.acos(max(-1,min(1,d.dot(f))))-.05,1) for f in F]); e=q[1][0]-q[0][0]; k=(.02,.02,.025) if q[0][1]==0 else (.85,.84,.8); s=1 if e>.035 else .25; a.data[i].color=(*[x*s for x in k],1); v.co*=1-.018*max(0,1-e/.05)
    m=mat('football',rough=.45); nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeVertexColor'); t.layer_name='c'; nt.links.new(t.outputs[0],b.inputs['Base Color']); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def cord(name,P,r,m):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; s=cu.splines.new('POLY'); s.points.add(len(P)-1)
    for a,p in zip(s.points,P): a.co=(*p,1)
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); sc.collection.objects.link(o); return o
def classroom():
    doll('SPIDER',(1.46,-.08,.47),.25,scale=1.15); doll('KITTY',(-.75,.0,.47),-.2,scale=1.15); ball((.42,-.62,.11))
def bridge_prints():
    """Prints clipped to two cords along the glass, with small lights."""
    dark=mat('cordm',(.16,.1,.06)); clip=mat('clip',(.62,.4,.2),rough=.7); lamp=mat('fairy',(1,.75,.4),emit=9); R=random.Random(3); n=0
    for s in(-1,1):
        ys=[-7.2+2.05*i+(1.0 if s>0 else 0) for i in range(8)]; x=s*1.24; P=[]
        for a in range(-9*12,9*12+1): y=a/12; P.append((x,y,2.12-.05*abs(math.sin((y+(.0 if s<0 else 1.0))*math.pi/2.05))))
        cord('CORD',P,.004,dark)
        for i,p in enumerate(P[::3]):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.013,segments=10,ring_count=6,location=(p[0],p[1],p[2]-.03)); o=bpy.context.object; o.name='FAIRY'; o.data.materials.append(lamp)
        for y in ys:
            if abs(y)>7.6: continue
            w,h=R.choice(((.48,.64),(.48,.64),(.72,.54))); n+=1; z=2.06; r=(0,1,0) if s<0 else (0,-1,0); photo(f'PHOTO_L{n}',(x,y,z-h/2),r,w,h,R.uniform(-1.5,1.5))
            for d in(-.32,.32): box('CLIP',(x-.008,y+d*w-.007,z-.035),(x+.008,y+d*w+.007,z+.05),clip)
def twilight(low=(1.0,.50,.46),high=(.42,.40,.82),power=1.0):
    """The still minute after the sun has gone: no sun, soft light from all of the sky, rose at the edge and violet above."""
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.hide_render=True; print('sun off',o.name,o.data.energy)
        elif o.type=='LIGHT' and 'GLASS_FILL' in o.name: o.data.color=(.93,.56,.74); o.data.energy*=1.5
        elif o.type=='LIGHT': o.data.energy*=.7; print('lamp',o.name,o.data.type,round(o.data.energy,1),tuple(round(c,2) for c in o.data.color))
    nt=bpy.context.scene.world.node_tree; B=nt.nodes['Background']; x=B.inputs[0].links[0].from_node
    g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Incoming'],s.inputs[0]); m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=-1; nt.links.new(s.outputs[2],m.inputs[0])
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(*[c*power for c in low],1); e[1].position=.55; e[1].color=(*[c*power for c in high],1); nt.links.new(m.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],x.inputs[6])
    for m in bpy.data.materials:   # the tubes on the ceiling are off; the little bulbs stay
        q=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
        for n in (m.node_tree.nodes if m.node_tree else []):
            k={'EMISSION':'Strength','BSDF_PRINCIPLED':'Emission Strength'}.get(n.type)
            if k and n.inputs[k].default_value>0 and not n.inputs[k].links:
                us=[o.name for o in bpy.data.objects if o.type=='MESH' and any(t.material==m for t in o.material_slots)][:4]; print('glow',m.name,round(n.inputs[k].default_value,2),us)
                if any(w in (m.name+' '.join(us)).upper() for w in ('TUBE','CEIL','LINEAR','STRIP','LED')): n.inputs[k].default_value*=.12
    o=bpy.data.objects.get('BRIDGE_REFLECTIONS')
    if o: o.hide_render=True   # the shine on the glass belongs to the low sun
    print('background strength',B.inputs[1].default_value)
