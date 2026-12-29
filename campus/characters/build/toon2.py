import bpy,sys,math,time,os;sys.path.insert(0,'/tmp/d')
W,H_,SPP=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];SET='noset' not in sys.argv;t0=time.time();POSE=os.environ.get('POSE','sit')
if SET:bpy.ops.wm.open_mainfile(filepath='/tmp/plaza.blend')
else:bpy.ops.wm.read_factory_settings(use_empty=True)
from asm import *
import asm,toon
from paint import lin
S=bpy.context.scene;C=bpy.data.collections.new('LOOK');S.collection.children.link(C)
asm.head=toon.head
class _G:ajra=staticmethod(lambda M,C:toon.style('ajra',M,C));tash=staticmethod(lambda M,C:toon.style('tash',M,C))
asm.groom=_G;asm.LIFT=.018;asm.HS=dict(ajra=1.18,tash=1.14);asm.SCL=SCL
SCL['tash']=(1.05,1.04,1.075);SCL['ajra']=(1.04,1.04,1.078)
FOL=[o for o in bpy.data.collections['FOLIAGE'].all_objects if o] if SET else [];DUSK=[o for o in bpy.data.collections['LIGHT_DUSK'].all_objects if o] if SET else []
load();OLD=[o for n in('AJRA','TASHFEEN') for o in bpy.data.collections[n].all_objects if o]
for o in OLD:o.hide_render=True
if POSE=='sit':
    cx=-1.25;ra=pose('ajra','sit_steps',1,(cx-.24,0,0),math.radians(12));rt=pose('tash','sit_steps',1,(cx+.26,0,0),math.radians(-12));TA,TT=(2,17,10),(4,-10,-14)
else:
    fr=int(os.environ.get('FR','8'));cx=float(os.environ.get('CX','-1.25'));cy=float(os.environ.get('CY','-2.2'));ra=pose('ajra','walk_together',fr,(cx-.30,cy,0),math.radians(14));rt=pose('tash','walk_together',fr,(cx+.30,cy,0),math.radians(4));TA,TT=(-6,6,22),(8,-6,-24)
bpy.context.view_layer.update();fa=freeze('ajra',C);ft=freeze('tash',C)
for f in(fa,ft):
    for k,o in f.items():o.hide_render=not any(x in k for x in('kurta','trousers','shoe','sole','piping'))
toon.jersey_image();J=toon.jersey(ft['TASH_coat'],bpy.data.objects['TASH_coat'],rt,C);J.hide_render=False
def jp(r,b):return np.array(r.matrix_world@r.pose.bones[b].head)
def pin(r,zs,sleeves):
    N_,A,B_,H1,H2=[jp(r,b) for b in('neck','upperarm.L','upperarm.R','hand.L','hand.R')]
    def f(V):
        g=[1-smooth(.085,.12,np.linalg.norm(V-N_-[0,0,.02],axis=1)),.5*(1-smooth(.02,.06,np.linalg.norm(V-A-[0,0,.05],axis=1))),.5*(1-smooth(.02,.06,np.linalg.norm(V-B_-[0,0,.05],axis=1)))]
        if sleeves:g+=[.9*(1-smooth(.04,.06,np.linalg.norm(V-H1,axis=1))),.9*(1-smooth(.04,.06,np.linalg.norm(V-H2,axis=1)))]
        if zs:g.append(.9*(V[:,2]<zs))
        return np.maximum.reduce(g)
    return f
key=POSE+(os.environ.get('FR','8') if POSE!='sit' else '')+f'_{cx:.2f}'+('' if POSE=='sit' else f'_{cy:.2f}')
sit=POSE=='sit'
follow([fa['AJRA_piping']],*cached('u_kurta_'+key,fa['AJRA_kurta'],[fa['full'],fa['AJRA_trousers']],pin(ra,.50 if sit else 0,True),grow=.03,frames=14,**(dict(lap=.58) if sit else {})))
def crew(o):
    n=jp(rt,'neck');h=jp(rt,'head');ax=(h-n)/np.linalg.norm(h-n);V=np.array([v.co for v in o.data.vertices]);d=V-n;a=d@ax;rv=d-a[:,None]*ax;rr=np.linalg.norm(rv,axis=1);w=(1-smooth(.15,.24,rr))*(a>-.12);k=1-w*(1-np.minimum(1,.074/np.maximum(rr,1e-4)))*.95;V=n+a[:,None]*ax+rv*k[:,None]+ax*(w*np.clip(.020-a,-.05,.05)*.75)[:,None];o.data.vertices.foreach_set('co',V.astype(np.float32).ravel());o.data.update()
crew(J)
def jpin(V):
    N_,A,B_=[jp(rt,b) for b in('neck','upperarm.L','upperarm.R')];m=(A+B_)/2;tops=[1-smooth(.12,.15,np.linalg.norm(V-N_-[0,0,-.01],axis=1))]
    for q in(A,B_):
        a=N_+(q-N_)*.5;tops.append(.95*(1-smooth(.05,.085,np.linalg.norm(V-a-[0,0,.03],axis=1))));tops.append(.8*(1-smooth(.04,.08,np.linalg.norm(V-q-[0,0,.05],axis=1))))
    return np.maximum.reduce(tops)
cached('y_jersey_'+key,J,[ft['full'],ft['TASH_trousers']],jpin,grow=.01,frames=14,gravity=.6);toon.ease(J,rt);toon.print_front(J,rt)
# never render a figure whose clothes are not on it
for r_,g_ in((ra,fa['AJRA_kurta']),(rt,J)):
    q=np.array([g_.matrix_world@v.co for v in g_.data.vertices]);off=np.linalg.norm((q[q[:,2]>jp(r_,'hips')[2]].mean(0)-(jp(r_,'neck')+jp(r_,'hips'))/2)[:2])
    print('clothes offset',round(float(off),3))
    if off>.13:raise SystemExit('clothes are not on the figure: '+g_.name)
print('cloth',time.time()-t0,flush=True)
Ma,_=attach('ajra',C,ra,tilt=TA,cloth=[fa['AJRA_kurta']]);Mt,_=attach('tash',C,rt,tilt=TT)
toon.fullskin(fa['full'],'ajra',ra,.02);toon.fullskin(ft['full'],'tash',rt,.02)
toon.neck('ajra',ra,Ma,C);toon.neck('tash',rt,Mt,C)
if not sit:toon.trim_under(fa['AJRA_trousers'],fa['AJRA_kurta']);toon.trim_under(ft['TASH_trousers'],J,.03)
for k,o in ft.items():
    if 'shoe' in k or 'sole' in k:o.data.materials.clear();o.data.materials.append(toon.smat('sneaker',lin((236,234,228)) if 'shoe' in k else lin((70,66,140)),.5,0));[setattr(q,'material_index',0) for q in o.data.polygons]
gr=toon.smat('trim',lin((58,54,128)),.55,0)
for P in toon.loops(J):
    print('loop',len(P),P.mean(0).round(2),np.ptp(P,0).round(2))
    if P[:,2].mean()>jp(rt,'neck')[2]-.12:
        toon.band('collar',P,.62,gr,C,down=.1);import bmesh
        c0=P.mean(0);nn=np.linalg.svd(P-c0)[2][2];nn*=np.sign(nn[2])
        for q in [x for x in C.objects if x.name.startswith('neck')][-1:]+[ft['full']]:      # nothing of the neck reaches through the shirt
            bm=bmesh.new();bm.from_mesh(q.data);VP=[(v,np.array(q.matrix_world@v.co)-c0) for v in bm.verts];bmesh.ops.delete(bm,geom=[v for v,p in VP if p@nn<-.012 and np.linalg.norm(p)<.19],context='VERTS');bm.to_mesh(q.data);bm.free()
    elif np.ptp(P,0).max()<.30:toon.band('cuffT',P,.42,gr,C)
    else:toon.band('hem',P,.22,J.data.materials[0],C)
print('feet',[round(min((o.matrix_world@v.co).z for k,o in f.items() if 'sole' in k or 'shoe' in k for v in o.data.vertices),3) for f in(fa,ft)]);print('top of head: Ajra',max((Ma['root'].matrix_world@v.co).z for v in Ma['skin'].data.vertices),'Tashfeen',max((Mt['root'].matrix_world@v.co).z for v in Mt['skin'].data.vertices),time.time()-t0,flush=True)
ha=Ma['root'].matrix_world.translation;ht=Mt['root'].matrix_world.translation;ce=(ha+ht)/2
def area(p,e,s,c,at=None):
    l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('k',l);o.location=ce+Vector(p);C.objects.link(o);o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
wide=float(os.environ.get('WIDE','1.45'));lens=float(os.environ.get("LENS",75 if sit else 60));c=bpy.data.cameras.new('look');c.lens=lens;co=bpy.data.objects.new('look',c);C.objects.link(co);S.camera=co;d=wide*lens/36
t=ce+Vector((0,0,float(os.environ.get('DROP','-.12'))*wide)) if sit else Vector((ce.x,ce.y,1.0));co.location=t+(Vector((.10*d,d,.25)) if 'back' in sys.argv else Vector((-.08*d,-d,.05 if sit else .15)));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.dof.use_dof=True;c.dof.focus_distance=(ce+Vector((0,.12 if 'back' in sys.argv else -.12,0))-co.location).length;c.dof.aperture_fstop=2.8 if sit else 2.0
if SET:
    for o in DUSK:o.hide_render=True
    bpy.data.collections['LIGHT_MORNING'].hide_render=False;S.world=bpy.data.worlds['WORLD_MORNING'];S.view_settings.exposure=.15
    for o in FOL:o.visible_shadow=False
    k=1 if sit else 3;area((-1.6*k,-2.6*k,.9*k),44*k*k,1.6*k,(1,.84,.68));area((1.9,1.2,.9),32*(1 if sit else 1.6),.8,(1,.72,.45))
else:
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.60,.58,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;area((-1.8,-2.6,1.6),80 if sit else 160,2,(1,.88,.74));area((2.4,1.4,1.4),70,1,(1,.75,.5));S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.04;S.cycles.max_bounces=6;S.cycles.use_denoising=True;S.render.resolution_x=W;S.render.resolution_y=H_;S.render.resolution_percentage=100;S.cycles.transparent_max_bounces=16;S.render.use_compositing=False;S.render.image_settings.file_format='PNG';S.render.filepath=OUT;bpy.ops.render.render(write_still=True);print('done',time.time()-t0)
