import numpy as np, cv2
import sys
S=2; W,H=int(sys.argv[1]),int(sys.argv[2]); A,B=W//2,H//2; QW,QH=A*S,B*S; O=230
h=np.full((QH,QW),-1.,np.float32)
Y,X=np.mgrid[0:QH,0:QW].astype(np.float32)/S
u=np.maximum(O-X,O-Y)               # distance out from the opening
along=np.where(O-X>O-Y,Y,X)
edge=160+12*np.cos((np.where(O-X>O-Y,(B-Y)/B,(A-X)/A))*np.pi*4)
uu=np.where(u>64,64+(u-64)*(158-64)/(edge-64),u)
base=np.interp(uu,[0,3,9,12,15,34,38,44,56,64,80,100,118,132,142,150,155,158],[22,30,30,20,20,20,30,33,33,25,24,28,37,48,53,50,40,22]).astype(np.float32)
base=np.where(u>62,cv2.GaussianBlur(base,(0,0),5),base)
rope=(u>14)&(u<35); c=np.clip(1-((u-24.5)/10)**2,0,1)
base=np.where(rope,20+15*np.sqrt(c)*(.62+.38*np.abs(np.sin((along+u*1.1)*np.pi/21))),base)
h=np.where((u>=0)&(u<=edge),base,h).astype(np.float32)
def put(x,y,z):
    global h
    ix=np.round(x*S).astype(int);iy=np.round(y*S).astype(int);k=(ix>=0)&(ix<QW)&(iy>=0)&(iy<QH)
    l=np.full_like(h,-1);np.maximum.at(l,(iy[k],ix[k]),z[k].astype(np.float32))
    l=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));h=np.maximum(h,l)
def ball(cx,cy,r,z):
    global h
    d=1-((X-cx)**2+(Y-cy)**2)/r**2;h=np.maximum(h,np.where(d>0,z+r*np.sqrt(np.clip(d,0,1)),-1)).astype(np.float32)
def flower(cx,cy,R,n,z,rot=0,amp=1.):
    global h
    for k,(q,dz,ro) in enumerate([(1,0,0),(.68,12,.5)]):
        dx,dy=X-cx,Y-cy;r=np.hypot(dx,dy);th=np.arctan2(dy,dx)+rot+ro*2*np.pi/n
        p=np.abs(np.cos(n*th/2));rho=R*q*(.70+.30*p**.45);t=r/rho
        z1=z+dz+amp*R*.30*(.25+.75*p**.55)*np.clip(t,0,1)**.8*np.sqrt(np.clip(1-t**7,0,1))+amp*2.2*np.cos(n*th*4)*np.clip(t,0,1)
        h=np.maximum(h,np.where(t<1,z1,-1)).astype(np.float32)
    ball(cx,cy,R*.13,z+R*.24)
    for i in range(7):a=i*2*np.pi/7;ball(cx+R*.19*np.cos(a),cy+R*.19*np.sin(a),R*.085,z+R*.23)
def bez(P,t):
    P=[np.array(p,float) for p in P];return ((1-t)**3)[:,None]*P[0]+(3*(1-t)**2*t)[:,None]*P[1]+(3*(1-t)*t*t)[:,None]*P[2]+(t**3)[:,None]*P[3]
def sweep(C,w,z,lobes=0,flutes=2.5,rise=.55):
    n=len(C);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;N=np.c_[-T[:,1],T[:,0]]
    t=np.linspace(0,1,n);s=np.linspace(-1,1,int(w.max()*2*S*1.6)+8)
    ww=w*(1 if not lobes else .66+.34*np.abs(np.sin(lobes*np.pi*t))**.6)
    x=C[:,0,None]+N[:,0,None]*ww[:,None]*s;y=C[:,1,None]+N[:,1,None]*ww[:,None]*s
    v=np.sqrt(1-s*s*.985)[None]*w[:,None]*rise
    if lobes:v=v*(1-.35*np.exp(-(s/.10)**2))[None]
    if flutes:v=v+(w[:,None]*.07)*np.cos(s*np.pi*flutes*2+ (t[:,None]*lobes*2 if lobes else 0))
    put(x.ravel(),y.ravel(),(z+v).ravel())
def leaf(P,w,z,lobes=4):
    t=np.linspace(0,1,700);sweep(bez(P,t),w*np.sin(np.pi*np.clip(t*.93+.06,0,1))**.75+.6,z,lobes)
def scroll(P,c,r,turn,w,z):
    t=np.linspace(0,1,800);B=bez(P,t);e=P[3];c=np.array(c,float);a0=np.arctan2(e[1]-c[1],e[0]-c[0]);R=np.hypot(e[0]-c[0],e[1]-c[1])
    a=np.linspace(0,1,1100)[1:];sp=np.c_[c[0]+R*(1-a*.86)*np.cos(a0+turn*a*2*np.pi*1.35),c[1]+R*(1-a*.86)*np.sin(a0+turn*a*2*np.pi*1.35)]
    C=np.r_[B,sp];q=np.linspace(0,1,len(C));sweep(C,w*(.35+.65*np.sin(np.pi*np.clip(q*.8+.12,0,1)))*(1-.45*q),z,0,1.5,.8);ball(*c,w*.62,z+4)
def shell(cx,cy,R,z,dirn):
    global h
    dx,dy=X-cx,(Y-cy)*dirn;r=np.hypot(dx,dy);th=np.arctan2(dx,dy)
    p=np.abs(np.cos(th*6.5));rho=R*(.86+.14*p**.5);t=r/rho
    h=np.maximum(h,np.where((t<1)&(np.abs(th)<1.9),z+R*.33*(.35+.65*p**.6)*np.clip(t,0,1)**.7*np.sqrt(np.clip(1-t**8,0,1)),-1)).astype(np.float32)
sw=lambda P:[(y,x) for x,y in P]
def side(L,f):       # f maps "along the top edge" to this edge; L is the half length
    m=(L-250)/550;g=lambda x:235+(x-235)*m
    A=lambda P:f([(g(x),y) for x,y in P])
    for P,w,l in [([(205,150),(290,70),(380,50),(455,95)],27,5),([(230,112),(300,150),(360,170),(420,150)],18,4),([(700,128),(640,60),(560,40),(500,82)],27,5),([(705,150),(640,170),(580,172),(530,146)],17,4),([(330,72),(360,30),(400,22),(440,34)],15,3),([(620,62),(590,28),(550,20),(515,34)],15,3)]:leaf(A(P),w*1.25,36,l)
    for P,w in [([(300,140),(330,100),(370,80),(420,112)],24),([(560,150),(600,100),(640,86),(690,96)],24),([(470,170),(500,176),(530,176),(560,166)],15),([(250,170),(300,178),(340,176),(385,164)],15),([(470,90),(480,40),(500,24),(505,14)],18),([(552,90),(545,40),(525,24),(519,14)],18),([(250,80),(270,50),(300,36),(335,44)],22),([(740,90),(720,50),(690,34),(655,38)],22)]:leaf(A(P),w,40,4)
    s=1 if f([(1,0)])[0][0]==1 else -1
    a,b=A([(462,122)])[0],A([(560,118)])[0]
    scroll(A([(250,125),(320,45),(420,40),(490,100)]),a,0,s,15,50);scroll(A([(720,100),(660,40),(600,40),(532,98)]),b,0,-s,14,50)
    for x,y,r in [(512,70,38),(345,130,27),(645,128,27)]:
        p=A([(x,y)])[0];flower(*p,r,5,54,x,.9)
    for i in range(6):
        p=A([(388+i*9,158-i*1.5)])[0];ball(*p,6.5-i*.6,40)
        p=A([(618-i*9,160-i*1.5)])[0];ball(*p,6.5-i*.6,40)
side(A,lambda P:P);side(B,sw)
# corner bloom with leaves fanning round it
for P,w in [([(120,120),(60,90),(30,60),(28,22)],30),([(120,120),(90,60),(60,30),(22,28)],30),([(130,110),(150,60),(180,30),(228,24)],26),([(110,130),(60,150),(30,180),(24,228)],26),([(140,140),(180,170),(205,195),(212,214)],20)]:leaf(P,w,38,4)
flower(118,118,98,6,52,.26)
# top/bottom shell and side bloom
shell(A,66,122,46,1);ball(A,72,22,66);[ball(A-34+0*i,60,13,60) for i in[0]];leaf([(A-20,60),(A-60,20),(A-100,18),(A-128,40)],20,48,3)
flower(112,B,92,7,50,0);leaf([(70,B-28),(30,B-58),(24,B-88),(36,B-118)],18,40,3)
h=cv2.GaussianBlur(np.where(h<0,0,h),(0,0),1.1)*(cv2.GaussianBlur((h>=0).astype(np.float32),(0,0),.6)>.5)
f=np.concatenate([h,h[:,::-1]],1);f=np.concatenate([f,f[::-1]],0)
mask=(f>0).astype(np.float32)
b=lambda s,a=f:cv2.GaussianBlur(a,(0,0),s)
gx=cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3)/8*S;gy=cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3)/8*S
n=np.sqrt(gx*gx+gy*gy+1);L=np.array([-.42,-.62,.66]);L/=np.linalg.norm(L)
lit=np.clip((-gx*L[0]-gy*L[1]+L[2])/n,0,1)
ao=np.clip((b(5*S)-f)/16,0,1)*.5+np.clip((b(16*S)-f)/40,0,1)*.4
v=.50+.52*lit**.85-.42*ao+.05*(1/n);v=np.clip(v,.2,1)
# plaster white with faintly warm shadows
rgb=np.stack([v**k*255 for k in(1.,1.035,1.05)],-1)
sm=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
m=sm(mask);col=sm(rgb*mask[...,None])/np.maximum(m,1e-3)[...,None]
sh=cv2.GaussianBlur(np.roll(m,(12,7),(0,1)),(0,0),10)*.62
al=m+(1-m)*sh;out=col*(m/np.maximum(al,1e-3))[...,None]+np.array([22,2,8])*(((1-m)*sh)/np.maximum(al,1e-3))[...,None]
bgra=np.dstack([out[...,::-1],al*255]).clip(0,255).astype(np.uint8)
cv2.imwrite(sys.argv[3],bgra,[cv2.IMWRITE_WEBP_QUALITY,86])
