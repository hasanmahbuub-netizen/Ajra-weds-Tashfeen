"""pair.blend -> one light GLB per character for the web page. usage: python3 glb.py outdir"""
import sys;sys.path.insert(0,'/tmp/d')
import bpy,os,math,json,numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler
from PIL import Image,ImageFilter
import face
from paint import lin
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/d/pair.blend');S=bpy.context.scene
EXP=['smile','blink','glance','happy','laugh','wonder'];SRC=dict(happy='happy')
face.EXPR['happy']=face.E(shut='up',brow=.45)
B=dict(ajra=(7.,5.8),tash=(7.6,6.0))                                              # half width and top of the picture, head units; pictures are square
TRI=dict(kurta=15000,jersey=12000,trousers=6000,body=9000,skin=9000,neck=900,hair_sides=1500,hair_tash=10000,hair_ajra=13000,bow=900,piping=2400,shoe=1800,rim=900,temple=400,bridge=200,collar=700,cuffT=500,bindi=60)
CLIPS=dict(walk='walk',walk_together='walk_together',idle='idle_stand',wave='wave',sit='sit_steps',sit_wave='sit_wave',sit_laugh='laugh',carry='carry')
def ease(t):t=np.clip(t,0,1);return t*t*(3-2*t)
rep={}
only=sys.argv[2]
for o in [o for o in bpy.data.collections['TASHFEEN' if only=='ajra' else 'AJRA'].all_objects if o]:bpy.data.objects.remove(o)
for who,N in [q for q in(('ajra','AJRA'),('tash','TASHFEEN')) if q[0]==only]:
    MINE=[o for o in bpy.data.collections[N].all_objects if o]
    for o in MINE:
        if o.type!='ARMATURE':o.hide_viewport=True      # reading the clips needs only the bones
    r=bpy.data.objects[N+'_rig'];col=bpy.data.collections[N];k=r.scale[2];r.location=(0,0,0);r.rotation_euler=(0,0,0);r.scale=(k,k,k);r.animation_data_create();P=r.pose.bones
    # ---- clips, read from the rig
    def use(a):
        r.animation_data.action=a
        if a:r.animation_data.action_slot=a.slots[0]
    def read(A,n=None):
        a=bpy.data.actions[N+'_'+A];use(a);f0,f1=map(int,a.frame_range);F=np.arange(f0,f1+1) if n is None else np.linspace(f0,f1+1,n,endpoint=False);T=[]
        for f in F:
            S.frame_set(int(f),subframe=float(f-int(f)));T.append({b.name:(b.matrix_basis.to_translation()*k,b.matrix_basis.to_quaternion()) for b in P})
        return T
    C={c:read(a) for c,a in CLIPS.items()}
    # standing laugh: the seated laugh's sway of back, neck and head on the standing pose
    L=C['sit_laugh'];I=read('idle_stand',len(L));up=[b.name for b in P if b.name in('spine1','spine2','chest','neck','head','shoulder.L','shoulder.R')];C['laugh']=[{b:(I[i][b][0],(I[i][b][1]@(L[0][b][1].inverted()@L[i][b][1])) if b in up else I[i][b][1]) for b in I[i]} for i in range(len(L))]
    # look at each other: from standing, turn, hold, turn back. Ajra stands on Tashfeen's right.
    I=C['idle'];n=len(I);sg=1 if who=='ajra' else -1;D=[]
    r.data.pose_position='REST';bpy.context.view_layer.update()
    for i in range(n):
        w=float(ease((i-10)/20)*(1-ease((i-68)/20)));q=dict(I[i])
        for b,yaw,pit in(('chest',9,0),('neck',16,(-4 if who=='ajra' else 5)),('head',24,(-7 if who=='ajra' else 9))):
            R=r.data.bones[b].matrix_local.to_quaternion();turn=Euler((math.radians(pit*w),0,math.radians(sg*yaw*w)),'XYZ').to_quaternion();q[b]=(I[i][b][0],R.inverted()@turn@R@I[i][b][1])
        D.append(q)
    C['look_at_each_other']=D
    use(None)
    for b in P:b.matrix_basis=Matrix.Identity(4)
    S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in MINE:o.hide_viewport=False
    bpy.context.view_layer.update()
    # ---- meshes at rest
    root=bpy.data.objects[N+'_head'];inv=np.array(root.matrix_world.inverted());new=[];tri=0
    def flat(name,c,rough,img=None,alpha=False):
        m=bpy.data.materials.get(name)
        if m:return m
        m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.3
        if img:
            i=t.nodes.new('ShaderNodeTexImage');i.image=img;t.links.new(i.outputs[0],p.inputs['Base Color'])
            if alpha:t.links.new(i.outputs[1],p.inputs['Alpha']);m.surface_render_method='BLENDED'
        return m
    sk=lin((222,166,130) if who=='ajra' else (178,128,100))
    def make(name,me,W,mats):
        o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.clear();[me.materials.append(m) for m in mats];new.append(o);return o
    for o in MINE:
        if o.type not in('MESH','CURVE') or o.hide_render or 'pen' in o.name or o.name.startswith('lens'):continue
        key=next((q for q in TRI if q in o.name),None);groups=[g.name for g in o.vertex_groups]
        for m in list(o.modifiers):
            if m.type in('ARMATURE','SOLIDIFY','SUBSURF','SHRINKWRAP'):o.modifiers.remove(m)
        tn=o.modifiers.new('t','TRIANGULATE');bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cnt=len(o.evaluated_get(dg).to_mesh().polygons);want=TRI.get(key,400)
        if o.type=='MESH' and cnt>want:d=o.modifiers.new('d','DECIMATE');d.ratio=want/cnt
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world)
        if o.type=='CURVE' and len(me.loop_triangles or me.polygons)*2>want:
            q=bpy.data.objects.new('tmp',me);S.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=min(1,want/(2*len(me.polygons)));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(q.evaluated_get(dg),depsgraph=dg);bpy.data.objects.remove(q)
        # outward normals everywhere
        me.calc_loop_triangles();vv=np.array([v.co for v in me.vertices]);vv=vv-vv.mean(0);tt=np.array([t.vertices[:] for t in me.loop_triangles])
        if np.einsum('ij,ij->i',vv[tt[:,0]],np.cross(vv[tt[:,1]],vv[tt[:,2]])).sum()<0 and o.name not in('bindi',):me.flip_normals()
        if o.name=='AJRA_kurta':
            for l in me.uv_layers.active.data:l.uv=(l.uv[0]*16.129032,l.uv[1]*11.111111)
        if o.name=='AJRA_trousers':                       # the tops of the legs stay inside the kurta when a knee comes forward
            import bmesh
            hem=min((g.matrix_world@v.co).z for g in [bpy.data.objects['AJRA_kurta']] for v in g.data.vertices);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>hem+.045],context='VERTS')
            for sd in(-1,1):
                leg=[v for v in bm.verts if v.co.x*sd>0]
                for v in leg:
                    near=v.co.z-(hem-.07)
                    if near>0:
                        w=min(1,near/.09);cx=sd*float(np.mean([q.co.x*sd for q in leg if abs(q.co.z-hem+.05)<.03]));cy=float(np.mean([q.co.y for q in leg if abs(q.co.z-hem+.05)<.03]));f=1-.42*w*w*(3-2*w);v.co.x=cx+(v.co.x-cx)*f;v.co.y=cy+(v.co.y-cy)*f
            bm.to_mesh(me);bm.free()
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));src=o.data.materials[0];im=[x.image for x in src.node_tree.nodes if x.type=='TEX_IMAGE' and ('kurta' in x.image.name or 'jersey' in x.image.name)];p=[x for x in src.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
        c=sk if ('skin' in src.name or 'toonbody' in src.name) else tuple(p.inputs['Base Color'].default_value[:3]);rg=.62 if c is sk else float(p.inputs['Roughness'].default_value)
        n2=make(who+'_'+o.name.replace('AJRA_','').replace('TASHFEEN_','').replace('TASH_','').replace('.','_'),me,None,[flat(who+'_'+src.name.split('.')[0],c,max(rg,.35),im[0] if im else None)])
        for u in [u for u in me.uv_layers if not(im and (u.name=='J' or 'jersey' not in im[0].name))]:me.uv_layers.remove(u)
        for a in [a.name for a in me.attributes if a.name in('col','front','along','rnd')]:me.attributes.remove(me.attributes[a])
        if groups:
            for g in groups:n2.vertex_groups.new(name=g)
        else:n2.vertex_groups.new(name='head').add(range(len(me.vertices)),1,'REPLACE')
        if o.name.startswith('skin'):skin=n2
        tri+=len(me.polygons)
    # ---- drawn faces: named meshes that share one picture
    hw,z1=B[who];face.X0,face.Z1,face.SPAN=-hw,z1,2*hw;eyes=(3.45,-.2) if who=='ajra' else (3.94,.62);px=682;A=Image.new('RGBA',(2048,1366),(38,24,22,0))
    yy,xx=np.mgrid[0:px,0:px];X=-hw+(xx+.5)/px*2*hw;Z=z1-(yy+.5)/px*2*hw;bl=sum(np.exp(-(((X-s*5.0)/2.0)**2+((Z+4.0)/1.6)**2)) for s in(-1,1));bl=np.clip(bl,0,1)*(.34 if who=='ajra' else .22)
    for i,nm in enumerate(EXP):
        f=f'/tmp/d/g_{who}_{nm}.png';face.draw(who,nm,f,eyes);T=np.asarray(Image.open(f).resize((px,px),Image.LANCZOS)).astype(float)/255;a=T[...,3];ba=bl*(1-a);al=a+ba;blush=np.array([226,98,88])/255;rgb=(T[...,:3]*a[...,None]+blush*ba[...,None])/np.maximum(al,1e-4)[...,None];rgb[al<.004]=blush;A.paste(Image.fromarray((np.dstack([rgb,al])*255).round().astype(np.uint8)),(i%3*px,i//3*px))
    f=f'{OUT}/{who}_faces.png';A.save(f);img=bpy.data.images.load(f);img.alpha_mode='STRAIGHT';fm=flat(who+'_face',(1,1,1),.6,img,True)
    V=np.array([v.co for v in skin.data.vertices]);Nn=np.array([v.normal for v in skin.data.vertices]);H=(V@inv[:3,:3].T+inv[:3,3])/.01;ok=(H[:,1]<-1)&(np.abs(H[:,0])<hw-.05)&(H[:,2]<z1-.05)&(H[:,2]>z1-2*hw+.05);F=[p.vertices[:] for p in skin.data.polygons if all(ok[v] for v in p.vertices)];used=sorted({v for q in F for v in q});mp={v:i for i,v in enumerate(used)};FF=[[mp[v] for v in q] for q in F]
    for i,nm in enumerate(EXP):
        me=bpy.data.meshes.new(f'{who}_face_{nm}');me.from_pydata((V[used]+Nn[used]*.0009).tolist(),[],FF);me.polygons.foreach_set('use_smooth',[True]*len(FF));uv=me.uv_layers.new(name='UVMap');h=H[used];u=((h[:,0]+hw)/(2*hw)*px+i%3*px)/2048;v=1-((z1-h[:,2])/(2*hw)*px+i//3*px)/1366
        for l,lp in zip(uv.data,me.loops):l.uv=(u[lp.vertex_index],v[lp.vertex_index])
        o=make(f'{who}_face_{nm}',me,None,[fm]);o.vertex_groups.new(name='head').add(range(len(used)),1,'REPLACE')
    for o in MINE:
        if o!=r:bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if o!=r and o not in new:bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    # ---- a clean armature at true size
    r.data.transform(Matrix.Scale(k,4));r.scale=(1,1,1);r.data.pose_position='POSE';r.name=who+'_rig'
    for o in new:o.parent=r;m=o.modifiers.new('rig','ARMATURE');m.object=r
    info={}
    for c,T in C.items():
        a=bpy.data.actions.new(c+'_'+who);r.animation_data.action=a;T=T+[T[0]];prev={}
        for b in P:b.rotation_mode='QUATERNION'
        for i,q in enumerate(T):
            for b in P:
                loc,rot=q[b.name];rot=rot.copy()
                if b.name in prev and prev[b.name].dot(rot)<0:rot.negate()
                prev[b.name]=rot;b.rotation_quaternion=rot;b.location=loc;b.keyframe_insert('rotation_quaternion',frame=i)
                if b.name=='hips':b.keyframe_insert('location',frame=i)
        if c in('walk','walk_together'):
            Q=[]
            for i in range(len(T)):S.frame_set(i);Q.append([list(P[b].head) for b in('toe.L','toe.R')])
            Q=np.array(Q);d=np.diff(Q[:,:,1],axis=0);lo=np.argmin(Q[:-1,:,2],1);info['stride_'+c]=round(float(np.median(d[np.arange(len(d)),lo])*len(d)),3)
        info[c]=round((len(T)-1)/24,3);t=r.animation_data.nla_tracks.new();t.name=c;r.animation_data.action=None;s=t.strips.new(c,0,a);s.name=c;t.mute=False
    r.rotation_euler=(0,0,math.pi)                                                      # faces -Z in the GLB
    bpy.ops.object.select_all(action='DESELECT');r.hide_set(False);r.select_set(True);[o.select_set(True) for o in new];bpy.context.view_layer.objects.active=r
    f=f'{OUT}/{who if who=="ajra" else "tashfeen"}.glb';S.render.fps=24
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_apply=False,export_image_format='AUTO',export_optimize_animation_size=True,export_force_sampling=True,export_def_bones=False,export_morph=False,export_rest_position_armature=True,export_frame_range=False,export_anim_slide_to_zero=True)
    rep[who]=dict(file=f,mb=round(os.path.getsize(f)/1e6,2),tris=tri,face_tris_each=len(FF),clips=info,meshes=[(o.name,len(o.data.polygons)) for o in new]);print(json.dumps(rep[who]))
json.dump(rep,open(OUT+f'/report_{only}.json','w'),indent=1)
