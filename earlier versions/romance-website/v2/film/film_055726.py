# One film, eight shots. blender -b --python film.py -- <shot> [--size WxH] [--step n] [--frames a,b,c] [--samples n] [--out dir]
import bpy,sys,os,math,json,random
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; HERE=os.path.dirname(os.path.abspath(__file__))
def opt(k,d): return A[A.index(k)+1] if k in A else d
SHOT=A[0]; W,H=map(int,opt('--size','1600x900').split('x')); TALL=H>W
OUT=opt('--out',HERE+'/out'); STEP=int(opt('--step','1')); SAMPLES=int(opt('--samples','24'))
TEX=HERE+'/tex/'; SETS=HERE+'/sets/'
RANGE=dict(steps=(1,200),class_a=(201,390),wall=(391,440),class_b=(441,620),corridor=(621,750),bridge=(751,940),aerial=(941,1080),dusk=(1081,1320))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection; random.seed(4)
def mat(name,c=(.5,.5,.5),img=None,emit=0,rough=.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True)
        m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
        if emit: m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color'])
    elif emit: b.inputs['Emission Color'].default_value=(*c,1)
    b.inputs['Emission Strength'].default_value=emit; return m
def box(n,lo,hi,m,c=None):
    v=[(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new(n,me); (c or col).objects.link(o); return o
def quad(n,p,m,uv=((0,0),(1,0),(1,1),(0,1))):
    me=bpy.data.meshes.new(n); me.from_pydata(p,[],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,q in enumerate(uv): u.data[i].uv=q
    me.materials.append(m); o=bpy.data.objects.new(n,me); col.objects.link(o); return o
def area(p,to,size,e,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); o.location=p
    o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler(); col.objects.link(o); return o
# ---------- the camera: a smooth curve through keys (frame, position, look at, lens); tall screens may use their own keys
def hermite(K,f,i):
    n=len(K); f=max(f,K[0][0])
    j=max(0,min(n-2,next((q for q in range(n-1) if f<=K[q+1][0]),n-2))); a,b=K[j],K[j+1]; h=b[0]-a[0]; u=(f-a[0])/h
    def val(k): v=K[k][i]; return Vector(v) if hasattr(v,'__len__') else v
    def tan(k):
        if k in(0,n-1): 
            q=(0,1) if k==0 else (n-2,n-1); return (val(q[1])-val(q[0]))*(1/(K[q[1]][0]-K[q[0]][0]))
        return (val(k+1)-val(k-1))*(1/(K[k+1][0]-K[k-1][0]))
    return val(j)*(2*u**3-3*u*u+1)+tan(j)*h*(u**3-2*u*u+u)+val(j+1)*(3*u*u-2*u**3)+tan(j+1)*h*(u**3-u*u)
def camera(K,fstop=None,focus=None):
    d=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',d); col.objects.link(o); sc.camera=o; d.sensor_fit='VERTICAL'; d.sensor_height=20.25; d.clip_start=.03; d.clip_end=1500
    o.rotation_mode='QUATERNION'; q0=None; a,b=RANGE[SHOT]
    for f in range(a-12,b+1):   # twelve frames early, for the dissolve from the shot before
        p=hermite(K,f,1); l=hermite(K,f,2); s=f/24
        p=p+Vector((math.sin(s*1.1)*.006,math.sin(s*.83+1)*.006,math.sin(s*1.37+2)*.008))
        q=(l-p).to_track_quat('-Z','Y')
        if q0 and q0.dot(q)<0: q.negate()
        q0=q; o.location=p; o.rotation_quaternion=q; d.lens=hermite(K,f,3)
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); d.keyframe_insert('lens',frame=f)
        if fstop:
            d.dof.focus_distance=(Vector(focus(f) if callable(focus) else focus)-p).length; d.dof.keyframe_insert('focus_distance',frame=f)
    if fstop: d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    return o
# ---------- sets and people, or grey stand-ins while they are being built
def bring(name,only=None):
    sc.world=None
    p=SETS+name+'.blend'
    if not os.path.exists(p): return False
    with bpy.data.libraries.load(p,link=False) as (s,t): t.collections=[c for c in s.collections if not only or c in only]; t.worlds=s.worlds
    kids={k for c in t.collections if c for k in c.children}
    for c in t.collections:
        if c and c not in kids: col.children.link(c)
    if t.worlds and t.worlds[0]: sc.world=t.worlds[0]
    return True
PEOPLE=opt('--people',SETS+'couple.blend')   # another cast: a couple.blend with its friends.blend beside it
def person(who,act,loc,rz=0,at=0,evening=False):
    root=bpy.data.objects.new(who+'_at',None); col.objects.link(root); root.location=loc; root.rotation_euler=(0,0,rz)
    if '--empty' in A: return root,None   # the place without anybody
    P=os.path.join(os.path.dirname(PEOPLE),'friends.blend') if who[0]=='F' else PEOPLE
    if os.path.exists(P):
        with bpy.data.libraries.load(P) as (s,t):
            t.collections=[c for c in s.collections if c==who]; t.actions=[a for a in s.actions if a==who+'_'+act]
        if t.collections:
            c=t.collections[0]; col.children.link(c); rig=next(o for o in c.all_objects if o.type=='ARMATURE')
            for o in c.all_objects:
                if o.parent is None: o.parent=root
            for k in c.children_recursive:
                if k.name.startswith(who+'_DAY'): k.hide_render=evening
                if k.name.startswith(who+'_EVENING'): k.hide_render=not evening
            for o in [o for o in c.all_objects if '_PEN' in o.name]+[k for k in c.children_recursive if '_PEN' in k.name]: o.hide_render=o.hide_viewport='write' not in act
            if t.actions: strip(rig,t.actions[0],RANGE[SHOT][0]-200+at)
            return root,rig
    k={'AJRA':(.12,.25,.75),'TASHFEEN':(.85,.85,.82)}.get(who,(random.random()*.6+.2,)*3); m=mat(who,k); sk=mat('skin',(.55,.33,.22)); h=1.6 if who=='AJRA' else 1.78
    if 'sit' in act:
        y=.45 if 'chair' in act else .32; pts=[((-.2,.0,0),(.2,.45,y)),((-.21,.1,y),(.21,.4,y+.62)),]; head=y+.8; hy=.22
    else: pts=[((-.16,-.1,0),(.16,.1,h*.5)),((-.21,-.12,h*.5),(.21,.12,h*.84))]; head=h*.92; hy=0
    for lo,hi in pts: o=box('b',lo,hi,m); o.parent=root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15,location=(0,hy,head)); o=bpy.context.object; o.data.materials.append(sk); o.parent=root
    return root,None
def doll(which,loc,rz=0,parent=None,scale=1):
    if not os.path.exists(PEOPLE): return
    with bpy.data.libraries.load(PEOPLE) as (s,t): t.collections=[c for c in s.collections if c=='DOLL_'+which]
    if not t.collections: return
    r=bpy.data.objects.new('doll_at',None); col.objects.link(r); r.location=loc; r.rotation_euler=(0,0,rz); r.scale=(scale,)*3
    if parent: r.parent=parent
    c=t.collections[0]; col.children.link(c)
    for o in c.all_objects:
        if o.parent is None: o.parent=r
    return r
def strip(rig,a,start,repeat=40,until=None,blend=0):
    ad=rig.animation_data_create(); ad.action=None; tr=ad.nla_tracks.new(); q=tr.strips.new(a.name,int(start),a); q.action_slot=a.slots[0]; q.extrapolation='HOLD_FORWARD' if ad.nla_tracks[0]!=tr else 'HOLD'
    q.repeat=repeat; q.blend_in=blend; return q
def then(rig,who,act,start,repeat=1,blend=10,speed=1):   # another action laid over the first
    with bpy.data.libraries.load(PEOPLE) as (s,t): t.actions=[a for a in s.actions if a==who+'_'+act]
    q=strip(rig,t.actions[0],start,repeat,blend=blend); q.scale=1/speed; return q
def fit(o,im,w=None,h=None):   # crop the picture to the print, never stretch it
    w=w or o.get('width_m') or max(o.dimensions.x,o.dimensions.y); h=h or o.get('height_m') or o.dimensions.z; A=w/h; B=im.size[0]/im.size[1]; sx,sy=(A/B,1) if A<B else (1,B/A)
    for d in o.data.uv_layers.active.data: d.uv=((d.uv[0]-.5)*sx+.5,(d.uv[1]-.5)*sy+(.5 if sy==1 else 1-sy/2-(1-sy)*.4))
def plate(name,cam_pos,look,lens,dist,wide=3.0,until=None,gain=1,since=None):   # a picture of the next place, standing exactly where the camera expects it
    asp=16/9 if name=='b' else W/H; p=TEX+f"plate_{name}{'_t' if TALL and name!='b' else ''}.jpg"
    if not os.path.exists(p): print('NO PLATE',p); return
    P=Vector(cam_pos); d=(Vector(look)-P).normalized(); q=d.to_track_quat('-Z','Y'); h=dist*20.25/lens/2*wide; w=h*asp; C=P+d*dist
    m=bpy.data.materials.new('plate'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); t.image.colorspace_settings.name='AgX Base sRGB'; e.inputs[1].default_value=gain; nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o_.inputs[0])
    o=quad('PLATE',[C+q@Vector((x*w,y*h,0)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],m); o.visible_shadow=False; o.visible_diffuse=False
    if until: hide(o,until)
    if since: hide(o,since,False)
    return o
def hide(o,f,on=True):
    o.hide_render=not on; o.keyframe_insert('hide_render',frame=f-1); o.hide_render=on; o.keyframe_insert('hide_render',frame=f)
def photos(files,slot=None,emit=0):
    P=sorted([o for o in bpy.data.objects if o.name.startswith('PHOTO_')],key=lambda o:o.name)
    for i,o in enumerate(P):
        f=slot(o,i) if slot else files[i%len(files)]
        if f: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat('ph',img=TEX+f,rough=.45,emit=emit)); fit(o,bpy.data.images[f])
    return P
PR=json.load(open(TEX+'prints.json')); PRINTS=[f'print_{int(k):03d}.jpg' for k,v in PR.items() if v['group'] in 'BC']
def move(o,K):
    for f,p in K: o.location=p; o.keyframe_insert('location',frame=f)
    for fc in curves(o): 
        for k in fc.keyframe_points: k.interpolation='LINEAR' if len(K)==2 else 'BEZIER'
def curves(o):
    a=o.animation_data.action
    return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
grey=lambda v:mat('g',(v,v*.93,v*.84))
def sun(e,a=2,c=(1,.86,.7),rot=(50,0,-40)):
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=math.radians(a); l.color=c; o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(x) for x in rot]; col.objects.link(o); return o
def world(c,s=1):
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1); w.node_tree.nodes['Background'].inputs[1].default_value=s; sc.world=w
def sky(a,b=None,f0=0,f1=1,s=1,rot=0,bg=None):
    # the painted sky: one picture, or one turning into another; bg = strength the camera sees
    w=bpy.data.worlds.new('sky'); w.use_nodes=True; nt=w.node_tree; B=nt.nodes['Background']; co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot
    nt.links.new(co.outputs['Generated'],mp.inputs[0]); mp.inputs['Rotation'].keyframe_insert('default_value',frame=RANGE[SHOT][0]); mp.inputs['Rotation'].default_value[2]=rot+.12; mp.inputs['Rotation'].keyframe_insert('default_value',frame=RANGE[SHOT][1])
    T=[]
    for n in (a,b):
        if n: t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(TEX+f'env_{n}.jpg'); nt.links.new(mp.outputs[0],t.inputs[0]); T.append(t.outputs[0])
    if b:
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(T[0],x.inputs[6]); nt.links.new(T[1],x.inputs[7]); T=[x.outputs[2]]
        for f,v in((f0,0),(f1,1)): x.inputs[0].default_value=v; x.inputs[0].keyframe_insert('default_value',frame=f)
    nt.links.new(T[0],B.inputs[0]); B.inputs[1].default_value=s
    if bg is not None:
        c=nt.nodes.new('ShaderNodeBackground'); c.inputs[1].default_value=bg; nt.links.new(T[0],c.inputs[0]); l=nt.nodes.new('ShaderNodeLightPath'); m=nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(l.outputs['Is Camera Ray'],m.inputs[0]); nt.links.new(B.outputs[0],m.inputs[1]); nt.links.new(c.outputs[0],m.inputs[2]); nt.links.new(m.outputs[0],nt.nodes['World Output'].inputs[0])
    sc.world=w; return w
def bulb(p,r=.05,e=14):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=32,ring_count=16); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('bulb',(1,.72,.38),emit=e)); return o
def lighting(on,off,wn=None,paint=None,ex=0,lit=0):
    for c in bpy.data.collections:
        if c.name.startswith(off): c.hide_render=True
        if c.name.startswith(on): c.hide_render=False
    w=bpy.data.worlds.get(wn or '')
    if w:
        sc.world=w
        for m in bpy.data.materials:
            if m.node_tree and 'LIT' in m.node_tree.nodes: m.node_tree.nodes['LIT'].outputs[0].default_value=lit
        if paint:
            nt=w.node_tree; B=nt.nodes['Background']; old=B.inputs[0].links[0].from_socket; lp=nt.nodes['Light Path']
            mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=paint[2]; mp.inputs['Location'].default_value[2]={'dawn':.42,'night':.35}.get(paint[0],0) if len(paint)<4 else 0; nt.links.new(nt.nodes['Texture Coordinate'].outputs['Generated'],mp.inputs[0])
            def mth(op,a,b,c=None):
                n=nt.nodes.new('ShaderNodeMath'); n.operation=op
                for k,v in enumerate((a,b,c)):
                    if v is None: continue
                    if isinstance(v,(int,float)): n.inputs[k].default_value=v
                    else: nt.links.new(v,n.inputs[k])
                return n.outputs[0]
            sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs[0],sp.inputs[0]); X,Y,Z=sp.outputs; Zs=mth('MAXIMUM',Z,.3)
            uv=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mth('MULTIPLY_ADD',mth('DIVIDE',X,Zs),.159,.42),uv.inputs[0]); nt.links.new(mth('MULTIPLY_ADD',mth('DIVIDE',Y,Zs),.26,.70),uv.inputs[1])
            near=nt.nodes.new('ShaderNodeMapRange'); near.interpolation_type='SMOOTHSTEP'; near.inputs[1].default_value=.66; near.inputs[2].default_value=.84; nt.links.new(Z,near.inputs[0])
            def mix(f,a,b):
                n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; nt.links.new(a,n.inputs[6]); nt.links.new(b,n.inputs[7])
                if f is not None: nt.links.new(f,n.inputs[0])
                return n
            def painted(name):
                im=bpy.data.images.load(TEX+f'env_{name}.jpg'); a=nt.nodes.new('ShaderNodeTexEnvironment'); a.image=im; nt.links.new(mp.outputs[0],a.inputs[0])
                b=nt.nodes.new('ShaderNodeTexImage'); b.image=im; b.extension='MIRROR'; nt.links.new(uv.outputs[0],b.inputs[0]); return mix(near.outputs[0],a.outputs[0],b.outputs[0])
            t=painted(paint[0])
            if len(paint)>3:
                t=mix(None,t.outputs[2],painted(paint[3]).outputs[2])
                for f,v in((paint[4],0),(paint[5],1)): t.inputs[0].default_value=v; t.inputs[0].keyframe_insert('default_value',frame=f)
            g=nt.nodes.new('ShaderNodeVectorMath'); g.operation='SCALE'; g.inputs['Scale'].default_value=paint[1]; nt.links.new(t.outputs[2],g.inputs[0])
            x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(lp.outputs['Is Camera Ray'],x.inputs[0]); nt.links.new(old,x.inputs[6]); nt.links.new(g.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],B.inputs[0])
    sc.view_settings.exposure=ex
def props():
    for n,f in(('NOTE','note'),('ID_1_FACE','id_ajra'),('ID_2_FACE','id_tashfeen')):
        o=bpy.data.objects.get(n)
        if o:
            o.data=o.data.copy(); o.data.materials.clear()
            if n=='NOTE': c=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices); [setattr(v,'co',c+(v.co-c)*1.55) for v in o.data.vertices]
            o.data.materials.append(mat(f,img=TEX+f+'.jpg',rough=.8))
def closest(first={}):   # every place gets a print of nearly its own shape
    pool=[(p,PR[str(int(p[6:9]))]['a']) for p in PRINTS]*3
    def slot(o,i):
        n=o.name.split('.')[0]
        if n in first: return first[n]
        w,h=o.get('width_m') or max(o.dimensions.x,o.dimensions.y),o.get('height_m') or o.dimensions.z
        k=min(range(min(len(pool),40)),key=lambda q:abs(math.log(pool[q][1]/(w/h)))+q*.004); return pool.pop(k)[0]
    return slot
# ---------- shots
def plaza_stand():
    for i in range(5): box('step',(-9,.45*i,0),(9,.45*i+4,.32*(i+1)),grey(.55))
    box('floor',(-40,-60,-.1),(40,0,0),grey(.6)); box('L',(-24,-50,0),(-14,20,30),mat('br',(.6,.45,.35))); box('R',(14,-50,0),(24,20,30),mat('br',(.6,.45,.35)))
    for i in range(6): box('booth',(-11 if i%2 else 7,-8-6*(i//2),0),(-7 if i%2 else 11,-6-6*(i//2),2.6),grey(.8))
    box('bag',(.75,.06,.32),(1.1,.36,.78),mat('bag',(.7,.05,.04)))
def street():   # bring the booths and banners in, so the middle of the plaza is a narrow, busy lane
    bpy.context.view_layer.update(); O=bpy.data.objects; S=[o for o in O if o.name.startswith('XBANNER_STAND')]
    def go(n,d):
        o=O.get(n)
        if o: o.matrix_world=Matrix.Translation(d)@o.matrix_world
    for k in range(9):
        d=(2.3,4.8,0) if k<5 else (-1.9,7,0)
        for n in [f'BOOTH_{k+1}',f'FASCIA_{k+1}']+[f'PHOTO_{k*6+q}' for q in range(1,7)]: go(n,d)
    for p in range(57,64):
        d=Vector((2.2,4.8,0) if p<61 else (-1.6,7,0)); o=O.get(f'PHOTO_{p}')
        if not o: continue
        c=o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8); t=min(S,key=lambda q:(q.matrix_world.translation-c).xy.length); T=Matrix.Translation(d)@Matrix.Translation(c)@Matrix.Rotation(math.radians(-55 if p<61 else 55),4,'Z')@Matrix.Translation(-c); o.matrix_world=T@o.matrix_world; t.matrix_world=T@t.matrix_world; S.remove(t)
def crowd(evening=False):   # students between the booths; walkers keep to the sides so the middle stays open
    if not os.path.exists(os.path.join(os.path.dirname(PEOPLE),'friends.blend')): return
    W_=[(1,-2.3,-7,0,0),(2,-1.8,-8.1,0,9),(3,2.4,-13,math.pi,4),(4,1.9,-14.2,math.pi,17),(5,-2.0,-20,math.pi,6),(6,2.3,-23,math.pi,12)]
    for n,x,y,rz,at in W_:
        o,g=person(f'FRIEND_{n}','walk',(x,y,-.64),rz,at)
        if o and g:
            d=-1 if rz==0 else 1; v=.04; f0=60; move(o,[(1,(x,y-d*v*f0,-.64)),(200,(x,y+d*v*(200-f0),-.64))])
        elif o: hide(o,1)
    for n,x,y,rz in((3,-3.2,-10.5,-1.5),(1,-3.2,-14,-1.3),(6,-3.2,-17.2,-1.8),(5,2.8,-13.9,1.5),(2,2.8,-17.6,1.3),(4,2.8,-20.4,1.8)):
        o,g=person(f'FRIEND_{n}','idle_stand',(x,y,-.64),rz,at=n*13)
        if o and not g: hide(o,1)
def steps():
    if not bring('plaza'): plaza_stand(); sun(4); world((.62,.7,.85),.8)
    lighting('LIGHT_MORNING','LIGHT_DUSK','WORLD_MORNING',('dawn',.8,.6),.3); photos(PRINTS,closest()); street(); props(); area((-1.2,-3.4,2.2),(0,.1,1),2.2,30,(1,.9,.78))
    A_,a=person('AJRA','sit_steps',(-.42,0,0),0); T_,t=person('TASHFEEN','sit_steps',(.34,0,0),0,at=11)
    if a: then(a,'AJRA','sit_wave',62,1,12); then(t,'TASHFEEN','sit_wave',74,1,12)
    crowd()
    K=[(1,(.2,-2.6,1.28),(.16,.3,.93),40),(58,(.2,-2.75,1.3),(.16,.3,.93),39),(84,(.3,-4.1,1.35),(.12,.3,.95),35),(112,(-.2,-10,1.15),(0,.4,1.0),29),(142,(-.55,-18.6,1.1),(0,.5,1.1),26),(168,(.6,-25.2,2.6),(0,1,1.5),26),(200,(2.6,-26.5,11),(0,2,2.6),28)]
    if TALL: K=[(1,(.2,-4.2,1.35),(.2,.3,.95),24),(58,(.2,-4.35,1.35),(.2,.3,.95),24),(84,(.2,-5.6,1.4),(.15,.3,1.0),25),(112,(-.2,-10.6,1.2),(0,.4,1.1),31),(142,(-.55,-18.8,1.1),(0,.5,1.2),28),(168,(.6,-25.4,2.6),(0,1,1.7),28),(200,(2.6,-26.5,11),(0,2,2.8),29)]
    camera(K,2.8,lambda f:(0,.1,1.05))
def class_stand():
    w=grey(.8); box('fl',(-3.6,-4.6,-.1),(5.4,2.4,0),grey(.5)); box('cl',(-3.6,-4.6,3.4),(5.4,2.4,3.5),w); box('front',(-3.6,-4.7,0),(5.4,-4.6,3.4),w); box('back',(-3.6,2.4,0),(5.4,2.5,3.4),w)
    box('sill',(-3.7,-4.6,0),(-3.6,2.4,.9),w); box('lin',(-3.7,-4.6,2.7),(-3.6,2.4,3.4),w); box('WALL_CUT',(5.4,-4.6,0),(5.5,2.4,3.4),w)
    for x in range(-3,5):
        for y in(-2.4,-1.2,0,1.2): box('ch',(x*.95-.2,y,.42),(x*.95+.2,y+.42,.46),mat('ply',(.6,.4,.2)))
    q=quad('PHOTO_1',[(3.6,-4.58,1.1),(.6,-4.58,1.1),(.6,-4.58,3.1),(3.6,-4.58,3.1)],w)
def screen(files,times):
    o=bpy.data.objects['PHOTO_1']; o.data=o.data.copy(); o.data.materials.clear()
    m=mat('slide',img=TEX+files[0],emit=1.1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1)
    for l in list(b.inputs['Base Color'].links): nt.links.remove(l)
    last=next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0]
    for f,t in zip(files[1:],times):
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TEX+f); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'
        nt.links.new(last,x.inputs[6]); nt.links.new(i.outputs[0],x.inputs[7]); last=x.outputs[2]
        x.inputs[0].default_value=0; x.inputs[0].keyframe_insert('default_value',frame=t); x.inputs[0].default_value=1; x.inputs[0].keyframe_insert('default_value',frame=t+1)
    nt.links.new(last,b.inputs['Emission Color']); o.data.materials.append(m); fit(o,bpy.data.images[files[0]]); return o
def class_a():
    if not bring('classroom'): class_stand(); area((-6,-1,2.4),(1,-1,.8),4,700,(1,.93,.82)); area((1,-1,3.3),(1,-1,0),4,90); world((.8,.85,.9),.5)
    A_,rig=person('AJRA','sit_chair_write',(0,0,0))
    doll('SPIDER',(.75,.0,.47),.25,scale=1.15)
    if rig: then(rig,'AJRA','sit_chair_look_up',250,1,14)
    photos(PRINTS[20:],lambda o,i:None if o.name=='PHOTO_1' else PRINTS[20+i]); screen([f'slide1_{i}.jpg' for i in range(5)],(300,322,342,360)); plate('a',(-4.95,-.58,1.75),(-9.9,-.58,1.75),30,1.6,until=250)
    fans(); w=bpy.data.objects.get('WALL_CUT')
    if w: hide(w,341)
    tunnel((3.0,-.4,0),341); plate('b',(11.4,-.4,1.45),(16,-.4,1.5),24,1.6,since=341); m=grey(.72)
    for lo,hi in(((3.0,-5.6,0),(3.05,-1.65,3.4)),((3.0,.85,0),(3.05,3.4,3.4)),((3.0,-1.65,3.2),(3.05,.85,3.4))): hide(box('ring',lo,hi,m),341,False)
    K=[(201,(-4.95,-.58,1.75),(-9.9,-.58,1.75),30),(222,(-3.15,-.72,1.62),(-8,-.25,1.5),28),(245,(-1.9,-1.75,1.3),(-.25,-.1,1.05),32),(280,(-.55,-1.8,1.2),(.08,0,1.02),38),(304,(.55,-1.5,1.42),(-.02,-.1,.98),33),(316,(1.15,-.35,1.55),(-.35,-1.2,.85),28),(343,(.35,1.35,1.6),(-2.4 if TALL else -1.8,-5.1,1.85 if TALL else 1.75),28),(370,(1.5,.3,1.6),(6,-.6,1.6),24),(390,(3.2,-.4,1.6),(8,-.4,1.6),24)]
    camera(K,2.8,lambda f:(-6.5,-.58,1.75) if f<214 else Vector((-6.5,-.58,1.75)).lerp((0,-.1,1.05),min(1,(f-214)/26)) if f<306 else (-.1,-.4,.8) if f<326 else (-2,-5,1.8) if f<358 else (9,0,1.6))
def fans():
    for o in bpy.data.objects:
        if o.name.startswith('FAN_'):
            z=o.rotation_euler[2]; o.keyframe_insert('rotation_euler',frame=RANGE[SHOT][0]); o.rotation_euler[2]=z+.62*(RANGE[SHOT][1]-RANGE[SHOT][0]); o.keyframe_insert('rotation_euler',frame=RANGE[SHOT][1])
            for fc in curves(o):
                for k in fc.keyframe_points: k.interpolation='LINEAR'
def tunnel(O=(0,0,0),show=None):   # the thickness of the wall: friends' prints, laid like bricks
    R=random.Random(7); O=Vector(O); V=[];F=[];U=[];M=[]; S=.34; L=9.0; n=0
    def brick(p,ux,uy,k):
        a,i=divmod(k%320,64); u,v=i%8/8,1-(i//8+1)/8; e=.004; ux,uy=Vector(ux),Vector(uy); nn=ux.cross(uy); P=O+Vector(p)+nn*R.uniform(0,.05); s=S-.018; ux=ux*s; uy=uy*s
        def q(pts,uv,m): b=len(V); V.extend(pts); F.append((b,b+1,b+2,b+3)); U.extend(uv); M.append(m)
        q([P,P+ux,P+ux+uy,P+uy],[(u+e,v+e),(u+1/8-e,v+e),(u+1/8-e,v+1/8-e),(u+e,v+1/8-e)],a)
        for w,r in((P,ux),(P+ux,uy),(P+ux+uy,-ux),(P+uy,-uy)): q([w-nn*.08,w+r-nn*.08,w+r,w],[(0,0)]*4,5)
    for i in range(int(L/S)+1):
        for j in range(10):
            x=i*S+(S/2 if j%2 else 0); n+=1; brick((x,1.25,j*S-.1),(1,0,0),(0,0,1),n*7); n+=1; brick((x+S,-1.25,j*S-.1),(-1,0,0),(0,0,1),n*7)
        for j in range(8):
            y=-1.3+j*S; n+=1; brick((i*S,y+S,3.2),(1,0,0),(0,-1,0),n*7); n+=1; brick((i*S,y,-.05),(1,0,0),(0,1,0),n*7)
    me=bpy.data.meshes.new('tunnel'); me.from_pydata(V,[],F); uv=me.uv_layers.new()
    for i,q in enumerate(U): uv.data[i].uv=q
    for a in range(5): me.materials.append(mat(f'w{a}',img=TEX+f'wall_{a}.jpg',rough=.5))
    me.materials.append(mat('mortar',(.62,.56,.48))); me.polygons.foreach_set('material_index',M); o=bpy.data.objects.new('tunnel',me); col.objects.link(o)
    T=[o]+[area(O+Vector((x,0,3.0)),O+Vector((x,0,0)),1.2,55,(1,.88,.72)) for x in(1.5,4.5,7.5)]
    if show: [hide(t,show,False) for t in T]
def wall():
    world((1,.95,.88),.8); tunnel()
    plate('b',(8.4,0,1.45),(13,0,1.5),24,1.6,gain=1)
    camera([(391,(.3,0,1.6),(5,0,1.6),24),(415,(4.1,.12,1.55),(9,-.1,1.6),21),(440,(8.4,0,1.45),(13,0,1.5),24)])
def class_b():
    if not bring('classroom'): class_stand(); area((-6,-1,2.4),(1,-1,.8),4,700,(1,.8,.6)); area((1,-1,3.3),(1,-1,0),4,90); world((.8,.85,.9),.5)
    T_,rig=person('TASHFEEN','sit_chair_write',(0,0,0),0,17)
    doll('KITTY',(.75,.0,.47),.1,scale=1.15)
    if rig: then(rig,'TASHFEEN','sit_chair_look_up',485,1,14)
    photos(PRINTS,lambda o,i:None if o.name=='PHOTO_1' else PRINTS[40+i]); screen([f'slide2_{i}.jpg' for i in range(5)],(545,562,578,592)); fans()
    for a,b in(('DIARY',True),('NOTEBOOK',False)):
        for o in bpy.data.objects:
            if o.name.split('.')[0]==a: o.hide_render=b
    for l in bpy.data.objects:
        if l.type=='LIGHT' and (l.name.startswith('WIN_FILL') or l.name=='SUN'): l.data.color=(1,.80,.60)
    s=(-2.42,-5.18,1.98); e=(-2.42,.72 if TALL else -3.41,1.98)
    K=[(441,(-4.3,-.5,1.5),(1,-.5,1.45),24),(465,(-2.7,-1.5,1.4),(-.1,-.1,1.08),30),(500,(-.6,-1.85,1.22),(.05,0,1.08),38),(535,(.35,-1.8,1.24),(.02,0,1.08),38),(558,(.9,.2,1.65),(-1.5,-5,1.8),28),(595,(-2.0,1.15,1.95) if TALL else (-1.8,-1.7,1.98),s,30),(620,e,s,30)]
    camera(K,2.8,lambda f:(0,-.1,1.08) if f<546 else s)
def corridor():
    if not bring('corridor'):
        box('fl',(-1.5,-1,-.1),(1.5,24,0),mat('t',(.5,.3,.2))); box('cl',(-1.5,-1,3),(1.5,24,3.1),grey(.75)); box('wl',(-1.6,-1,0),(-1.5,24,3),mat('br',(.68,.56,.44))); box('wr',(1.5,-1,0),(1.6,24,.95),grey(.7))
        random.seed(2); n=0
        for i in range(24):
            for j in range(3):
                n+=1; y=.4+i*.95; z=.75+j*.62; quad(f'PHOTO_{n:03d}',[(-1.48,y+.42,z),(-1.48,y-.3+.0,z),(-1.48,y-.3,z+.54),(-1.48,y+.42,z+.54)],grey(.5))
        area((5,12,3),(-1,12,1),10,900,(1,.85,.65)); world((.8,.85,.9),.5)
    photos(PRINTS,closest({'PHOTO_13' if bpy.data.objects.get('PHOTO_13') else 'PHOTO_001':'slide2_4.jpg'}))
    a=(-1.45,3.73,1.59); o=bpy.data.objects.get('PHOTO_13')
    if o:   # the slide becomes a print: its own light fades
        m=o.data.materials[0]; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=next(n for n in nt.nodes if n.type=='TEX_IMAGE'); nt.links.new(t.outputs[0],b.inputs['Emission Color']); e=b.inputs['Emission Strength']
        for f,v in((621,.75),(628,.7),(655,0)): e.default_value=v; e.keyframe_insert('default_value',frame=f)
    m=bpy.data.materials.get('ink')
    if m and m.node_tree:
        b=m.node_tree.nodes.get('Principled BSDF')
        if b: [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(.36,.36,.42,1)
    pair(37.24)
    K=[(621,(-1.45+(1.26 if TALL else .378),3.73,1.59),a,30),(640,(-.1 if TALL else -.55,3.9,1.6),(-1.45,3.95,1.6),29),(662,(.35,5.6,1.6),(-1.3,7.6,1.58),27),(695,(.5,12.5,1.6),(-1.1,16.5,1.52),25),(728,(.15,18.9,1.6),(-.05,27,1.5),26),(750,(.12,23.2,1.6),(0,33.3,1.45),26),(800,(-.55,30.04,1.5),(.05,39.64,1.3),27)]
    camera(K,4,lambda f:a if f<640 else (-1.4,min(6+(f-640)*.13,20),1.55) if f<716 else (0,30,1.5)); sc.view_settings.exposure=.35
def pair(dy=0):   # the two of them on the bridge, walking towards each other, each with the other's doll
    for o in bpy.data.objects:   # clear panes cost six times the render time and cannot be told from none
        if o.name.startswith('BRIDGE_GLASS'): o.hide_render=True
    A_,a=person('AJRA','carry',(.3,0,0),math.pi); T_,t=person('TASHFEEN','carry',(-.25,0,0),0,at=9)
    v=.04; e=852; g8=math.radians(25)
    for o,g,who,x,d,rz,D,p0,p1 in((A_,a,'AJRA',.3,1,math.pi,'SPIDER',(0,-.27,1.0),(0,-.42,1.15)),(T_,t,'TASHFEEN',-.25,-1,0,'KITTY',(0,-.29,1.14),(0,-.412,1.165))):
        y1=-d*.5; k=lambda f:(x,y1-d*v*(e-f)+dy,0)
        move(o,[(600,k(600)),(e-40,k(e-40)),(e,(0,y1+dy,0))])
        for f,r_ in(((e-30,rz),(e-6,rz+math.radians(40)),(e+30,rz+g8)) if who=='AJRA' else ((e-12,rz),(e+10,rz+d*g8))): o.rotation_euler[2]=r_; o.keyframe_insert('rotation_euler',index=2,frame=f)
        for fc in curves(o):
            if fc.data_path=='location': fc.keyframe_points[0].interpolation='LINEAR'
        q=doll(D,p0,parent=o)
        if g:
            z=g.animation_data.nla_tracks[0].strips[0]; z.frame_start=z.frame_start-400; z.repeat=60
            q_=then(g,who,'meet',e-10,1,10)
            for l in q_.action.layers:
                for s_ in l.strips:
                    for cb in s_.channelbags:
                        for fc in cb.fcurves:
                            if 'blink' in fc.data_path:
                                for kp in fc.keyframe_points: kp.co[1]=min(kp.co[1],0); kp.handle_left[1]=min(kp.handle_left[1],0); kp.handle_right[1]=min(kp.handle_right[1],0)
            move(q,[(e+10,p0),(e+30,p1)])
    for o in bpy.data.objects:
        if o.name.startswith('AJRA_shoe') or o.name.startswith('AJRA_sole'):
            for i,sl in enumerate(o.material_slots): sl.material=mat('shoe_dark',(.05,.03,.025),rough=.5)
    return A_,T_
def bridge():
    if not bring('bridge'): box('fl',(-1.6,-13,-.1),(1.6,13,0),grey(.4)); world((1,.62,.5),.7)
    lighting('-','-','Hazy',('gold',1.1,.9),.6); photos(PRINTS,closest()); A_,T_=pair()
    for l in bpy.data.lights:
        if l.type=='SUN' and l.name.startswith('SUN'): l.angle=math.radians(4); l.energy*=.85
    o=bpy.data.objects.get('ROOF_CUT')
    if o: move(o,[(896,(0,0,0)),(918,(0,0,0))])
    K=[(728,(.15,-18.34,1.6),(-.05,-10.24,1.5),26),(750,(.12,-14.04,1.6),(0,-3.94,1.45),26),(800,(-.55,-7.2,1.5),(.05,2.4,1.3),27),(832,(-1.2,-2.6,1.42),(.1,.1,1.3),26),(858,(-1.4,-.35,1.42),(.1,0,1.33),13.5 if TALL else 22),(903,(-1.4,.05,1.46),(.1,0,1.35),13.5 if TALL else 22),(911,(-1.38,.05,1.55),(.1,0,1.80),15 if TALL else 22.5),(918,(-1.35,.05,1.7),(.25,.2,2.75),19 if TALL else 23),(926,(-1.3,.05,2.0),(.5,.6,4.4),24),(940,(0,0,10),(2.5,9,42),24),(966,(-5.7,-1.05,35),(12.3,8.95,58),23)]
    if '--sky' in A:   # the same camera with nothing but the sky, to dissolve into
        for o in bpy.data.objects:
            if o.type not in('LIGHT','CAMERA','EMPTY'): o.hide_render=True; o.animation_data_clear() if o.name=='ROOF_CUT' else None
    camera(K,3.2,lambda f:(.2,-.5-max(852-f,0)*.04,1.4) if f<830 else (0,0,1.4 if f<908 else 1.4+(f-908)*1.2))
    if '--sky' in A:   # one steady look upwards that ends exactly as the next shot begins
        c=sc.camera; K2=[(k[0],Vector(k[2])-Vector(k[1])) for k in AK[:3]]; q0=None
        for f in range(900,941):
            if f<925:
                u=max(0,(f-903)/22); p_=math.radians(-4+53.5*u**1.5); y_=math.radians(-2+19*u); d_=Vector((math.cos(p_)*math.cos(y_),math.cos(p_)*math.sin(y_),math.sin(p_)))
            else: d_=hermite([(k[0],k[1]) for k in AK[:3]],f,1); d_=hermite([(k[0],k[2]) for k in AK[:3]],f,1)-d_
            q=d_.to_track_quat('-Z','Y')
            if q0 and q0.dot(q)<0: q.negate()
            q0=q; c.rotation_quaternion=q; c.keyframe_insert('rotation_quaternion',frame=f)
AK=[(925,(18.2,.1,15.6),(20,.65,17.8),24),(940,(18.7,.05,21),(21.2,9.05,53),24),(966,(13,-1,46),(31,9,69),23),(992,(0,-15,56),(30,-12,41),23),(1018,(-13,-12,60),(24,3,12),24),(1048,(4,-1.5,38),(46,3,6),26),(1080,(33,1.1,10.14),(57,3.5,3.04),28),(1125,(44,1.9,5.44),(57.2,3.5,1.94),30)]
def aerial():
    if not bring('aerial'): box('L',(-60,-24,0),(60,-12,34),grey(.5)); world((.12,.16,.45),1)
    lighting('-','-','Hazy',('gold',1.05,.9,'dusk',940,984),.75)
    im=bpy.data.images.load(TEX+'atlas.jpg')
    for m in bpy.data.materials:
        if m.name.startswith('WINDOW_') and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('WINDOW_ATLAS'): n.image=im
                if n.name in('LIT','PHOTO_SHARE'): n.outputs[0].default_value=.93
    for i in range(1,7):
        o=bpy.data.objects.get(f'WINDOWS_{i}')
        if o:
            f=962+[0,3,1,5,2,4][i-1]*9
            for q,v in((941,.05),(f,.05),(f+14,1.15)): o.color[0]=v; o.keyframe_insert('color',frame=q)
    P=photos(PRINTS,closest(),emit=.9)
    gathered(True); l=area((52,3.5,7.5),(57.5,3.5,1),4,0,(1,.76,.5))   # the festival lights come up on the steps
    for f,v in((1030,120),(1080,1100)): l.data.energy=v; l.data.keyframe_insert('energy',frame=f)
    camera(AK)
def gathered(night=False):   # night: the same people on the same steps, placed in the big model of the campus
    def P(x,y,z): return (57+y,3.5-x,z+.64) if night else (x,y,z)
    turn=-math.pi/2 if night else 0; ago=RANGE['dusk'][0]-RANGE[SHOT][0]
    A_,a=person('AJRA','sit_steps',P(-.29,0,0),turn,ago,True); T_,t=person('TASHFEEN','sit_steps',P(.29,0,0),turn,11+ago,True)
    if a and not night: 
        for g,w_,f0 in((a,'AJRA',1158),(t,'TASHFEEN',1164)):
            q=then(g,w_,'laugh',f0,1,14); q.extrapolation='NOTHING'; q.blend_out=20
            for l in g.animation_data.nla_tracks[0].strips[0].action.layers:
                for s_ in l.strips:
                    for cb in s_.channelbags:
                        for fc in cb.fcurves:
                            if '"smile"' in fc.data_path:
                                for kp in fc.keyframe_points:
                                    for p_ in(kp.co,kp.handle_left,kp.handle_right): p_[1]=max(p_[1],.7)
    seats=[(-2.35,0,0),(-1.62,0,0),(-.95,0,0),(1.62,0,0),(2.3,0,0),(-1.95,.85,.32),(-1.2,.85,.32),(-.5,.85,.32),(.03,.85,.32),None,(2.0,.85,.32)]
    who=[4,2,1,5,3,6,1,3,2,4,6]; rnd=random.Random(3)
    for i,p in enumerate(seats):
        if not p: continue
        root,_=person(f'FRIEND_{who[i]}','laugh' if i in(2,3,7) else 'sit_steps',P(*p),turn+rnd.uniform(-.16,.16),i*13+ago)
        wear={4:{'_top':(.40,.10,.06)},5:{'_top':(.05,.13,.30)},6:{'_top':(.46,.46,.42)},8:{'_top':(.24,.09,.17),'_hijab':(.60,.53,.42)}}.get(i,{})   # nobody wears the same thing twice
        for o in root.children_recursive:
            if 'glasses' in o.name or 'lenses' in o.name: o.hide_render=True   # only Tashfeen wears round glasses
            for sl in o.material_slots:
                k=next((k for k in wear if sl.material and k in sl.material.name),None)
                if k:
                    sl.material=m=sl.material.copy(); b=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
                    for l in list(b.links): m.node_tree.links.remove(l)
                    b.default_value=(*wear[k],1)
def dusk():
    if not bring('plaza'): plaza_stand(); world((.05,.06,.16),1); area((0,-3,4.2),(0,0,.8),3,160,(1,.72,.42))
    lighting('LIGHT_DUSK','LIGHT_MORNING','WORLD_DUSK',('night',1.5,.6),1.75,3); photos(PRINTS,closest()); props(); area((-1.6,-3.6,2.9),(0,.1,.9),1.8,36,(1,.86,.7)); area((2.6,-1.2,2.4),(0,.2,1),1.2,16,(.75,.62,1))
    gathered(); doll('KITTY',(-.74,.52,.64),.2); doll('SPIDER',(.6,.52,.64),-.15)
    b=area((1.0,-1.3,1.9),(.95,.35,.5),.5,0,(1,.82,.6)); b.data.energy=0; b.data.keyframe_insert('energy',frame=1235); b.data.energy=13; b.data.keyframe_insert('energy',frame=1290)
    back=lambda k:(k[0],(3.5-k[1][1],k[1][0]-57,k[1][2]-.64),(3.5-k[2][1],k[2][0]-57,k[2][2]-.64),k[3])
    K=[back(k) for k in AK[-3:-1]]+[(1125,(1.6,-13,4.8),(0,.2,1.3),30),(1180,(.7,-5.8,2.0),(.05,.3,1.05),33),(1235,(.25,-3.3,1.4),(.18,.3,.98),37),(1320,(.32,-2.65,1.22),(.4,.26,.9),40)]
    if TALL: K=[back(k) for k in AK[-3:-1]]+[(1125,(1.6,-13,4.8),(0,.2,1.3),30),(1180,(.6,-6.4,2.0),(.05,.3,1.1),34),(1235,(.28,-4.7,1.4),(.28,.3,.95),27),(1320,(.32,-4.0,1.3),(.34,.3,.9),26)]
    camera(K,2.4,lambda f:(0,.1,1.05))
globals()[SHOT]()
# ---------- render
sc.render.engine='BLENDER_EEVEE'; r=sc.render; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; r.use_motion_blur='--blur' in A; r.motion_blur_shutter=.4
e=sc.eevee; e.taa_render_samples=SAMPLES; e.use_raytracing='--no-rt' not in A; e.use_shadows=True; e.shadow_pool_size='1024'; sc.view_settings.exposure=dict(class_a=.45,class_b=.35,wall=.15).get(SHOT,sc.view_settings.exposure)
sc.view_settings.view_transform='AgX'; sc.view_settings.look=opt('--look','AgX - Medium High Contrast')
r.image_settings.file_format='JPEG'; r.image_settings.quality=93; os.makedirs(OUT,exist_ok=True)
a,b=RANGE[SHOT]; F=[int(x) for x in opt('--frames','').split(',') if x] or list(range(a,b+1,STEP))
import time
if '--plate' in A:   # --plate name frame : the same view, twice as wide, for the join
    n,f=A[A.index('--plate')+1:][:2]; f=int(f); sc.frame_set(f); c=sc.camera.data; c.animation_data_clear(); c.lens/=3; c.dof.use_dof=False; r.resolution_x,r.resolution_y=W*4,H*4; r.filepath=TEX+f"plate_{n}{'_t' if TALL else ''}.jpg"; bpy.ops.render.render(write_still=True); print('PLATE',n); F=[]
if SHOT in('dusk','aerial'):   # dozens of lamps overflow the shadow memory and patches of light blink: small lamps get coarse shadows
    for l in bpy.data.lights:
        l.shadow_maximum_resolution=max(l.shadow_maximum_resolution,{'POINT':.05,'SPOT':.03,'SUN':.03}.get(l.type,.004))
EX0=sc.view_settings.exposure
for f in F:
    p=f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p) and '--force' not in A: continue
    t=time.time(); sc.frame_set(f); r.filepath=p
    if SHOT=='bridge': u=min(1,max(0,(f-790)/60)); w=min(1,max(0,(f-905)/30)); sc.view_settings.exposure=EX0-.36*(u*u*(3-2*u)-w*w*(3-2*w))   # softer light on the faces
    bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,2),flush=True)
