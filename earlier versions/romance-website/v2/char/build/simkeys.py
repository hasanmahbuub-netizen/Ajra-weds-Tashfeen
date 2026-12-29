from moves import *
from cloth import tmp,fe
def simulate(R,T,jobs=('walk','sit','chair','stand')):
    """real cloth simulation of the skirt over the moving legs, stored as shape keys in the rest pose"""
    sc=bpy.context.scene;R.ck={};res=[]
    B=R.B;hip=R.H['thigh.L'][2]
    for S in T.sim:
        S['off0']=S['off']
        V,F,W,o=S['V'],S['F'],S['W'],S['o'];E=fe(F);ar=T.isarm(V);n=len(V)
        def rigged(v,f,w):
            q=tmp(v,f);w=np.where(w<.01,0,w);w=w/w.sum(1,keepdims=True)
            for k in np.where(w.max(0)>0)[0]:
                g=q.vertex_groups.new(name=R.names[k]);ix=np.where(w[:,k]>0)[0];r=np.round(w[ix,k],3)
                for x in np.unique(r): g.add(ix[r==x].tolist(),float(x),'REPLACE')
            m=q.modifiers.new('a','ARMATURE');m.object=R.o;return q
        keep=T.arm<.3;bf=[f for f in T.F if all(keep[i] and T.V[i,2]<hip+.35 for i in f)]
        u=S['under'];uv=np.empty(len(u.data.vertices)*3);u.data.vertices.foreach_get('co',uv);uv=uv.reshape(-1,3);uf=[list(p.vertices) for p in u.data.polygons]
        cols=[rigged(uv,uf,T.wts(uv,uf,n=10)),rigged(T.V,bf,T.W)]
        for c in cols: c.modifiers.new('c','COLLISION');c.collision.thickness_outer=S['off'];c.collision.cloth_friction=6
        import os,glob
        for job in ('walk','sit','chair','stand'):
            fp=f'/tmp/c/sim_{R.o.name}_{job}.npy'
            if os.path.exists(fp):
                D_=np.load(fp)
                vp=f'/tmp/c/sim_{R.o.name}_V.npy'
                if os.path.exists(vp) and (D_.shape[1]!=n or np.abs(np.load(vp)-V).max()>2e-4):   # nearly the same garment: carry the simulated movement over
                    from scipy.spatial import cKDTree
                    V0=np.load(vp)
                    if len(V0)==D_.shape[1]:
                        d,ix=cKDTree(V0).query(V,4)
                        if np.percentile(d[:,0],99)<.012: w=1/(d+1e-4);w/=w.sum(1,keepdims=True);D_=(D_[:,ix]*w[None,...,None]).sum(2);print('moved',job,round(float(d[:,0].max()),4))
                if D_.shape[1]==n:
                    for j,r in enumerate(D_): k=f'ck_{job}_{j}';R.ck[k]=len(D_);res.append((S,k,r.astype(float)))
                    continue
            if job not in jobs: continue
            got=[]
            if job=='walk': m=28//S['step'];N0=16;tot=N0+28+28-S['step'];fn=lambda t,i:R.lerpP(R.stand(0,0),R.walk(0,0),i/N0) if i<N0 else R.walk(((i-N0)%28)/28,i);samp=[N0+28+k*S['step'] for k in range(m)]
            else:
                f1={'sit':R.steps,'chair':R.write,'stand':R.stand}[job];N0=18;tot=28 if job=='stand' or not S.get('soft') else 58;fn=lambda t,i:R.lerpP(R.stand(0,0),f1(0,0),min(1,i/N0));samp=[tot]
            bake(R,'tmp_x',fn,tot,False,start=8)   # seven frames to settle first
            q=rigged(V,F,W);cl=q.modifiers.new('c','CLOTH');st=cl.settings;st.quality=5;st.mass=.22;st.tension_stiffness=st.compression_stiffness=14;st.shear_stiffness=8;st.bending_stiffness=.5 if not S.get('soft') or job in('walk','stand') else .06;st.air_damping=3;st.tension_damping=st.compression_damping=st.shear_damping=8
            pin=np.maximum(smooth(hip-.01,hip+.09,V[:,2]),ar>.3)
            if job in('sit','chair'): pin=np.maximum(pin,smooth(-.03,.05,V[:,1]-R.H['hips'][1]))
            g=q.vertex_groups.new(name='p')
            for i in np.where(pin>0)[0]: g.add([int(i)],float(pin[i]),'REPLACE')
            st.vertex_group_mass='p';cl.collision_settings.collision_quality=2;cl.collision_settings.distance_min=S['off']*(.6 if not S.get('soft') or job in('walk','stand') else .35);cl.collision_settings.use_self_collision=False
            pc=cl.point_cache;pc.frame_start=1;pc.frame_end=tot+9;sc.frame_start=1;sc.frame_end=tot+9
            wn=np.where(W<.01,0,W);wn=wn/wn.sum(1,keepdims=True)
            for f in range(1,tot+9):
                sc.frame_set(f);i=f-8
                if i not in samp: continue
                me=q.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;P=np.empty(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)
                M=np.stack([A3(R.o.pose.bones[b].matrix@R.o.data.bones[b].matrix_local.inverted()) for b in R.names[:W.shape[1]]]);A=np.einsum('vb,bij->vij',wn,M)
                r=np.einsum('vij,vj->vi',np.linalg.inv(A[:,:3,:3]),P-A[:,:3,3])-V;r*=(1-pin)[:,None];r=lapl(r,E,2,.5);big=np.linalg.norm(r,axis=1).max()
                r*=min(1,.35/max(big,1e-6)) if big>.6 else 1
                j=samp.index(i);k=f'ck_{job}_{j}';R.ck[k]=len(samp);res.append((S,k,r));got.append(r);print(k,'max move',round(big,3))
            bpy.data.objects.remove(q);np.save(fp,np.array(got,np.float32))
        for c in cols: bpy.data.objects.remove(c)
    sc.frame_set(1);[bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a.name=='tmp_x'];h=R.o.pose.bones['hips']
    for k in R.ck: h[k]=0.0
    for S,k,r in res:
        if S.get('soft') and k in('ck_sit_0','ck_chair_0'):   # the front panel sinks softly between the thighs (posed down = rest backward)
            V=S['V'];r=r.copy();w=np.exp(-(V[:,0]/.062)**2)*smooth(hip-.05,hip-.20,V[:,2])*smooth(R.H['hips'][1]+.0,R.H['hips'][1]-.05,V[:,1])*(T.isarm(V)<.3);r[:,1]+=.085*w;r[:,2]-=.015*w
        for o,d in [(S['o'],r)]+[(o,r[i].mean(1)) for o,i in S['att']]:
            if not o.data.shape_keys: o.shape_key_add(name='Basis')
            sk=o.shape_key_add(name=k);sk.data.foreach_set('co',(co(o)+d).ravel());sk.value=0
            f=o.data.shape_keys.driver_add(f'key_blocks["{k}"].value');dr=f.driver;dr.type='AVERAGE';v=dr.variables.new();v.type='SINGLE_PROP';v.targets[0].id=R.o;v.targets[0].data_path=f'pose.bones["hips"]["{k}"]'
