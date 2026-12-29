import cv2,numpy as np
a=cv2.imread('out/look3src.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255;H,W=a.shape[:2];s=cv2.imread('/mnt/project-files/romance-website/build/site/sky/l/dusk.jpg').astype(np.float32)/255
s=s[150:150+750,900:900+1125];s=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC);m=a[:,:,3:];c=a[:,:,:3]*m+s*(1-m) 
# bulbs glow
L=c.min(2);g=np.clip((L-.90)*10,0,1);gl=cv2.GaussianBlur(g,(0,0),22)*1.5+cv2.GaussianBlur(g,(0,0),7)*.7;c=1-(1-c)*(1-np.clip(gl,0,1)[:,:,None]*np.array([.38,.68,.95]))
cv2.imwrite('p3in.png',cv2.resize((np.clip(c,0,1)*255).astype(np.uint8),None,fx=1.2,fy=1.2,interpolation=cv2.INTER_CUBIC));cv2.imwrite('v3.jpg',(np.clip(c,0,1)*255).astype(np.uint8))
