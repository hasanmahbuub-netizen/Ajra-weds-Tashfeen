from people import *
from scipy.spatial import cKDTree
import json
KEEP=['hips','spine1','spine2','chest','neck','head','eye.L','eye.R']+[f'{b}.{s}' for s in 'LR' for b in ['shoulder','upperarm','forearm','forearmtw','hand','thigh','shin','foot','toe']+[f'f{i}{j}' for i in range(1,6) for j in(1,2,3)]]
SRC={'hips':('root','spine05'),'spine1':('spine05','spine03'),'spine2':('spine03','spine01'),'chest':('spine01','neck01'),'neck':('neck01','head'),'head':('head',None)}
for s in 'LR':
    SRC.update({f'eye.{s}':(f'eye.{s}',None),f'shoulder.{s}':(f'clavicle.{s}',f'upperarm01.{s}'),f'upperarm.{s}':(f'upperarm01.{s}',f'lowerarm01.{s}'),f'forearm.{s}':(f'lowerarm01.{s}',f'wrist.{s}'),f'forearmtw.{s}':(f'lowerarm02.{s}',f'wrist.{s}'),
      f'hand.{s}':(f'wrist.{s}',f'finger3-1.{s}'),f'thigh.{s}':(f'upperleg01.{s}',f'lowerleg01.{s}'),f'shin.{s}':(f'lowerleg01.{s}',f'foot.{s}'),f'foot.{s}':(f'foot.{s}',f'toe3-1.{s}'),f'toe.{s}':(f'toe3-1.{s}',None)})
    for i in range(1,6):
        for j in(1,2,3): SRC[f'f{i}{j}.{s}']=(f'finger{i}-{j}.{s}',f'finger{i}-{j+1}.{s}' if j<3 else None)
PAR={'hips':None,'spine1':'hips','spine2':'spine1','chest':'spine2','neck':'chest','head':'neck'}
for s in 'LR':
    PAR.update({f'eye.{s}':'head',f'shoulder.{s}':'chest',f'upperarm.{s}':f'shoulder.{s}',f'forearm.{s}':f'upperarm.{s}',f'forearmtw.{s}':f'forearm.{s}',f'hand.{s}':f'forearm.{s}',f'thigh.{s}':'hips',f'shin.{s}':f'thigh.{s}',f'foot.{s}':f'shin.{s}',f'toe.{s}':f'foot.{s}'})
    for i in range(1,6):
        for j in(1,2,3): PAR[f'f{i}{j}.{s}']=f'hand.{s}' if j==1 else f'f{i}{j-1}.{s}'
def mapbone(n,J):
    direct={'root':'hips','spine05':'hips','spine04':'spine1','spine03':'spine1','spine02':'spine2','spine01':'chest','lowerarm01':'forearm','lowerarm02':'forearmtw','wrist':'hand'}
    b,_,s=n.partition('.');s=('.'+s) if s else ''
    if b in direct: return direct[b]+(s if direct[b] in('forearm','forearmtw','hand') else '')
    if b.startswith('neck'): return 'neck'
    if b.startswith('pelvis'): return 'hips'
    if b.startswith('breast'): return 'chest'
    if b in('clavicle','shoulder01'): return 'shoulder'+s
    if b.startswith('upperarm'): return 'upperarm'+s
    if b.startswith('upperleg'): return 'thigh'+s
    if b.startswith('lowerleg'): return 'shin'+s
    if b.startswith('toe'): return 'toe'+s
    if b=='foot': return 'foot'+s
    if b=='eye': return 'eye'+s
    if b.startswith('metacarpal'): return 'hand'+s
    if b.startswith('finger'): return f'f{b[6]}{b[8]}'+s
    return 'head'
class Rig:
    def __init__(s,B,col,hairchains=None):
        s.B=B;J=B.J;Jp=lambda n:B.V[J['joints'][n]].mean(0);s.names=list(KEEP);W=np.zeros((19158,len(KEEP)),np.float32)
        ww=json.load(open(D+'rigs/default_weights.mhw'))['weights']
        for b,l in ww.items():
            k=KEEP.index(mapbone(b,J));l=np.array(l)
            if len(l): np.add.at(W[:,k],l[:,0].astype(int),l[:,1])
        W/=W.sum(1,keepdims=True).clip(1e-6);s.W=W
        s.H={};s.T={}
        for b in KEEP:
            a,c=SRC[b];bb=J['bones'][a];h=Jp(bb['head']);t=Jp(J['bones'][c]['head']) if c else Jp(bb['tail'])
            if b=='head': t=h+np.array([0,0,.2])
            if b.startswith('eye'): h=B.eye*[1 if b[-1]=='L' else -1,1,1];t=h+np.array([0,-.05,0])
            if b in('hips','spine1','spine2','chest','neck'): h=h*[0,1,1];t=t*[0,1,1]
            s.H[b]=h;s.T[b]=t
        for d in 'LR': s.H['forearmtw.'+d]=(s.H['forearm.'+d]+s.H['hand.'+d])/2;s.T['forearmtw.'+d]=s.H['hand.'+d]
        for ch,pts in (hairchains or {}).items():
            for i in range(len(pts)-1):
                n=f'{ch}{i+1}';s.names.append(n);PAR[n]='head' if i==0 else f'{ch}{i}';s.H[n]=np.array(pts[i]);s.T[n]=np.array(pts[i+1])
        a=bpy.data.armatures.new(B.spec['name']+'_rig');s.o=link(bpy.data.objects.new(B.spec['name']+'_rig',a),col);bpy.context.view_layer.objects.active=s.o;bpy.ops.object.mode_set(mode='EDIT')
        for b in s.names:
            e=a.edit_bones.new(b);e.head=s.H[b];e.tail=s.T[b];e.use_deform=True
            if PAR[b]: e.parent=a.edit_bones[PAR[b]]
            # roll: local Z faces the front for limbs
            e.align_roll(Vector((0,-1,0)) if abs((e.tail-e.head).normalized().y)<.8 else Vector((0,0,1)))
        bpy.ops.object.mode_set(mode='OBJECT');a.display_type='STICK';s.o.show_in_front=True
        s.kd=cKDTree(B.V[B.idx['body']]);s.bw=W[B.idx['body']]
    def weights(s,P,k=6):
        d,i=s.kd.query(P,k);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True);return (s.bw[i]*w[...,None]).sum(1)
    def skin(s,o,W=None,bone=None,first=False):
        n=len(o.data.vertices)
        if bone: g=o.vertex_groups.new(name=bone);g.add(range(n),1,'REPLACE')
        else:
            W=np.where(W<.01,0,W);W=W/W.sum(1,keepdims=True)
            for k in np.where(W.max(0)>0)[0]:
                g=o.vertex_groups.new(name=s.names[k]);idx=np.where(W[:,k]>0)[0];q=np.round(W[idx,k],3)
                for v in np.unique(q): g.add(idx[q==v].tolist(),float(v),'REPLACE')
        m=o.modifiers.new('Armature','ARMATURE');m.object=s.o;o.parent=s.o
        if first or True:
            while o.modifiers[0]!=m: o.modifiers.move(len(o.modifiers)-1,0) if o.modifiers.find('Armature')==len(o.modifiers)-1 else o.modifiers.move(o.modifiers.find('Armature'),o.modifiers.find('Armature')-1)
def co(o):
    P=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',P);return P.reshape(-1,3)
def edges(o):
    E=np.empty(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',E);return E.reshape(-1,2)
def lapl(X,E,n,f=.6,mask=None):
    deg=np.bincount(E.ravel(),minlength=len(X)).clip(1)[:,None];X=X.copy()
    for _ in range(n):
        m=np.zeros_like(X);np.add.at(m,E[:,0],X[E[:,1]]);np.add.at(m,E[:,1],X[E[:,0]]);d=(m/deg-X)*f;X+=d if mask is None else d*mask[:,None]
    return X
def vnormals(V,F):
    n=np.zeros_like(V);F=np.array([f if len(f)==4 else list(f)+[f[-1]] for f in F]);a,b,c,d=(V[F[:,i]] for i in range(4));fn=np.cross(c-a,d-b)
    for i in range(4): np.add.at(n,F[:,i],fn)
    return N(n)
