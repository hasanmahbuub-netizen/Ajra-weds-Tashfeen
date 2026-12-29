"""Drawn cartoon faces. Each expression is one transparent picture laid onto the smooth head, so an expression changes by swapping the picture.
Units are the head's own (about 1 cm); x to the character's left (+x), z up. Picture covers x -10..10, z -14..6."""
import numpy as np,sys
from PIL import Image,ImageDraw
X0,Z1,SPAN=-10.,6.,20.
INK=(38,24,22);WHITE=(252,249,243)
E=lambda **k:dict(dict(open=1.,low=0.,gx=0.,gz=0.,brow=0.,tilt=0.,arch=1.,mouth='smile',shut=None,skew=0.),**k)
EXPR=dict(
 smile=E(),
 blink=E(shut='down',brow=-.1),
 glance=E(gx=.42,gz=-.05,open=.86,low=.12,brow=.15,mouth='side',skew=1),
 laugh=E(shut='up',brow=.75,mouth='open'),
 wonder=E(open=1.12,brow=.95,gz=.18,mouth='small'),
 cheeky=E(open=.72,low=.18,gx=.35,brow=.1,tilt=.0,mouth='side',skew=1,lift=.8))
def spl(P,n=60):
    from scipy.interpolate import splprep,splev
    P=np.array(P,float);t,_=splprep(P.T,s=0,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
class Pic:
    def __init__(s,px=2048,ss=2):s.n=px*ss;s.px=px;s.k=s.n/SPAN;s.im=Image.new('RGBA',(s.n,s.n),INK+(0,))
    def P(s,Q):Q=np.asarray(Q,float);return [((x-X0)*s.k,(Z1-z)*s.k) for x,z in Q]
    def mask(s,Q):m=Image.new('L',s.im.size,0);ImageDraw.Draw(m).polygon(s.P(Q),fill=255);return m
    def fill(s,Q,c,clip=None):
        m=s.mask(Q)
        if clip is not None:
            from PIL import ImageChops
            m=ImageChops.multiply(m,clip)
        s.put(m,c)
    def put(s,m,c):s.im.paste(Image.new('RGBA',s.im.size,tuple(c)+(255,)),(0,0),m)
    def stroke(s,Q,w,c=INK,taper=(.25,.25),clip=None):
        Q=np.asarray(Q,float);n=len(Q);d=np.gradient(Q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;N=np.c_[-d[:,1],d[:,0]];t=np.linspace(0,1,n);a,b=taper
        W=w/2*np.minimum(1,.25+.75*np.sqrt(np.clip(t/max(a,1e-6),0,1)))*np.minimum(1,.25+.75*np.sqrt(np.clip((1-t)/max(b,1e-6),0,1)))
        s.fill(np.r_[Q+N*W[:,None],(Q-N*W[:,None])[::-1]],c,clip)
        for i in(0,-1):s.disc(Q[i],W[i],c)
    def disc(s,c,r,col,clip=None,ry=None):a=np.linspace(0,2*np.pi,80);s.fill(np.c_[c[0]+r*np.cos(a),c[1]+(ry or r)*np.sin(a)],col,clip)
    def save(s,p):s.im.resize((s.px,s.px),Image.LANCZOS).save(p)
def draw(who,name,out,eyes):
    """eyes: (half distance, height)"""
    p=Pic();e=dict(EXPR[name]);A=who=='ajra';e['gx']*=1 if A else -1      # each glances toward the other
    ex,ez=eyes;a,b=(1.95,1.95) if A else (1.88,1.86);br=(54,31,26) if A else (30,23,22);iris=(74,42,28) if A else (58,35,26);lidw=.44 if A else .40
    for s in(-1,1):
        c=np.array([s*ex,ez]);o=s                                      # o: outward direction
        W=lambda q:np.array([[c[0]+o*x*a,c[1]+z*b] for x,z in q])
        if e['shut']:
            q=[(-1,-.05),(-.5,-.42),(.1,-.52),(.65,-.36),(1.08,.02)] if e['shut']=='down' else [(-1,-.42),(-.55,.12),(0,.34),(.55,.14),(1.05,-.40)]
            L=spl(W(q));p.stroke(L,lidw*1.05,taper=(.3,.2))
            if A and e['shut']=='down':
                for t,dx,dz in((.98,.42,-.10),(.84,.34,-.34),(.68,.18,-.42)):v=L[int(t*59)];p.stroke(spl([v,v+[o*dx*.55*a*.6,dz*.6*b*.6],v+[o*dx*a*.6,dz*b*.7]],12),.20,taper=(.01,.9))
        else:
            top=.92*e['open'];lo=-.92+e['low']*.9
            if not A:top*=.90
            up=spl(W([(-1,-.12),(-.62,top*.72),(0,top),(.6,top*.80),(1.04,.10)]));dn=spl(W([(1.04,.10),(.62,lo*.78),(0,lo),(-.6,lo*.70),(-1,-.12)]))
            sh=np.r_[up,dn];clip=p.mask(sh);p.put(clip,WHITE)
            r=1.22 if A else 1.16;g=c+[e['gx']*a*.62,e['gz']*b+(.02 if A else -.02)]
            p.disc(g,r,iris,clip);p.disc(g+[0,-r*.32],r*.70,tuple(int(v*1.55) for v in iris),clip,ry=r*.55);p.disc(g+[0,.05],r*.60,(20,12,12),clip)
            sd=up.copy();sd[:,1]-=.30;p.fill(np.r_[up,sd[::-1]],tuple(int(v*.80) for v in(224,206,198)),clip) if 0 else None
            p.disc(g+[-.38*r,.42*r],r*.29,(255,255,255),clip);p.disc(g+[.40*r,-.36*r],r*.13,(255,240,225),clip)
            p.stroke(up,lidw,taper=(.35,.08));p.stroke(dn[8:40],.11,taper=(.4,.5))
            if A:
                for t,dx,dz in((1.,.62,.36),(.90,.46,.46)):v=up[int(t*59)];p.stroke(spl([v,v+[o*dx*.6,dz*.35],v+[o*dx,dz]],14),.27,taper=(.01,.9))
        # brow
        lift=e['brow']+(e.get('lift',0) if s==1 else 0);bz=(ez+b+(1.0 if A else 1.32)+lift*.85);bw=1.85 if A else 2.05
        q=spl([(c[0]+o*x*bw,bz+z+e['tilt']*o*0) for x,z in ((-1.0,-.12),(-.35,.30*e['arch']),(.35,.42*e['arch']),(1.08,-.16))]);p.stroke(q,.40 if A else .66,br,taper=(.25,.75) if A else (.12,.6))
    # nose: one small line, mouth: one clean line
    nz=ez-3.35 if A else ez-3.7
    p.stroke(spl([(.12,nz+.80),(.80,nz+.05),(.54,nz-.42),(-.16,nz-.44)] if not A else [(-.42,nz),(.0,nz-.26),(.44,nz+.02)],40),.26 if A else .34,taper=(.5,.3))
    mz=ez-(6.0 if A else 6.6);lip=(150,52,50) if A else (92,44,38);k=e['mouth'];mw=1.75 if A else 2.15
    if k=='smile':
        L=spl([(-mw,mz+.42),(-mw*.5,mz-.12),(.1,mz-.30),(mw*.6,mz-.06),(mw,mz+.50)]);p.stroke(L,.36,lip,taper=(.25,.25))
        for s in(-1,1):v=L[0 if s<0 else -1];p.stroke(spl([v+[s*-.10,.24],v+[s*.12,.02],v+[s*.06,-.24]],14),.20,lip,taper=(.4,.4))
    if k=='side':
        L=spl([(-mw*.75,mz+.02),(-.3,mz-.24),(mw*.55,mz-.02),(mw*1.02,mz+.62)]);p.stroke(L,.36,lip,taper=(.35,.2));v=L[-1];p.stroke(spl([v+[-.16,.20],v+[.10,.04],v+[.10,-.24]],14),.20,lip,taper=(.4,.4))
    if k=='small':p.disc((0,mz-.05),.62,lip,ry=.74);p.disc((0,mz-.12),.40,(70,18,22),ry=.50)
    if k=='open':
        m=mw*1.12;up=spl([(-m,mz+.55),(-m*.5,mz+.36),(0,mz+.30),(m*.5,mz+.36),(m,mz+.55)]);dn=spl([(m,mz+.55),(m*.72,mz-.85),(0,mz-1.62),(-m*.72,mz-.85),(-m,mz+.55)]);sh=np.r_[up,dn];cl=p.mask(sh);p.put(cl,(92,24,28));p.disc((0,mz-1.75),1.25,(222,104,98),cl,ry=.95);t=up.copy();t[:,1]-=.50;p.fill(np.r_[up,t[::-1]],WHITE,cl);p.stroke(np.r_[up,dn],.24,lip,taper=(.01,.01))
    p.save(out)
def lay(who,o,m,eyes,name):
    """put the drawing on the head: a flat projection from the front, over the skin colour"""
    import bpy
    f=f'/tmp/d/face_{who}_{name}.png';draw(who,name,f,eyes);me=o.data;co=np.array([v.co for v in me.vertices])/.01
    vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);uv=me.uv_layers.new(name='face');uv.data.foreach_set('uv',np.c_[(co[vi,0]-X0)/SPAN,(co[vi,2]-(Z1-SPAN))/SPAN].astype(np.float32).ravel())
    a=me.attributes.new('front','FLOAT','POINT');a.data.foreach_set('value',(co[:,1]<0).astype(np.float32));t=m.node_tree;p=t.nodes['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket
    u=t.nodes.new('ShaderNodeUVMap');u.uv_map='face';im=t.nodes.new('ShaderNodeTexImage');im.name='FACE';im.image=bpy.data.images.load(f);im.extension='CLIP';t.links.new(u.outputs[0],im.inputs[0]);im.image.alpha_mode='STRAIGHT'
    fr=t.nodes.new('ShaderNodeAttribute');fr.attribute_name='front';mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';t.links.new(im.outputs['Alpha'],mu.inputs[0]);t.links.new(fr.outputs['Fac'],mu.inputs[1])
    mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';t.links.new(mu.outputs[0],mx.inputs[0]);t.links.new(src,mx.inputs[6]);t.links.new(im.outputs['Color'],mx.inputs[7]);t.links.new(mx.outputs[2],p.inputs['Base Color'])
    ss=t.nodes.new('ShaderNodeMath');ss.operation='MULTIPLY_ADD';ss.inputs[1].default_value=-p.inputs['Subsurface Weight'].default_value;ss.inputs[2].default_value=p.inputs['Subsurface Weight'].default_value;t.links.new(mu.outputs[0],ss.inputs[0]);t.links.new(ss.outputs[0],p.inputs['Subsurface Weight'])
if __name__=='__main__':
    S=Image.new('RGB',(6*330,2*400),(230,228,224))
    for j,w in enumerate(('ajra','tash')):
        for i,n in enumerate(EXPR):
            draw(w,n,f'/tmp/d/f_{w}.png',(3.7,-1.2) if w=='ajra' else (3.5,-1.4));q=Image.open(f'/tmp/d/f_{w}.png').resize((400,400));b=Image.new('RGB',(400,400),(222,166,130) if w=='ajra' else (190,138,108));b.paste(q,(0,0),q);S.paste(b.crop((35,0,365,400)),(i*330,j*400))
    S.save('/tmp/d/faces.jpg',quality=90)
