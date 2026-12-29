exec(open('/root/b/doll.py').read())
import os
W,HH,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);FR=[int(x) for x in sys.argv[4].split(',')] if ',' in sys.argv[4] or sys.argv[4].isdigit() else list(range(*map(int,sys.argv[4].split(':'))));OUT=sys.argv[5]
hr,hH,hB=hero();kr,kH,kB=kitty()
# kitten: sitting, legs forward, paws in her lap, reaching a little
for s in(-1,1):
    arm(f'kl{s}',[WHITE],(s*.15,-.12,.09),(s*.22,-.50,.02),.115,.125,(0,0,.02),kB)
kaR=empty('kaR',kB);kaR.location=(.24,-.06,.50);arm('ka1',[PINK,WHITE],(0,0,0),(.09,-.33,-.04),.085,.095,(.02,0,-.03),kaR,lambda u,v:1 if v>.55 else 0)
kaL=empty('kaL',kB);kaL.location=(-.24,-.06,.50);arm('ka2',[PINK,WHITE],(0,0,0),(-.07,-.24,-.20),.085,.095,(-.03,0,0),kaL,lambda u,v:1 if v>.55 else 0)
cord('kt',[[(0,.24,.12),(.10,.42,.10),(.22,.50,.22),(.18,.52,.36)]],WHITE,.05,kB)
# hero: legs up on the thread, one arm down with a marigold
for s in(-1,1):arm(f'hl{s}',[BLUE,RED],(s*.12,0,.06),(s*.09,-.05,-.40),.095,.10,(s*.07,-.09,0),hB,lambda u,v:1 if v>.55 else 0)
haR=empty('haR',hB);haR.location=(.24,-.04,.50);arm('ha1',[RED],(0,0,0),(.08,-.34,.10),.08,.09,(.02,0,.03),haR)
haL=empty('haL',hB);haL.location=(-.24,-.04,.50);arm('ha2',[RED],(0,0,0),(-.22,-.16,.16),.08,.09,(-.02,0,.02),haL)
ORG=yarn('org',(.90,.22,.015));GRN=yarn('grn',(.05,.20,.04))
fl=empty('fl',kaR);fl.location=(.10,-.42,.07);fl.rotation_euler=(.35,.15,0);fl.scale=(1.35,1.35,1.35)
pet=[]
for k,(r,n) in enumerate(((.035,6),(.065,10),(.095,14),(.12,17))):
    for i in range(n):a=2*math.pi*(i+.5*(k%2))/n;z=.07-k*.022;c=(math.cos(a),math.sin(a));pet.append([(c[0]*r*.4,c[1]*r*.4,z-.02),(c[0]*r-c[1]*.016,c[1]*r+c[0]*.016,z+.02),(c[0]*(r+.012),c[1]*(r+.012),z+.012),(c[0]*r+c[1]*.016,c[1]*r-c[0]*.016,z+.02),(c[0]*r*.4,c[1]*r*.4,z-.02)])
o=strands('mari',pet,ORG,.0135);o.parent=fl;cord('stem',[[(0,0,.03),(.0,.01,-.08),(.02,.02,-.19)]],GRN,.014,fl)
# pillar of the rooftop, brick and stone
def box(n,c,d,m,bv=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.name=n;o.scale=d;bpy.ops.object.transform_apply(scale=True);b=o.modifiers.new('b','BEVEL');b.width=bv;b.segments=3;o.data.materials.append(m)
    return o
st=bpy.data.materials.new('stone');st.use_nodes=True;n=st.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.8;tx=n.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=9;tx.inputs['Detail'].default_value=8;rp=n.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.30,.24,.20,1);rp.color_ramp.elements[1].color=(.52,.44,.37,1);rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[1].position=.65;tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],tx.inputs['Vector']);n.links.new(tx.outputs['Fac'],rp.inputs['Fac']);n.links.new(rp.outputs['Color'],b.inputs['Base Color']);bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;n.links.new(tx.outputs['Fac'],bp.inputs['Height']);n.links.new(bp.outputs['Normal'],b.inputs['Normal'])
box('cap',(.16,.1,-.09),(2.5,1.7,.18),st,.035)
bk=[]
for i in range(3):
    m=bpy.data.materials.new(f'bk{i}');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=((.36,.115,.07,1),(.42,.15,.09,1),(.29,.085,.055,1))[i];q.inputs['Roughness'].default_value=.88;bk.append(m)
random.seed(2)
for r in range(16):
    z=-.18-.06-r*.115
    for k in range(-5,6):
        x=.16+(k+.5*(r%2))*.235
        if abs(x-.16)>1.05:continue
        box('br',(x,-.60+random.uniform(-.006,.006),z),(.222,.2,.10),random.choice(bk),.008)
box('mort',(.16,.1,-1.2),(2.2,1.34,2.04),st,.01)
# small lights wound over the edge
gl=bpy.data.materials.new('gl');gl.use_nodes=True;q=gl.node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(1.,.55,.20,1);q.inputs['Emission Strength'].default_value=14;q.inputs['Base Color'].default_value=(1,.6,.3,1)
wp=[(.16+x,-.78,-.12-.13*abs(math.sin(x*2.6+.5))) for x in np.linspace(-1.28,1.28,60)];wr=strands('wire',[wp],BLACK,.007)
for i in range(2,60,7):
    p=wp[i];bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=.026,location=(p[0],p[1]-.012,p[2]-.03));bpy.context.object.scale=(1,1,1.35);bpy.context.object.data.materials.append(gl);bpy.context.object.visible_shadow=False
    if i%2==0:
        l=bpy.data.lights.new('b','POINT');l.energy=1.6;l.color=(1.,.56,.24);l.shadow_soft_size=.05;lo=bpy.data.objects.new('b',l);lo.location=(p[0],p[1]-.09,p[2]);S.collection.objects.link(lo)
# light: a lantern glow in front, the moon behind, the painted night all round
def area(loc,to,size,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
area((-2.6,-3.6,2.2),(.1,0,.9),1.6,120,(1.,.70,.44));area((2.8,2.6,3.4),(.3,0,1.1),1.2,230,(.50,.66,1.));area((-3.,2.2,1.8),(0,0,1),1.,80,(.62,.55,1.));area((3.4,-2.6,.6),(.4,0,1.1),2.,34,(1.,.52,.56))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;n=w.node_tree;e=n.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/root/b/env_night.png');n.links.new(e.outputs['Color'],n.nodes['Background'].inputs['Color']);n.nodes['Background'].inputs['Strength'].default_value=.9
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
VH=4.6;D=15.;co.location=(.22,-D,1.45);tgt=Vector((.22,0,-1.25+VH/2));co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler();cam.sensor_fit='VERTICAL';cam.angle_y=2*math.atan(VH/2/D);cam.dof.use_dof=False
thread=[None]
ez=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
def pose(f):
    """0..27 he comes down on his thread; 28..43 they stay, breathing, and the last frame meets the first of the loop"""
    d=1-(1-min(1,f/25))**2.6;loop=max(0,f-27)/16*2*math.pi;near=ez(19,27,f)
    sway=.16*(1-d)*math.sin(f*.55)+.012*math.sin(loop)
    z=3.55*(1-d);kr.rotation_euler=(0,0,math.radians(47));kr.location=(-.40,0,0)
    kH.rotation_euler=(math.radians(-24*(1-ez(6,24,f))-3-1.2*math.sin(loop)),math.radians(-6*near+1.5*math.sin(loop+1)),0)
    kaR.rotation_euler=(math.radians(-6+10*near+3*math.sin(loop+.6)),0,math.radians(6*near));kaL.rotation_euler=(math.radians(-4*near),0,0)
    # hanging upside down, facing her
    hr.rotation_euler=(math.pi,0,0);hang=empty_h;hang.rotation_euler=(0,sway,math.radians(126+20*(1-d)*math.sin(f*.33)));hang.location=(.86-.055*near,-.10,1.98+z)
    hr.location=(0,0,0);hH.rotation_euler=(math.radians(7-5*near+1.5*math.sin(loop+2)),0,math.radians(3*math.sin(loop)))
    haR.rotation_euler=(math.radians(-14+10*near+4*math.sin(loop+1.4)),0,0);haL.rotation_euler=(math.radians(8*(1-near)),0,math.radians(-10))
    if thread[0]:bpy.data.objects.remove(thread[0],do_unlink=True)
    thread[0]=cord('thread',[[(0,.0,.30),(.02,-.03,.42),(0,0,.60),(0,0,6.)]],WHITE,.017,hang)
empty_h=empty('hang');hr.parent=empty_h
R=S.render;R.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03;S.cycles.max_bounces=5;R.film_transparent=True;R.resolution_x=W;R.resolution_y=HH;R.image_settings.file_format='PNG';R.image_settings.color_mode='RGBA';R.image_settings.compression=15;R.use_persistent_data=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=1.0;os.makedirs(OUT,exist_ok=True)
import time
for f in FR:
    if os.path.exists(f'{OUT}/{f:02d}.png') and len(FR)>4:continue
    z=time.time();pose(f);R.filepath=f'{OUT}/{f:02d}.png';bpy.ops.render.render(write_still=True);print('OK',f,round(time.time()-z,1),flush=True)
