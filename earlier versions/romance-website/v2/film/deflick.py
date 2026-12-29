# deflick.py DIR A B : where a patch of a frame blinks (dropped shadow tile) and its neighbours agree, take that patch from the neighbours
import sys,os
import numpy as np
from PIL import Image,ImageFilter
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=float(sys.argv[4]) if len(sys.argv)>4 else 7
F=[f for f in range(A,B+1) if os.path.exists(f'{D}/{f:04d}.jpg')]
Z=20
def load(f): return Image.open(f'{D}/{f:04d}.jpg').convert('RGB')
def small(im): g=np.asarray(im.convert('L'),np.float32); h,w=g.shape; h-=h%Z; w-=w%Z; return g[:h,:w].reshape(h//Z,Z,w//Z,Z).mean((1,3))
S=[small(load(f)) for f in F]; n=0
for i,f in enumerate(F):
    bad=np.zeros_like(S[0],bool); src=None
    for a,b in((1,1),(1,2),(2,1)):
        if i-a<0 or i+b>=len(F): continue
        p,q=S[i-a],S[i+b]; m=np.abs(S[i]-(p+q)/2); hit=(m>T)&(np.abs(p-q)<m*.4)
        if hit.sum()>bad.sum(): bad=hit; src=(F[i-a],F[i+b],b/(a+b))
    if bad.sum()<2: continue
    im=load(f); mask=Image.fromarray((bad*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).resize((bad.shape[1]*Z,bad.shape[0]*Z),Image.NEAREST); M=Image.new('L',im.size); M.paste(mask,(0,0)); M=M.filter(ImageFilter.GaussianBlur(12))
    u=Image.blend(load(src[1]),load(src[0]),src[2])          # from the untouched files: writes happen at the end
    out=Image.composite(u,im,M); out.save(f'{D}/{f:04d}.new','JPEG',quality=96,subsampling=0); n+=1; y,x=np.argwhere(bad).mean(0); print(f,int(bad.sum()),(int(x*Z),int(y*Z)),src)
for f in F:
    if os.path.exists(f'{D}/{f:04d}.new'): os.replace(f'{D}/{f:04d}.new',f'{D}/{f:04d}.jpg')
print('patched',n)
