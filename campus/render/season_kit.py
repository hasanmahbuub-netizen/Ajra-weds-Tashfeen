# season_kit.py: what the plaza's seasons share. Exec'd from a spec after lighting(); film.py helpers are in scope.
# Everything is made in memory: the set file is never changed.
import bpy, math, random
from mathutils import Vector, Matrix
FLOOR=-.64; UP=Vector((0,0,1)); K_=[0]
def link(o): bpy.context.scene.collection.objects.link(o); return o
def bbox(o):
    q=[o.matrix_world@Vector(v) for v in o.bound_box]; return Vector([min(v[i] for v in q) for i in range(3)]),Vector([max(v[i] for v in q) for i in range(3)])
def gone(test):
    for o in [o for o in bpy.data.objects if test(o)]: bpy.data.objects.remove(o,do_unlink=True)
def clear():
    """No fair: booths, banners, every old picture place, name cards leave the scene in memory."""
    bpy.context.view_layer.update()
    gone(lambda o:o.name.startswith(('BOOTH_','FASCIA_','PHOTO_','XBANNER_STAND','CAM_','NOTE','ID_1','ID_2')))
    r=bpy.data.objects['Ring_paving']; r.data=r.data.copy(); mats=r.data.materials      # the same calm ring as in the fair version (dress.py)
    for i,m in enumerate(mats):
        if m and m.name.startswith('blackmetal'): mats[i]=bpy.data.materials['paver']
        if m and m.name.startswith('ring_dark'): mats[i]=bpy.data.materials['ring_cream']
def coarse():
    """Small lamps get coarse shadows, so the shadow memory is enough and nothing flickers between faces."""
    for l in bpy.data.lights: l.shadow_maximum_resolution=max(l.shadow_maximum_resolution,{'POINT':.05,'SPOT':.03,'SUN':.012}.get(l.type,.01))
def windows(strength,share,c=(1,.62,.28),seed=3):
    """Some rooms still have their light on: chosen by room, not by pane."""
    for n in('pane_blind','pane_dark','pane_sky'):
        m=bpy.data.materials[n]; nt=m.node_tree; b=pbsdf(m); N=nt.nodes.new; L=nt.links.new
        g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=(1/4.6,1/4.6,1/3.6); a.inputs[2].default_value=(.31,.17,.08); L(g.outputs['Position'],a.inputs[0]); f=N('ShaderNodeVectorMath'); f.operation='FLOOR'; L(a.outputs[0],f.inputs[0])
        w=N('ShaderNodeTexWhiteNoise'); w.noise_dimensions='4D'; w.inputs['W'].default_value=seed; L(f.outputs[0],w.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=1-share; r.inputs[2].default_value=1; r.inputs[3].default_value=.45; r.inputs[4].default_value=1; L(w.outputs[0],r.inputs[0])
        on=N('ShaderNodeMath'); on.operation='GREATER_THAN'; on.inputs[1].default_value=1-share; L(w.outputs[0],on.inputs[0]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; L(on.outputs[0],q.inputs[0]); L(r.outputs[0],q.inputs[1]); z=N('ShaderNodeMath'); z.operation='MULTIPLY'; z.inputs[1].default_value=strength; L(q.outputs[0],z.inputs[0]); L(z.outputs[0],b.inputs['Emission Strength'])
        for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
        b.inputs['Emission Color'].default_value=(*c,1)
def pbsdf(m): return next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
def mout(m): return next((x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output),None)
def plain(n,c,rough=.7,emit=0,ec=None,metal=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=pbsdf(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*(ec or c),1); b.inputs['Emission Strength'].default_value=emit
    return m
def cloth(n,c,thin=.45,emit=0,rough=.8):
    """Cloth or leaf that lets light through."""
    m=plain(n,c,rough,emit); nt=m.node_tree; b=pbsdf(m); t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(*c,1); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=thin
    nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],mout(m).inputs[0]); return m
class Pile:
    """Collects simple shapes into one object."""
    def __init__(s,name): s.n=name; s.v=[]; s.f=[]; s.k=[]; s.m=[]; s.sm=[]
    def add(s,v,f,m,smooth=False):
        if m not in s.m: s.m.append(m)
        q=len(s.v); s.v+=[tuple(p) for p in v]; s.f+=[tuple(q+i for i in g) for g in f]; s.k+=[s.m.index(m)]*len(f); s.sm+=[smooth]*len(f)
    def slab(s,c,r,u,n,w,h,d,m):
        """A block: centre, right, up, normal, width, height, depth."""
        c,r,u,n=Vector(c),Vector(r),Vector(u),Vector(n); v=[c+r*w/2*a+u*h/2*b+n*d/2*e for a in(-1,1) for b in(-1,1) for e in(-1,1)]
        s.add(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    def tube(s,P,r,m,n=8,closed=False):
        P=[Vector(p) for p in P]; N=len(P); V=[]; ref=None
        for i,p in enumerate(P):
            a=P[(i+1)%N] if closed or i<N-1 else p; b=P[i-1] if closed or i>0 else p; t=(a-b).normalized()
            if ref is None: ref=t.orthogonal().normalized()
            x=(ref-t*ref.dot(t)).normalized(); ref=x; y=t.cross(x)
            V+=[p+(x*math.cos(2*math.pi*j/n)+y*math.sin(2*math.pi*j/n))*r for j in range(n)]
        F=[(i*n+j,i*n+(j+1)%n,((i+1)%N)*n+(j+1)%n,((i+1)%N)*n+j) for i in range(N if closed else N-1) for j in range(n)]
        if not closed: F+=[tuple(range(n))[::-1],tuple((N-1)*n+j for j in range(n))]
        s.add(V,F,m,True)
    def ball(s,c,r,m,a=8,b=5):
        c=Vector(c); V=[c+Vector((0,0,r))]
        for i in range(1,b):
            t=math.pi*i/b; V+=[c+Vector((math.sin(t)*math.cos(2*math.pi*j/a),math.sin(t)*math.sin(2*math.pi*j/a),math.cos(t)))*r for j in range(a)]
        V.append(c-Vector((0,0,r))); F=[(0,1+j,1+(j+1)%a) for j in range(a)]
        for i in range(b-2): F+=[(1+i*a+j,1+(i+1)*a+j,1+(i+1)*a+(j+1)%a,1+i*a+(j+1)%a) for j in range(a)]
        q=1+(b-2)*a; F+=[(q+j,len(V)-1,q+(j+1)%a) for j in range(a)]; s.add(V,F,m,True)
    def make(s,nodepth=False,shadow=True):
        me=bpy.data.meshes.new(s.n); me.from_pydata(s.v,[],s.f)
        for m in s.m: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.k); me.polygons.foreach_set('use_smooth',s.sm); me.update()
        o=link(bpy.data.objects.new(s.n+('_GLASS' if nodepth else ''),me)); o.hide_viewport=nodepth; o.visible_shadow=shadow   # named GLASS and out of the viewport = both kinds of depth pass look through it
        return o
def yaw(a): return Vector((math.sin(a),math.cos(a),0))          # 0 looks back to the steps (+y)
def photo(c,n,w,h,lean=0):
    """An upright picture place: centre, facing direction. Its left and right are the viewer's."""
    K_[0]+=1; c=Vector(c); n=Vector(n).normalized(); r=UP.cross(n).normalized(); u=n.cross(r); u=(u*math.cos(lean)+r*math.sin(lean)); r=u.cross(n)
    p=[c-r*w/2-u*h/2,c+r*w/2-u*h/2,c+r*w/2+u*h/2,c-r*w/2+u*h/2]
    me=bpy.data.meshes.new('p'); me.from_pydata([tuple(q) for q in p],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=q
    me.materials.append(plain('PHOTO_blank_s',(.86,.86,.86))); o=link(bpy.data.objects.new(f'PHOTO_S{K_[0]}',me)); o['width_m']=w; o['height_m']=h; return o
def notice(P,x,y,a,wood,cork,shapes,roof=True):
    """A wooden notice stand with prints pinned on it; a = where it looks. The board's middle is 1.55 m above the paving."""
    n=yaw(a); r=UP.cross(n); gap=.09; W=sum(w for w,h in shapes)+gap*(len(shapes)+1); H=max(h for w,h in shapes)+.2; c=Vector((x,y,FLOOR+1.55)); top=1.55+H/2+.1
    P.slab(c-n*.03,r,UP,n,W,H,.035,cork)
    for s in(-1,1):
        e=r*s*(W/2+.03); P.slab(c+e,r,UP,n,.06,H+.12,.07,wood); P.slab(Vector((x,y,FLOOR+top/2))+e-n*.035,r,UP,n,.07,top,.05,wood); P.slab(Vector((x,y,FLOOR+.03))+e-n*.03,r,UP,n,.08,.06,.62,wood)
        P.slab(c+UP*s*(H/2+.03),r,UP,n,W+.12,.06,.07,wood)
        if roof: q=(n*s*math.cos(.5)-UP*math.sin(.5)); P.slab(c+UP*(H/2+.2)+q*.13,r,q,q.cross(r),W+.34,.3,.022,wood)
    X=-(sum(w for w,h in shapes)+gap*(len(shapes)-1))/2
    for i,(w,h) in enumerate(shapes): photo(c+r*(X+w/2)+n*.004+UP*((-1)**i*.018),n,w,h,(-1)**i*.012); X+=w+gap
def lampposts(places,src=(-5.5,-26.6)):
    """Copies of the set's own lamp, closer to the lane."""
    for nm in('Lamp_posts','Lamp_posts_members'):
        o=bpy.data.objects[nm]; M=o.matrix_world; me=o.data; V=[M@v.co for v in me.vertices]; use=[p for p in me.polygons if all((V[i].xy-Vector(src)).length<1.6 for i in p.vertices)]
        ids=sorted({i for p in use for i in p.vertices}); d={i:k for k,i in enumerate(ids)}; q=bpy.data.meshes.new(nm+'_near'); q.from_pydata([tuple(V[i]-Vector((*src,0))) for i in ids],[],[tuple(d[i] for i in p.vertices) for p in use])
        for m in me.materials: q.materials.append(m)
        for a,b in zip(q.polygons,use): a.material_index=b.material_index; a.use_smooth=b.use_smooth
        for uv in list(me.uv_layers)[:1]:
            l=q.uv_layers.new(name=uv.name)
            for a,b in zip(q.polygons,use):
                for i,j in zip(a.loop_indices,b.loop_indices): l.data[i].uv=uv.data[j].uv
        for x,y in places: c=link(bpy.data.objects.new(nm+'_near',q)); c.location=(x,y,0)
def benches(L):
    b=bpy.data.objects['BENCH.001']; lo,hi=bbox(b); c=(lo+hi)/2; M=b.matrix_world.copy()
    for x,y,rz in L: o=link(b.copy()); o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z')@Matrix.Translation((-c.x,-c.y,0))@M
def point(p,e,c=(1,.72,.42),r=.05,shadow=True,res=.05):
    l=bpy.data.lights.new('pt','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; l.use_shadow=shadow; l.shadow_maximum_resolution=res; o=link(bpy.data.objects.new('pt',l)); o.location=p; return o
def lampon(e,c=(1,.72,.42),power=0,places=()):
    b=pbsdf(bpy.data.materials['lampglow']); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    for x,y in places: point((x,y,3.72),power,c,.16)
def glow(pts,r,c,k,p=3.0,name='GLOW'):
    """Soft halo round each lamp, right from any side: a ball that is brightest where you look through its middle."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; m.surface_render_method='BLENDED'; m.use_backface_culling=True
    g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(g.outputs['Normal'],d.inputs[0]); L(g.outputs['Incoming'],d.inputs[1])
    a=N('ShaderNodeMath'); a.operation='ABSOLUTE'; L(d.outputs['Value'],a.inputs[0]); q=N('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=p; L(a.outputs[0],q.inputs[0]); s=N('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=k; L(q.outputs[0],s.inputs[0])
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); L(s.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeAddShader'); L(e.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0])
    P=Pile(name)
    for v in pts: P.ball(v,r,m,16,10)
    return P.make(nodepth=True,shadow=False)
# ---------- air
def towards(nt,vec,S,c0,c1,sharp):
    """Colour of the air: c0 everywhere, turning to c1 towards the sun."""
    N=nt.nodes.new; L=nt.links.new; d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(vec,d.inputs[0]); d.inputs[1].default_value=Vector(S).normalized()
    m=N('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=.5; m.inputs[2].default_value=.5; L(d.outputs['Value'],m.inputs[0]); p=N('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=sharp; L(m.outputs[0],p.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(p.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*c0,1); x.inputs[7].default_value=(*c1,1); return x.outputs[2]
def mist(c0,c1,S,dens,most=.9,start=2,high=14,sharp=6,skyto=.35,halo=0):
    """Air with depth, drawn in every material by distance, so the six faces meet without a seam and there is no grain."""
    g=bpy.data.node_groups.new('AIR','ShaderNodeTree'); I=g.interface; I.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); I.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=g.nodes.new; L=g.links.new; gi,go=N('NodeGroupInput'),N('NodeGroupOutput')
    def M(op,a,b=None,c=None):
        n=N('ShaderNodeMath'); n.operation=op
        for k,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L(v,n.inputs[k])
        return n.outputs[0]
    cd=N('ShaderNodeCameraData'); geo=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sp.inputs[0])
    low=M('EXPONENT',M('DIVIDE',M('MULTIPLY',M('MAXIMUM',M('ADD',sp.outputs[2],.6),0),-1),high)); hh=M('MULTIPLY_ADD',low,.75,.25)
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.07; nz.inputs['Detail'].default_value=1.5; L(geo.outputs['Position'],nz.inputs['Vector']); dr=M('MULTIPLY_ADD',nz.outputs[0],1.0,.5)
    dist=M('MAXIMUM',M('SUBTRACT',cd.outputs['View Distance'],start),0); f=M('SUBTRACT',1,M('EXPONENT',M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',dist,hh),dr),-dens)))
    lp=N('ShaderNodeLightPath'); f=M('MULTIPLY',M('MULTIPLY',f,most),lp.outputs['Is Camera Ray'])
    v=N('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs['Scale'].default_value=-1; L(geo.outputs['Incoming'],v.inputs[0])
    e=N('ShaderNodeEmission'); L(towards(g,v.outputs[0],S,c0,c1,sharp),e.inputs[0]); x=N('ShaderNodeMixShader'); L(f,x.inputs[0]); L(gi.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],go.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree or not m.users or m.name.startswith(('GLOW','bulb','spark','PHOTO')): continue
        o=mout(m); b=pbsdf(m); nt=m.node_tree
        if not o or not o.inputs[0].is_linked: continue
        if m.name!='bridgeglass' and any(n.type=='BSDF_TRANSPARENT' for n in nt.nodes):   # glass: only the solid part takes the air
            if not b or not b.outputs[0].is_linked: continue
            s=b.outputs[0]; T=[l.to_socket for l in s.links]
        else: s=o.inputs[0].links[0].from_socket; T=[o.inputs[0]]
        k=nt.nodes.new('ShaderNodeGroup'); k.node_tree=g; nt.links.new(s,k.inputs[0])
        for t in T: nt.links.new(k.outputs[0],t)
    # and the same air low in the sky
    nt=bpy.context.scene.world.node_tree; N=nt.nodes.new; L=nt.links.new; B=next(n for n in nt.nodes if n.type=='BACKGROUND'); old=B.inputs[0].links[0].from_socket; k=1/max(B.inputs[1].default_value,1e-4)
    tc=N('ShaderNodeTexCoord'); air=towards(nt,tc.outputs['Generated'],S,tuple(q*k for q in c0),tuple(q*k for q in c1),sharp)
    sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'
    for i,q in enumerate((-.02,skyto,most,0)): r.inputs[i+1].default_value=q
    L(sp.outputs[2],r.inputs[0]); lp=N('ShaderNodeLightPath'); f=N('ShaderNodeMath'); f.operation='MULTIPLY'; L(r.outputs[0],f.inputs[0]); L(lp.outputs['Is Camera Ray'],f.inputs[1])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(f.outputs[0],x.inputs[0]); L(old,x.inputs[6]); L(air,x.inputs[7]); L(x.outputs[2],B.inputs[0])
    if halo:   # the sky brightens round the sun
        c=towards(nt,tc.outputs['Generated'],S,(0,0,0),tuple(q*k*halo for q in c1),70); a=N('ShaderNodeMix'); a.data_type='RGBA'; a.blend_type='ADD'; L(lp.outputs['Is Camera Ray'],a.inputs[0]); L(x.outputs[2],a.inputs[6]); L(c,a.inputs[7]); L(a.outputs[2],B.inputs[0])
def dapple(spots,S):
    """Leaf shadows on the lane from a tree that is never seen: its crown stands between the sun and each spot."""
    T=[o for o in bpy.data.objects if o.name.startswith('HERO_TREE')]; S=Vector(S)
    for i,(x,y,t) in enumerate(spots):
        o=T[i%len(T)]; lo,hi=bbox(o); c=o.copy(); link(c); c.matrix_world=Matrix.Translation(Vector((x,y,FLOOR))+S*t-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z+(hi.z-lo.z)*.68)))@o.matrix_world; c.name='SHADE_TREE_GLASS'; c.visible_camera=False; c.visible_glossy=False; c.hide_viewport=True
def tint_sky(sat=1,val=1,c=None,hue=.5):
    """Repaint the sky the camera sees, keeping its brush strokes."""
    nt=bpy.context.scene.world.node_tree; g=[n for n in nt.nodes if n.type=='VECT_MATH' and n.operation=='SCALE'][-1]; T=[l.to_socket for l in g.outputs[0].links]
    h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=hue; h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; nt.links.new(g.outputs[0],h.inputs['Color'])
    x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1 if c else 0; x.inputs[7].default_value=(*(c or (1,1,1)),1); nt.links.new(h.outputs[0],x.inputs[6])
    for t in T: nt.links.new(x.outputs[2],t)
def sunto(d,e,c,ang):
    o=bpy.data.objects['SUN_MORNING']; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).normalized().to_track_quat('-Z','Y'); o.data.energy=e; o.data.color=c; o.data.angle=math.radians(ang); return o
def litter(R,areas,mats,name='LEAVES'):
    """Fallen leaves: areas = (x0,x1,y0,y1,count,z)."""
    P=Pile(name)
    for x0,x1,y0,y1,n,z in areas:
        for _ in range(n):
            x,y=R.uniform(x0,x1),R.uniform(y0,y1)
            if abs(x)<1.25: continue
            a=R.uniform(0,6.28); L_=R.uniform(.035,.08); w=L_*R.uniform(.3,.45); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); c=Vector((x,y,z+.012)); l=R.uniform(.006,.03)
            P.add([c-d*L_,c-d*L_*.3+s*w+UP*l,c+d*L_*.45+s*w*.8+UP*l,c+d*L_+UP*l*.8,c+d*L_*.45-s*w*.8+UP*l*.7,c-d*L_*.3-s*w+UP*l],[(0,5,4,3),(0,3,2,1)],R.choice(mats))
    return P.make(nodepth=True)
def bicycle(x,y,a,c=(.02,.10,.16),lean=.12):
    P=Pile('BICYCLE'); fr=plain('bikeframe',c,.3); blk=plain('bikeblack',(.015,.015,.015),.5); ch=plain('bikechrome',(.6,.6,.6),.22,metal=1); sad=plain('saddle',(.16,.06,.02),.6); bas=plain('basket',(.42,.24,.09),.8)
    r=.335; V=lambda x,y,z:Vector((x,y,z)); A,B=V(-.52,0,r),V(.53,0,r); cr=V(-.08,0,.29); st=V(-.24,0,.82); hd=V(.36,0,.86); hb=V(.4,0,.66); X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
    arc=lambda c0,q,n,a0,da,yy=0:[c0+V(math.cos(a0+t*da)*q,yy,math.sin(a0+t*da)*q) for t in range(n)]
    for c0 in(A,B):
        P.tube(arc(c0,r-.018,36,0,math.pi/18),.018,blk,8,True); P.tube(arc(c0,r-.045,36,0,math.pi/18),.009,ch,6,True); P.tube([c0-Y*.05,c0+Y*.05],.02,ch); P.tube(arc(c0,r+.03,20,.3,.12),.014,fr,6)
        for t in range(18): q=t*math.pi/9; P.tube([c0+Y*.02*(-1)**t,c0+V(math.cos(q),0,math.sin(q))*(r-.045)],.0016,ch,4)
    for p,q,w in((cr,st,.016),(cr,hb,.018),(st+(cr-st)*.1,hd,.015),(hd,hb,.018),(A,cr,.011),(A,st+(cr-st)*.12,.01),(hb,B,.013)): P.tube([p,q],w,fr)
    P.tube([st,st+V(-.03,0,.12)],.012,ch); P.slab(st+V(-.05,0,.15),X,Y,Z,.25,.14,.05,sad); h=hd+V(-.03,0,.14); P.tube([hd,h],.011,ch)
    P.tube([h+V(*q) for q in((-.2,-.27,-.02),(-.06,-.25,0),(.02,-.1,0),(.02,.1,0),(-.06,.25,0),(-.2,.27,-.02))],.011,ch); P.tube(arc(cr,.09,20,0,math.pi/10,.045),.006,ch,6,True)
    for s in(-1,1): P.tube([h+V(-.2,s*.27,-.02),h+V(-.09,s*.255,-.005)],.017,blk); e=cr+V(.12*s,.07*s,-.12*s); P.tube([cr+Y*.06*s,e],.008,ch); P.slab(e+Y*.05*s,X,Y,Z,.09,.09,.02,blk)
    c1=hd+V(.2,0,.03)
    for k in range(5): w=.13+.012*k; P.tube([c1+V(sx*w*.8,sy*w,-.12+.055*k) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],.006,bas,5,True)
    for sx,sy in((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)): P.tube([c1+V(sx*.104,sy*.13,-.12),c1+V(sx*.142,sy*.178,.1)],.005,bas,5)
    P.slab(c1-Z*.12,X,Y,Z,.21,.26,.008,bas); P.tube([A+V(.02,.05,0),A+V(-.05,.2,-r+.01)],.008,ch)
    o=P.make(); o.matrix_world=Matrix.Translation((x,y,FLOOR))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-lean,4,'X'); return o
def umbrella(x,y,a,c,tilt=1.12,R_=.56,z=None,trim=None):
    """An open umbrella set down on its rim and handle."""
    P=Pile('UMBRELLA'); m=cloth('umbrella',c,.4,rough=.28); m2=cloth('umbrella2',trim,.4,rough=.28) if trim else m; st=plain('umbrod',(.5,.5,.5),.25,metal=1); hn=plain('umbhandle',(.18,.07,.02),.4)
    n,rg,M=8,7,32; V=[Vector((0,0,.30))]
    for i in range(1,rg+1):
        t=i/rg
        for j in range(M): q=2*math.pi*j/M; k=abs(math.sin(q*n/2)); rr=R_*t*(1-.09*k*t); V.append(Vector((math.cos(q)*rr,math.sin(q)*rr,.30-.30*t**2.1+.035*k*t*t)))
    F=[((0,1+j,1+(j+1)%M),j//4%2) for j in range(M)]+[((1+i*M+j,1+(i+1)*M+j,1+(i+1)*M+(j+1)%M,1+i*M+(j+1)%M),j//4%2) for i in range(rg-1) for j in range(M)]
    for k,mm in((0,m),(1,m2)): P.add(V,[f for f,e in F if e==k],mm,True)
    P.tube([(0,0,.36),(0,0,-.42)],.006,st); P.tube([(0,0,-.42),(0,0,-.52),(.015,0,-.56),(.045,0,-.575),(.075,0,-.56),(.085,0,-.52)],.012,hn)
    for j in range(n):
        q=2*math.pi*j/n; d=Vector((math.cos(q),math.sin(q),0)); P.tube([Vector((0,0,.285))]+[d*R_*t+UP*(.285-.30*t**2.1) for t in(.3,.6,.85,1)],.0028,st,4); P.tube([Vector((0,0,.06)),d*R_*.5+UP*.21],.0025,st,4)
    T=Matrix.Rotation(a,4,'Z')@Matrix.Rotation(tilt,4,'Y'); lo=min((T@Vector(v)).z for v in P.v); o=P.make(); o.matrix_world=Matrix.Translation((x,y,(FLOOR if z is None else z)-lo+.003))@T; return o
LAMPS=((-4.7,-8.2),(4.7,-14.6),(-4.7,-20.4),(4.7,-27.4))      # the same lamps and benches in every season
BENCHES=((-3.5,-10.6,0),(3.5,-5.6,0),(3.5,-18.0,0),(-3.5,-24.2,0),(3.5,-23.6,0))
