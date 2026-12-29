import bpy,numpy as np,collections,time
t=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU.blend')
B=collections.defaultdict(list);obs=[]
for o in bpy.context.scene.objects:
  if o.type!='MESH' or o.name.startswith(('Foliage','City_ground')) or o.data.users>1: continue
  me=o.data;M=np.array(o.matrix_world);n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co)
  W=co.reshape(-1,3)@M[:3,:3].T+M[:3,3];k=len(obs);obs.append((o,M,W.copy(),np.zeros_like(W)))
  R=M[:3,:3]
  for p in me.polygons:
    if p.area<1e-4: continue
    v=W[list(p.vertices)];lo=v.min(0);hi=v.max(0);d=hi-lo;a=int(d.argmin())
    if d[a]>5e-4: continue
    nn=R@np.array(p.normal);u=[i for i in range(3) if i!=a]
    B[(a,nn[a]>0,round(float(lo[a]),2))].append((lo[u[0]],hi[u[0]],lo[u[1]],hi[u[1]],p.area,k,tuple(p.vertices),float(lo[a])))
mv=0;mx=0
for (a,s,_),F in B.items():
  if len(F)<2: continue
  F.sort(key=lambda f:-f[4]);A=np.array([f[:4]+(f[7],) for f in F],float);L=np.zeros(len(F),int);e=2e-3
  for i in range(1,len(F)):
    x=A[i];h=(A[:i,0]<x[1]-e)&(A[:i,1]>x[0]+e)&(A[:i,2]<x[3]-e)&(A[:i,3]>x[2]+e)&(abs(A[:i,4]-x[4])<1.5e-3)
    if h.any(): L[i]=min(1+L[:i][h].max(),6)
    if L[i]:
      D=obs[F[i][5]][3];off=L[i]*.012*(1 if s else -1)
      for v in F[i][6]:
        if abs(D[v,a])<abs(off): D[v,a]=off
      mv+=1;mx=max(mx,L[i])
for o,M,W,D in obs:
  if D.any():
    c=(W+D-M[:3,3])@np.linalg.inv(M[:3,:3]).T
    o.data.vertices.foreach_set('co',c.astype(np.float32).ravel());o.data.update()
print('moved faces',mv,'max level',mx,round(time.time()-t))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/NSUweb.blend',compress=True)
