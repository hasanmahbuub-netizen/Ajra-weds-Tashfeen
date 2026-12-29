import numpy as np,json,os,shutil
z=np.load('/tmp/w/baked.npz');VP,VN,VM,irr,F,M,mats,names=[z[k] for k in('VP','VN','VM','irr','F','M','mats','names')]
kind=np.array([255 if mats[i,3:6].max()>.4 else 128 if n in('NSU_gdark','NSU_gsky','NSU_mir_sky','NSU_mir_dark','NSU_mir_bld','NSU_mir_bld2','NSU_mir_tree','NSU_water') else 0 for i,n in enumerate(names)],np.uint8)
glass=list(names).index('NSU_bridge_glass')
c=VP[F].mean(1);camp=(c[:,0]>-130)&(c[:,0]<112)&(c[:,1]>-54)&(c[:,1]<104)
s=np.where(camp,64,260);tid=np.floor((c[:,0]+640)/s).astype(int)*1000+np.floor((c[:,1]+640)/s).astype(int)+np.where(camp,10**6,0)+np.where(M==glass,2*10**6,0)
col=np.concatenate([np.sqrt(np.clip(mats[VM,:3],0,1))*255,kind[VM][:,None]],1).round().astype(np.uint8)
ir=np.concatenate([np.sqrt(np.clip(irr/4,0,1))*255,z['vl'][:,None]*255.],1).round().astype(np.uint8)
P=VP[:,[0,2,1]]*[1,1,-1];N=VN[:,[0,2,1]]*[1,1,-1]
D='/tmp/w/raw';shutil.rmtree(D,ignore_errors=True);os.makedirs(D);J=[]
for t in np.unique(tid):
  f=F[tid==t];u,i=np.unique(f,return_inverse=True);n=('glass' if t>=2*10**6 else 'campus' if t>=10**6 else 'city')+f'_{t%10**6}'
  for k,a in dict(p=P[u].astype(np.float32),n=N[u].astype(np.float32),c=col[u],i=ir[u],f=i.astype(np.uint32).ravel()).items():a.tofile(f'{D}/{n}.{k}')
  J.append(n)
json.dump(J,open(D+'/list.json','w'));print(len(J),'meshes')
