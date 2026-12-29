import sys,glob,os,cv2,numpy as np,pickle,onnxruntime as ort
from insightface.app import FaceAnalysis
k,n=int(sys.argv[1]),int(sys.argv[2])
so=ort.SessionOptions();so.intra_op_num_threads=1
import insightface.model_zoo.model_zoo as mz
a=FaceAnalysis('buffalo_l',root='/root/.insightface',allowed_modules=['detection','recognition','genderage'],providers=['CPUExecutionProvider'],sess_options=so)
a.prepare(-1,det_size=(640,640))
fs=sorted(glob.glob('/root/g/*.jpg')+glob.glob('/root/ph/*.jpg'))[k::n];R={}
import time;t=time.time()
for i,f in enumerate(fs):
    im=cv2.imread(f)
    if im is None:continue
    R[f]=(im.shape[:2],[(x.bbox.round(),float(x.det_score),x.normed_embedding,x.sex if hasattr(x,'sex') else None) for x in a.get(im)],cv2.Laplacian(cv2.cvtColor(im,6),cv2.CV_64F).var())
    if i%50==0:print(i,len(fs),time.time()-t,flush=True);pickle.dump(R,open(f'/root/f{k}.pkl','wb'))
pickle.dump(R,open(f'/root/f{k}.pkl','wb'));print('done',flush=True)
