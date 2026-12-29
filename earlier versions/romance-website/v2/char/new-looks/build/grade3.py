import cv2,numpy as np
im=cv2.imread('p3in.png');k=1.2
m=np.zeros(im.shape[:2],np.uint8);cv2.ellipse(m,(int(943*k),int(622*k)),(int(11*k),int(15*k)),0,0,360,255,-1);im=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA)
b=((im.min(2)>215)&(np.arange(im.shape[0])[:,None]<260*k)).astype(np.uint8)
n,l,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)));B=[(ce[i],st[i]) for i in range(1,n) if st[i][4]>500];print(len(B))
mm=np.zeros_like(m)
for c,s in B:cv2.ellipse(mm,(int(c[0]),int(c[1])),(int(s[2]*.5+13),int(s[3]*.5+13)),0,0,360,255,-1)
im=cv2.inpaint(im,mm,7,cv2.INPAINT_TELEA).astype(np.float32)/255
H,W=im.shape[:2];yy,xx=np.mgrid[:H,:W].astype(np.float32)
c=np.exp(-(((xx-710*k)/(560*k))**2+((yy-720*k)/(440*k))**2)**1.3)[:,:,None]*.95
cool=np.clip(im*np.array([1.04,.84,.77]),0,1)**1.08;out=im*c+cool*(1-c)
gl=np.zeros((H,W),np.float32)
for q,s in B:gl+=np.exp(-(((xx-q[0])**2+(yy-q[1])**2)/(75**2)))*.42+.30*np.exp(-(((xx-q[0])**2+(yy-q[1])**2)/(34**2)))
out=1-(1-out)*(1-np.clip(gl,0,.8)[:,:,None]*np.array([.22,.62,.95]))
cv2.imwrite('p3g.png',(np.clip(out,0,1)*255).astype(np.uint8));np.save('bulbs.npy',np.array([(q[0],q[1],s[2],s[3]) for q,s in B]))
f=np.zeros((H,W),np.uint8)
for x,y,a,b_ in((493,555,78,95),(850,545,92,100)):cv2.ellipse(f,(int(x*k),int(y*k)),(int(a*k),int(b_*k)),0,0,360,255,-1)
cv2.imwrite('p3m.png',cv2.GaussianBlur(f,(0,0),16))
