import numpy as np,glob,os
R='/home/user/usc-ict/ict-facekit/FaceXModel/'
def rd(p):
    return np.array([l.split()[1:4] for l in open(p) if l.startswith('v ')],float)
if not os.path.exists('ict.npz'):
    b=rd(R+'generic_neutral_mesh.obj');F=[];FT=[];VT=[];mt=[];cur=''
    for l in open(R+'generic_neutral_mesh.obj'):
        if l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]];F.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 for x in q]);mt.append(cur)
        elif l.startswith('vt '):VT.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'):cur=l.split()[1]
    F4=np.array([f+[-1]*(4-len(f)) for f in F]);T4=np.array([f+[-1]*(4-len(f)) for f in FT])
    I=np.array([rd(p)-b for p in sorted(glob.glob(R+'identity*.obj'))],np.float32)
    names=[os.path.basename(p)[:-4] for p in sorted(glob.glob(R+'*.obj')) if 'identity' not in p and 'generic' not in p]
    E=np.array([rd(R+n+'.obj')-b for n in names],np.float32)
    np.savez('ict.npz',b=b,F=F4,T=T4,VT=np.array(VT),I=I,E=E,names=names,mt=mt)
Z=np.load('ict.npz');b,F,T,VT,I,E,names,mt=[Z[k] for k in('b','F','T','VT','I','E','names','mt')];names=list(names)
if __name__=='__main__':
    print(b.shape,F.shape,I.shape,E.shape,b.min(0),b.max(0),set(mt));print(np.linalg.norm(I,axis=2).mean(1)[:100:10]);print(names)
