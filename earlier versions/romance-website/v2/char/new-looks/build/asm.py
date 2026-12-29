"""Puts the measured heads on the dressed, posed bodies. usage: build(pose, frame, day) in the open scene"""
import bpy,sys,math,numpy as np
sys.path.insert(0,'/tmp/d')
from cast1 import *;import groom
from mathutils import Matrix,Euler
SRC='/mnt/project-files/romance-website/v2/char/couple_faces.blend'
SCL=dict(ajra=(1.05,1.05,1.065),tash=(1.10,1.06,1.045));HS=dict(ajra=1.07,tash=1.05)
LIFT=0.
PIV=np.array([0,1.4,-7.])
DROP=('_eye','teeth','tongue','_hair','_brows','_lashes','nosestud','jhumka','glasses','lenses')
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def load():
    with bpy.data.libraries.load(SRC,link=False) as (a,t):t.collections=['AJRA','TASHFEEN'];t.actions=list(a.actions)
    for c in t.collections:
        bpy.context.scene.collection.children.link(c)
        for k in c.children_recursive:k.hide_viewport=False
    def un(l):
        l.exclude=False;l.hide_viewport=False;[un(x) for x in l.children]
    for l in bpy.context.view_layer.layer_collection.children:
        if l.name in('AJRA','TASHFEEN'):un(l)
def ev(o,sub=0):
    dg=bpy.context.evaluated_depsgraph_get();m=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(m,depsgraph=dg);me.transform(o.matrix_world);return me
def pose(who,act,fr,loc=(0,0,0),rz=0,day=True):
    N=dict(ajra='AJRA',tash='TASHFEEN')[who];r=bpy.data.objects[N+'_rig'];r.animation_data_create();a=bpy.data.actions[N+'_'+act];r.animation_data.action=a
    try:r.animation_data.action_slot=a.slots[0]
    except Exception:pass
    r.scale=SCL[who];r.location=loc;r.rotation_euler=(0,0,rz);bpy.context.scene.frame_set(fr);bpy.context.view_layer.update();return r
def freeze(who,C,hide=()):
    """evaluated copies of clothes and hands, original removed"""
    N=dict(ajra='AJRA',tash='TASHFEEN')[who];col=bpy.data.collections[N];out={}
    for o in list(col.all_objects):
        if o.type!='MESH' or any(d in o.name for d in DROP+tuple(hide)) or 'pen' in o.name:continue
        o.hide_viewport=False;o.hide_set(False) if o.name in bpy.context.view_layer.objects else None
        for m in o.modifiers:
            if m.type=='SOLIDIFY':m.show_viewport=False
            else:m.show_viewport=m.show_render
        mk=[m for m in o.modifiers if m.type=='MASK']
        if mk:
            for m in mk:m.show_viewport=False
            f=bpy.data.objects.new('FULL_'+who,ev(o));C.objects.link(f);f.hide_render=True;out['full']=f
            for m in mk:m.show_viewport=True
        me=ev(o);n=bpy.data.objects.new('F_'+o.name,me);C.objects.link(n);out[o.name]=n
        for m in o.modifiers:
            if m.type=='SOLIDIFY':q=n.modifiers.new('t','SOLIDIFY');q.thickness=m.thickness;q.offset=m.offset
    return out
def attach(who,C,r,tilt=(0,0,0),cloth=None):
    """head on the head bone, neck blended down to the chest"""
    M=head(who,C);root=M['root'];hb=r.pose.bones['head'];cb=r.pose.bones['chest'];nb=r.pose.bones['neck']
    rest=lambda pb:(r.matrix_world@pb.matrix)@pb.bone.matrix_local.inverted()
    def rigid(m):q=m.to_quaternion();return q.to_matrix()
    base=r.matrix_world@nb.head;Rn=rigid(rest(nb));Rh=rigid(rest(hb))@Euler([math.radians(a) for a in tilt]).to_matrix()
    s=HS[who];up=Rn@Vector((0,-.012,.070 if who=='ajra' else .080+LIFT))
    J=base+up
    root.matrix_world=Matrix.Translation(J)@Rh.to_4x4()@Matrix.Scale(s,4)@Matrix.Translation(Vector(-PIV*SC))
    Mc=Matrix.Translation(base)@rigid(rest(cb)).to_4x4()@Matrix.Translation(Vector((0,-.012,.070 if who=='ajra' else .080)))@Matrix.Scale(s,4)@Matrix.Translation(Vector(-PIV*SC))
    bpy.context.view_layer.update();D=np.array(root.matrix_world.inverted()@Mc);M['Mc']=Mc;M['D']=D
    if cloth:
        inv=np.array(root.matrix_world.inverted())/1.;vs=[];fs=[]
        for g in cloth:
            n0=len(vs);gm=g.matrix_world;vs+=[tuple((root.matrix_world.inverted()@(gm@v.co))/SC) for v in g.data.vertices];fs+=[[k+n0 for k in p.vertices] for p in g.data.polygons]
        M['cloth']=BVHTree.FromPolygons(vs,fs)
    getattr(groom,who)(M,C)
    def bend(P):  # P in metres, head space
        w=smooth(-.105,-.185,P[:,2])[:,None];Q=P@D[:3,:3].T+D[:3,3];return P*(1-w)+Q*w
    if M.get('toon'):return M,bend
    o=[c for c in root.children if c.name.startswith('skin_')][0];V=np.array([v.co for v in o.data.vertices]);o.data.vertices.foreach_set('co',bend(V).astype(np.float32).ravel());o.data.update()
    return M,bend
def tuck(M,garments,down=9.,rad=None):
    """skin of the neck and chest goes under the collar"""
    root=M['root'];o=[c for c in root.children if c.name.startswith('skin_')][0];mw=np.array(M['Mc']);V=np.array([v.co for v in o.data.vertices]);R=np.array(root.matrix_world);W=V@R[:3,:3].T+R[:3,3]
    if rad:
        import bmesh
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.070-(0 if rad<.08 else .055) and abs(v.co.x)>rad],context='VERTS');bm.to_mesh(o.data);bm.free()
    import bmesh
    if rad and rad<.08:down=0
    bm=bmesh.new();bm.from_mesh(o.data);e=[x for x in bm.edges if x.is_boundary and all(v.co.z<-.12 for v in x.verts)]
    r=bmesh.ops.extrude_edge_only(bm,edges=e);inv=root.matrix_world.inverted().to_3x3()
    d=inv@(M['Mc'].to_3x3().normalized()@Vector((0,-.025,-down*.01)))
    for v in r['geom']:
        if isinstance(v,bmesh.types.BMVert):v.co+=d
    bm.to_mesh(o.data);bm.free();T_=[]
    for g in garments:
        dg=bpy.context.evaluated_depsgraph_get();m=g.data;gv=[g.matrix_world@v.co for v in m.vertices];T_.append(BVHTree.FromPolygons(gv,[list(p.vertices) for p in m.polygons]))
    base=M['Mc']@Vector((0,.030,-.16));top=M['Mc']@Vector((0,.012,-.07));ax=(top-base);L2=ax.dot(ax);n=0
    for v in o.data.vertices:
        if v.co.z>-.095:continue
        w=root.matrix_world@v.co;t=(w-base).dot(ax)/L2;c=base+ax*min(1,max(-.6,t));d=w-c;l=d.length
        if l<1e-4:continue
        hs=[h[3] for h in (b.ray_cast(c,d/l,.4) for b in T_) if h[0] is not None]
        if hs and min(hs)-.004<l:v.co=root.matrix_world.inverted()@(c+d/l*max(.01,min(hs)-.004));n+=1
    o.data.update();return n
def hands_only(o,who):
    """the old body gives only its arms and hands"""
    import bmesh
    N=dict(ajra='AJRA',tash='TASHFEEN')[who];src=bpy.data.objects[N+'_body'];r=bpy.data.objects[N+'_rig'];bm=bmesh.new();bm.from_mesh(o.data);P=[]
    for s in 'LR':
        a=r.matrix_world@r.pose.bones['forearm.'+s].head;b=r.matrix_world@r.pose.bones['hand.'+s].head;P.append((a,b))
    kill=[]
    for v in bm.verts:
        w=o.matrix_world@v.co;ok=False
        for a,b in P:
            d=b-a;t=(w-a).dot(d)/d.dot(d);q=a+d*min(max(t,0),1.0);R=.07 if t<1 else .22
            if t>.25 and (w-q).length<R:ok=True
        if not ok:kill.append(v)
    bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.materials.clear();m=bpy.data.materials.new('hand_'+who);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];from paint import lin
    p.inputs['Base Color'].default_value=(*lin((206,150,118) if who=='ajra' else (160,113,88)),1);p.inputs['Roughness'].default_value=.55;p.inputs['Subsurface Weight'].default_value=.3;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.01
    o.data.materials.append(m);[setattr(q,'material_index',0) for q in o.data.polygons]

def resim(o,colliders,pin,grow=.05,frames=22,sub=0,bend=.25,q=6,dist=.003,gravity=1.):
    """let the finished garment settle again with a little spare cloth, so it folds the way cloth does"""
    S=bpy.context.scene
    if sub:
        import bmesh
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.4);bm.to_mesh(o.data);bm.free()
    keep=[(m.thickness,m.offset) for m in o.modifiers if m.type=='SOLIDIFY'];[o.modifiers.remove(m) for m in list(o.modifiers)]
    cs=[]
    for c in colliders:
        c.hide_viewport=False;m=c.modifiers.new('col','COLLISION');c.collision.thickness_outer=dist;c.collision.cloth_friction=12;cs.append((c,m))
    V=np.array([o.matrix_world@v.co for v in o.data.vertices]);w=np.clip(pin(V),0,1);g=o.vertex_groups.new(name='pin')
    for i in np.where(w>.01)[0]:g.add([int(i)],float(w[i]),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');s=m.settings;s.quality=q;s.mass=.18;s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=8;s.bending_stiffness=bend;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=-grow;s.air_damping=2;s.effector_weights.gravity=gravity
    m.collision_settings.distance_min=dist*.7;m.collision_settings.use_self_collision=False;m.collision_settings.collision_quality=2
    f0=S.frame_current;m.point_cache.frame_start=1;m.point_cache.frame_end=frames+1;S.frame_start=1;S.frame_end=frames+1
    for f in range(1,frames+2):S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).data;P=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',P);o.modifiers.remove(m)
    for c,m in cs:c.modifiers.remove(m)
    o.data.vertices.foreach_set('co',P);o.data.update();[p.__setattr__('use_smooth',True) for p in o.data.polygons]
    for t,of in keep:q_=o.modifiers.new('t','SOLIDIFY');q_.thickness=t;q_.offset=of
    b2=o.modifiers.new('s','SUBSURF');b2.levels=0;b2.render_levels=1

def cached(key,o,*a,**k):
    import os
    old=np.array([v.co for v in o.data.vertices]);p=f'/tmp/d/sim_{key}.npy'
    if os.path.exists(p):
        P=np.load(p);keep=[(m.thickness,m.offset) for m in o.modifiers if m.type=='SOLIDIFY'];[o.modifiers.remove(m) for m in list(o.modifiers)]
        if k.get('sub'):
            import bmesh
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.4);bm.to_mesh(o.data);bm.free()
        o.data.vertices.foreach_set('co',P.ravel());o.data.update();[p_.__setattr__('use_smooth',True) for p_ in o.data.polygons]
        for t,of in keep:q_=o.modifiers.new('t','SOLIDIFY');q_.thickness=t;q_.offset=of
        b2=o.modifiers.new('s','SUBSURF');b2.levels=0;b2.render_levels=1
    else:
        resim(o,*a,**{q:v for q,v in k.items() if q!='lap'});np.save(p,np.array([v.co for v in o.data.vertices]))
    new=np.array([v.co for v in o.data.vertices])
    if k.get('lap') is not None and len(new)==len(old):
        t=smooth(k['lap'],k['lap']+.05,old[:,2])[:,None];new=old*(1-t)+new*t;o.data.vertices.foreach_set('co',new.astype(np.float32).ravel());o.data.update()
    return old,new[:len(old)]
def follow(objs,old,new):
    """buttons, piping and pockets move with the cloth they are sewn to"""
    kd=cKDTree(old)
    for o in objs:
        V=np.array([v.co for v in o.data.vertices]);d,i=kd.query(V,6);w=1/(d+1e-4)**2;w/=w.sum(1)[:,None];V=V+((new-old)[i]*w[:,:,None]).sum(1);o.data.vertices.foreach_set('co',V.astype(np.float32).ravel());o.data.update()
