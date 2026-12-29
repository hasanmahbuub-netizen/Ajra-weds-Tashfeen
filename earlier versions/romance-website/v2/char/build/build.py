import sys;sys.path.insert(0,'/tmp/c')
from dress import *;from spec import *;from moves import *;from simkeys import simulate;import time
def make(which,S=2048,only=None,clothes=True):
    aj=which=='A';sp=AJ if aj else TA;c=bpy.data.collections.new(sp['name']);bpy.context.scene.collection.children.link(c);t=time.time()
    B=Body(sp);E=B.eye
    if aj:
        hb=E[2]-.045;hy=.0;ch={}
        for n,x,y in(('hairL',.088,-.035),('hairR',-.088,-.035),('hairB',0,.075)):
            ch[n]=[[x,B.V[B.idx['body']][:,1].mean()*0+y-.055,hb-k*.075] for k in range(4)]
    else: ch=None
    R=Rig(B,c,ch);T=Tailor(R);G={}
    if clothes: G=(ajra if aj else tash)(T)
    coll=None
    h=Head(B,c,{}) if 0 else None
    if aj and clothes:
        V,F=G['kurta_g'];kb=BVHTree.FromPolygons((V+vnormals(V,F)*.004).tolist(),F);ids,f,_=B.faces('body');bb=BVHTree.FromPolygons(B.V[ids].tolist(),f)
        def coll(p):
            best=None
            for bv in(bb,kb):
                q,n,_,d=bv.find_nearest(Vector(p))
                if q is None: continue
                q=np.array(q);n=np.array(n);s=np.dot(p-q,n);v=(q,(n if s<0 or d<1e-5 else N(p-q)),(-d if s<0 and d<.04 else d))
                if best is None or v[2]<best[2]:best=v
            return best
    h=head(B,c,S,bodycoll=coll);R.head=h
    # skin: hide what the clothes cover
    o=h.body;R.skin(o,R.W[h.bids])
    if clothes:
        nb=R.H['neck'];ar=T.arm;t_,_,_=T.armt(T.V);cov=np.ones(len(T.V),bool)
        cov&=~(T.V[:,2]>nb[2]-(.14 if aj else .07));cov|=(ar>.5)&(t_<(1.45 if aj else 1.75))&(ar>.8);cov&=~((ar>.5)&(t_>(1.45 if aj else 1.75)));cov&=~(T.V[:,2]<(.17 if aj else .02))
        g=o.vertex_groups.new(name='covered');g.add(np.where(cov)[0].tolist(),1,'REPLACE');m=o.modifiers.new('Mask','MASK');m.vertex_group='covered';m.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
    for q in h.parts[1:]+h.extra: R.skin(q,bone='head')
    for q,d in zip(h.eyes,'LR'): R.skin(q,bone='eye.'+d)
    for q in h.hairs:
        if aj:
            P=co(q);W=np.zeros((len(P),len(R.names)));z0=E[2]-.045;s=np.clip((z0-P[:,2])/.075,0,3.0);az=np.degrees(np.arctan2(P[:,0],-(P[:,1]-h.hc[1])));bk=smooth(75,125,np.abs(az));fl=1-bk;l=(P[:,0]>0)*1.
            sg=[np.clip(1-np.abs(s-k),0,1) if k<3 else np.clip(s-2,0,1) for k in range(4)];ix=lambda b:R.names.index(b);W[:,ix('head')]=np.where(s<=0,1,sg[0])
            for k in(1,2,3):
                W[:,ix(f'hairL{k}')]=sg[k]*fl*l;W[:,ix(f'hairR{k}')]=sg[k]*fl*(1-l);W[:,ix(f'hairB{k}')]=sg[k]*bk
            # follow the chest a little near the shoulders so hair does not sink in
            R.skin(q,W)
            # shape key "tuck": the hair beside the face is swept back toward the ear, for profile shots
            ye=h.hc[1]+.004;front=np.clip(ye-P[:,1],0,None);w=smooth(E[2]+.075,E[2]+.005,P[:,2])*smooth(.0,.02,front)*smooth(.018,.05,np.abs(P[:,0]));D=P.copy();D[:,1]=P[:,1]+front*.66*w
            for i in np.where(w>.01)[0]:
                if D[i,2]>E[2]-.16:
                    cn,nn,_,_=h.near(D[i]);s_=float(np.dot(D[i]-cn,nn));m_=.0045+.35*max(0,abs(P[i,0])-abs(cn[0]))*0
                    if s_<m_: D[i]=D[i]+nn*(m_-s_)*w[i]
            q.shape_key_add(name='Basis');q.shape_key_add(name='tuck').data.foreach_set('co',D.ravel());q.data.shape_keys.key_blocks[1].value=0
        else: R.skin(q,bone='head')
    prep(R);drive(R,[q for q in c.objects if q.type=='MESH']);R.moves=mk(R)
    if clothes and hasattr(T,'sim') and '--nosim' not in sys.argv: simulate(R,T,JOBS);print('sim',round(time.time()-t,1))
    for n,(fn,k,lp) in R.moves.items():
        if only is None or any(n.endswith(x) for x in only): bake(R,n,fn,k,lp)
    print(which,'built',round(time.time()-t,1));R.G=G;R.col=c;return R
JOBS=[a[2:].split(',') for a in sys.argv if a.startswith('j=')];JOBS=JOBS[0] if JOBS else ('walk','sit','chair','stand')
if __name__=='__main__':
    w=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=24
    R=make(w,int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 1024)
    if '--simonly' in sys.argv: sys.exit()
    if w=='T':
        for o in R.G['coat']: o.hide_render=o.hide_viewport=True
    bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/c/{w}.blend');print('polys',sum(len(o.data.polygons) for o in R.col.objects if o.type=='MESH'))
