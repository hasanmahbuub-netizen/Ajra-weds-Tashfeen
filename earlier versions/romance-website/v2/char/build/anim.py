from body import *
from mathutils import Matrix,Quaternion
A3=np.array
def Rx(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return A3([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return A3([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return A3([[c,-s,0],[s,c,0],[0,0,1]])
def Rax(ax,deg): return A3(Quaternion(Vector(ax),math.radians(deg)).to_matrix())
def frame(d,p): d=N(A3(d,float));p=A3(p,float);p=N(p-d*(p@d));return np.stack([d,p,np.cross(d,p)],1)
def ease(a,b,t): return float(smooth(a,b,np.array(float(t))))
# Conventions: x + = character's left; -y = forward; Rx(+a) leans FORWARD?  (Rx(+) moves +z toward -y... z->-y) yes: forward
class Pose:
    def __init__(s,R):
        s.R=R;s.H=R.H;s.T=R.T;s.d={};s.p={};s.face={};s.hipoff=np.zeros(3);s.rot={}
        s.fing={'L':[22]*5,'R':[22]*5}
        s.arms={};s.legs={};s.eyes=(0,0)
    def fkpos(s,b,par): return s.p[par]+s.d[par]@(s.H[b]-s.H[par])
    def torso(s,hips=np.eye(3),sp1=np.eye(3),sp2=np.eye(3),chest=np.eye(3),neck=np.eye(3),head=np.eye(3)):
        s.d['hips']=hips;s.p['hips']=s.H['hips']+s.hipoff
        for b,p,r in(('spine1','hips',sp1),('spine2','spine1',sp2),('chest','spine2',chest),('neck','chest',neck),('head','neck',head)): s.d[b]=s.d[p]@r;s.p[b]=s.fkpos(b,p)
        for d in 'LR': s.d['eye.'+d]=s.d['head']@Rz(s.eyes[0])@Rx(s.eyes[1]);s.p['eye.'+d]=s.fkpos('eye.'+d,'head')
    def two(s,up,lo,end,par,target,pole,restpole,sh=None):
        s.d.setdefault(par,np.eye(3));a=s.fkpos(up,par);l1=np.linalg.norm(s.H[lo]-s.H[up]);l2=np.linalg.norm(s.H[end]-s.H[lo]);v=A3(target)-a;D=np.linalg.norm(v)
        D2=min(D,(l1+l2)*.9985);D2=max(D2,abs(l1-l2)*1.05);v=v/D;ca=(l1*l1+D2*D2-l2*l2)/(2*l1*D2);sa=math.sqrt(max(0,1-ca*ca));p=N(A3(pole,float)-v*(A3(pole)@v));k=a+v*l1*ca+p*l1*sa;e=a+v*D2
        # one hinge plane for both bones, at rest and posed
        rp=A3(restpole,float);u0=N(s.H[lo]-s.H[up]);w0=N(s.H[end]-s.H[lo]);u1=N(k-a);w1=N(e-k)
        s.d[up]=frame(u1,p+u1*0)@frame(u0,rp).T;s.d[lo]=frame(w1,p)@frame(w0,rp).T;s.p[up]=a;s.p[lo]=k;s.p[end]=e
    def shoulder(s,d,r=np.eye(3)): b='shoulder.'+d;s.d[b]=s.d['chest']@r;s.p[b]=s.fkpos(b,'chest')
    def arm(s,d,target,pole,fd,pn,curl=22,spread=0,thumb=12,sh=np.eye(3)):
        s.shoulder(d,sh);s.two('upperarm.'+d,'forearm.'+d,'hand.'+d,'shoulder.'+d,target,pole,[0,1,-.15]);s.hand(d,fd,pn,curl,spread,thumb)
    def armfk(s,d,ud,fdr,pole,fd=None,pn=None,curl=22,sh=np.eye(3),thumb=12):
        """directions of upper arm and forearm"""
        s.shoulder(d,sh);a=s.fkpos('upperarm.'+d,'shoulder.'+d);l1=np.linalg.norm(s.H['forearm.'+d]-s.H['upperarm.'+d]);l2=np.linalg.norm(s.H['hand.'+d]-s.H['forearm.'+d]);t=a+N(A3(ud,float))*l1+N(A3(fdr,float))*l2
        s.two('upperarm.'+d,'forearm.'+d,'hand.'+d,'shoulder.'+d,t,pole,[0,1,-.15]);s.hand(d,fdr if fd is None else fd,pn,curl,0,thumb)
    def hand(s,d,fd,pn,curl,spread=0,thumb=12):
        h='hand.'+d;sx=1 if d=='L' else -1;H=s.H;f0=N(H['f31.'+d]-H[h]);kn=N(H['f51.'+d]-H['f21.'+d]);p0=N(np.cross(f0,kn))*sx  # palm normal
        if s.R.palmsign.get(d) is None: s.R.palmsign[d]=1 if p0[2]<0 else -1
        p0=p0*s.R.palmsign[d];s.d[h]=frame(fd,pn)@frame(f0,p0).T
        f='forearm.'+d;ax=N(H[h]-H[f]);rel=s.d[f].T@s.d[h];q=Matrix(rel.tolist()).to_quaternion();tw=2*math.atan2(A3([q.x,q.y,q.z])@ax,q.w);tw=(tw+math.pi)%(2*math.pi)-math.pi
        s.d['forearmtw.'+d]=s.d[f]@Rax(ax,math.degrees(tw)*.5);s.p['forearmtw.'+d]=s.fkpos('forearmtw.'+d,f)
        c=curl if hasattr(curl,'__len__') else [curl]*4
        axc=N(np.cross(f0,p0))  # curling axis: fingers toward the palm
        for i in range(2,6):
            par=h
            for j in(1,2,3):
                b=f'f{i}{j}.{d}';a=c[i-2]*(.8,1.25,.8)[j-1];s.d[b]=s.d[par]@Rax(axc,a)@(Rax(p0,sx*s.R.palmsign[d]*spread*(i-3.4)) if j==1 else np.eye(3));s.p[b]=s.fkpos(b,par);par=b
        par=h;tax=N(np.cross(N(H['f12.'+d]-H['f11.'+d]),N(H['f31.'+d]-H['f11.'+d])))
        for j in(1,2,3): b=f'f1{j}.{d}';s.d[b]=s.d[par]@Rax(tax,thumb*(1,.8,1)[j-1]);s.p[b]=s.fkpos(b,par);par=b
    def leg(s,d,ank,pole,foot=np.eye(3),toe=np.eye(3)):
        s.two('thigh.'+d,'shin.'+d,'foot.'+d,'hips',ank,pole,[0,-1,0]);s.d['foot.'+d]=foot;s.p['foot.'+d]=s.p['foot.'+d];b='toe.'+d;s.d[b]=foot@toe;s.p[b]=s.fkpos(b,'foot.'+d)
    def basis(s):
        """rotation basis quaternions + root location, for the armature's bones"""
        out={};R=s.R
        for b in R.names:
            if b not in s.d: s.d[b]=s.d[PAR[b]];s.p[b]=s.fkpos(b,PAR[b])
            r=R.rest[b];p=PAR[b];dp=s.d[p] if p else np.eye(3);out[b]=r.T@dp.T@s.d[b]@r
        loc=R.rest['hips'].T@(s.p['hips']-s.H['hips']);return out,loc
FACE=['blink','smile','grin','open','browup','look_down','tuck']
def prep(R):
    R.rest={b.name:A3(b.matrix_local.to_3x3()) for b in R.o.data.bones};R.palmsign={}
    for b in R.o.pose.bones: b.rotation_mode='QUATERNION'
    h=R.o.pose.bones['head']
    for f in FACE: h[f]=0.0;h.id_properties_ui(f).update(min=-1.0,max=1.5,soft_min=0.0,soft_max=1.0)
def drive(R,objs):
    for o in objs:
        k=o.data.shape_keys
        if not k: continue
        for b in k.key_blocks[1:]:
            b.value=0;b.slider_max=1.5;b.slider_min=-1
            f=k.driver_add(f'key_blocks["{b.name}"].value');dr=f.driver;dr.type='AVERAGE';v=dr.variables.new();v.type='SINGLE_PROP';v.targets[0].id=R.o;v.targets[0].data_path=f'pose.bones["head"]["{b.name}"]'
CK={}
def bake(R,name,fn,n,loop=True,start=1):
    """fn(t in 0..1, frame) -> Pose. n frames per cycle; the frame n+1 equals frame 1 for loops"""
    old=bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    act=bpy.data.actions.new(name);act.use_fake_user=True;o=R.o
    if not o.animation_data:o.animation_data_create()
    o.animation_data.action=act;fr=np.arange(n+1);Q={b:[] for b in R.names};L=[];Fc={f:[] for f in FACE};PS=[]
    for i in fr:
        P=fn(i/n,i);PS.append(P)
    hairdyn(R,PS,loop)
    for P in PS:
        q,l=P.basis();L.append(l)
        for b,m in q.items():
            x=Matrix(m.tolist()).to_quaternion()
            if Q[b] and x.dot(Q[b][-1])<0: x.negate()
            Q[b].append(x)
        for f in FACE: Fc[f].append(P.face.get(f,0))
    def curve(path,idx,vals,grp):
        c=act.fcurve_ensure_for_datablock(o,path,index=idx,group_name=grp)
        vals=np.asarray(vals,float)
        if np.ptp(vals)<1e-5: fx=[start];vv=[vals[0]]
        else: fx=fr+start;vv=vals
        c.keyframe_points.add(len(fx));c.keyframe_points.foreach_set('co',np.stack([np.asarray(fx,float),np.asarray(vv,float)],1).ravel());c.keyframe_points.foreach_set('interpolation',[1]*len(fx));c.update()
        if loop: c.modifiers.new('CYCLES')
    for b in R.names:
        for k in range(4): curve(f'pose.bones["{b}"].rotation_quaternion',k,[q[k] for q in Q[b]],b)
    for k in range(3): curve('pose.bones["hips"].location',k,[l[k] for l in L],'hips')
    for f in FACE: curve(f'pose.bones["head"]["{f}"]',0,Fc[f],'face')
    for k,vals in clothcurves(R,name,n).items(): curve(f'pose.bones["hips"]["{k}"]',0,vals,'cloth')
    act.use_frame_range=True;act.frame_start=start;act.frame_end=start+n-(1 if loop else 0);act.use_cyclic=loop;return act
def clothcurves(R,name,n):
    ks=getattr(R,'ck',{});a=name.split('_',1)[1];out={}
    for k in ks:
        g,j=k.rsplit('_',1);v=np.zeros(n+1)
        if g=='ck_walk' and a in('walk','carry','walk_together'):
            m=ks[k];st=28//m;x=(np.arange(n+1)%28)/st;d=np.abs((x-int(j)+m/2)%m-m/2);v=np.clip(1-d,0,1)
        elif g=='ck_sit' and a in('sit_steps','sit_wave','look_up_smile','laugh'): v+=1
        elif g=='ck_chair' and a.startswith('sit_chair'): v+=1
        elif g=='ck_stand' and a in('idle_stand','wave','lean_together','meet'): v+=1
        out[k]=v
    return out
def hairdyn(R,PS,loop):
    ch={}
    for b in R.names:
        if b.startswith('hair'): ch.setdefault(b[:-1],[]).append(b)
    if not ch: return
    n=len(PS)-1
    for P in PS: P._R=P
    for c,bs in ch.items():
        bs=sorted(bs);ang=np.zeros((len(bs),3));vel=np.zeros((len(bs),3));prev=None
        it=(list(range(n))*4+[n]) if loop else [0]*30+list(range(n+1))
        for step,i in enumerate(it):
            P=PS[i];hd=P.d['head'];root=P.p['head']+hd@(R.H[bs[0]]-R.H['head']);tip=P.p['head']+hd@(R.T[bs[-1]]-R.H['head'])
            v=np.zeros(3) if prev is None or np.linalg.norm(tip-prev)>.12 else tip-prev;prev=tip
            # gravity: hanging direction should stay partly vertical
            down=N(R.T[bs[-1]]-R.H[bs[0]]);cur=hd@down;ideal=N(down*1.0);g=np.cross(cur,ideal)
            # do not push into the chest / shoulders: limit forward swing
            tgt_=g*.62
            for k in range(len(bs)):
                w=(k+1)/len(bs);drag=np.cross(N(cur),-v)*16*w
                acc=(tgt_*w*(.75 if c!='hairB' else .15)+drag-ang[k])*.16-vel[k]*.34;vel[k]+=acc;ang[k]+=vel[k];ang[k]=np.clip(ang[k],-.5,.5)
            if step>=len(it)-n-1:
                d=hd
                for k,b in enumerate(bs):
                    a=ang[k]-(ang[k-1] if k else 0);m=np.linalg.norm(a);d=(Rax(a/m,math.degrees(m)) if m>1e-6 else np.eye(3))@d
                    hb=getattr(P,'hairb',0)*(c!='hairB')
                    if hb and k<2: d=d@Rx(hb*(.6,.4)[k])
                    P.d[b]=d.copy();par=PAR[b];P.p[b]=P.fkpos(b,par)
        if loop:
            for b in bs: PS[n].d[b]=PS[0].d[b];PS[n].p[b]=PS[0].p[b]
