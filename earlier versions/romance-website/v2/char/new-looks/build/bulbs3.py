import cv2,numpy as np
im=cv2.imread('out/look3.jpg').astype(np.float32)/255;rng=np.random.default_rng(2)
for x,y,w,h in np.load('bulbs.npy'):
    for j in range(26):   # dabs, thick and warm
        r=1-j/26;a=rng.random()*6.3;px=x+np.cos(a)*w*.30*r;py=y+np.sin(a)*h*.34*r;L=im.copy() if False else None
        c=np.array([.62,.86,1.0])*r+np.array([.90,.985,1.0])*(1-r);c=np.clip(c+rng.normal(size=3)*.02,0,1)
        cv2.ellipse(im,(int(px),int(py)),(int(w*(.16+.16*r)),int(h*(.10+.09*r))),float(rng.normal()*25+90),0,360,tuple(float(v) for v in c),-1,cv2.LINE_AA)
    sub=im[int(y-h):int(y+h),int(x-w):int(x+w)];sub[:]=cv2.GaussianBlur(sub,(0,0),1.1)
cv2.imwrite('out/look3.jpg',(np.clip(im,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
