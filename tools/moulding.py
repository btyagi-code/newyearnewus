"""Draws moulding.webp, the white double-moulding frame. The page stretches it to any photo shape
(CSS border-image, 240 px border). Needs numpy and opencv-python-headless."""
import numpy as np, cv2, sys
S=2;N=1000;B=240
Y,X=np.mgrid[0:N*S,0:N*S].astype(np.float32)/S
d=np.minimum(np.minimum(X,N-X),np.minimum(Y,N-Y))      # distance in from the outer edge
P=[(0,0),(3,13),(10,17),(16,17),(18,24),(34,37),(48,37),(52,31),(60,24),(67,20),(72,8),(74,6),(196,6),(198,9),(202,20),(214,25),(222,24),(226,17),(234,13),(240,3)]
h=np.interp(d,*zip(*P)).astype(np.float32);h=cv2.GaussianBlur(h,(0,0),1.6*S,borderType=cv2.BORDER_REPLICATE)
gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*S;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*S
n=np.sqrt(gx*gx+gy*gy+1);L=np.array([-.50,-.62,.95]);L/=np.linalg.norm(L)
lit=np.clip((-gx*L[0]-gy*L[1]+L[2])/n,0,1)
b=lambda s:cv2.GaussianBlur(h,(0,0),s*S,borderType=cv2.BORDER_REPLICATE)
sh=cv2.warpAffine(h,np.float32([[1,0,9*S],[0,1,11*S]]),(N*S,N*S),borderMode=cv2.BORDER_REPLICATE)  # soft cast shadow, light from top left
cast=cv2.GaussianBlur(np.clip((sh-h-6)/26,0,1),(0,0),4*S)
v=.50+.60*lit-.26*np.clip((b(7)-h)/12,0,1)-.20*cast
v=np.clip(v,.42,.985)
rgb=np.stack([v**1.03,v**1.01,v],-1)*255               # BGR, faintly warm white
out=cv2.resize(rgb,(N,N),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else 'moulding.webp',out,[cv2.IMWRITE_WEBP_QUALITY,94])
