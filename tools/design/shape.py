"""The violin family drawn in millimetres of a violin (body 356 long, y from the bottom edge): outline, f-holes, arching, varnish. Pure numbers and pictures."""
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
def cat(P,n=24):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3];t=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
def outline(slope=0):
    """right half, bottom to top. slope: the falling shoulders of a double bass"""
    A=cat([(0,0),(30,1.2),(60,8),(85,24),(100,49),(104,76),(100.5,103),(92.5,126),(88.3,138),(92.0,148.5)]);B=cat([(91.0,154.5),(78,156.5),(66,167),(58,183),(55.5,199),(57.5,215),(64.5,229),(75.0,237.5)])
    U=[(78.0,243.0),(74.0,251),(74.6,263),(80.0,279),(83.5,295),(81,315),(70,335),(49,349),(22,355),(0,356)]
    if slope: U=[(78.0,243.0),(74.0,251),(74.4,263),(78.0,279),(78.5,296),(70,318),(52,340),(33,362),(20,384),(14,400),(0,402)]
    C=cat(U);R=np.vstack([A,B,C]);L=R[::-1][1:-1]*[-1,1];return np.vstack([R,L])
FP=np.array([(20.2,187.5),(19.6,194.0),(24.0,198.6),(30.0,196.6),(33.6,189.0),(35.6,177.0),(38.2,161.5),(41.4,146.0),(44.2,134.5),(49.4,126.6),(56.0,126.4),(59.6,131.6)]);FW=np.array([1.6,1.8,2.5,4.2,5.6,6.2,6.5,6.3,5.6,4.0,2.4,1.7])
def fmask(X,Y,s=1):
    """1 inside the f-holes"""
    n=len(X);m=np.zeros(X.shape,np.uint8);return m
class Body:
    def __init__(b,px=6,slope=0,seed=1,tone=((.50,.15,.030),(.20,.040,.010)),arch=17,wear=1.):
        b.px=px;b.O=outline(slope);M=8;b.x0=-104-M;b.y0=-M;b.w=2*(104+M);b.h=(402 if slope else 356)+2*M;W,H=int(b.w*px),int(b.h*px);b.W,b.H=W,H
        q=lambda P:np.round(np.stack([(P[:,0]-b.x0)*px,(P[:,1]-b.y0)*px],1)*16).astype(np.int32)
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[q(b.O)],255,cv2.LINE_AA,4);f=np.zeros((H,W),np.uint8);c=cat(FP,40);wd=np.interp(np.linspace(0,len(FP)-1,len(c)),np.arange(len(FP)),FW)
        for sg in(1,-1):
            for (x,y),t in zip(c,wd): cv2.circle(f,tuple(int(v) for v in np.round([(sg*x-b.x0)*px*16,(y-b.y0)*px*16])),int(t/2*px*16),255,-1,cv2.LINE_AA,4)
            for x,y,r in((22.6,190.2,3.2),(57.0,132.6,4.3)): cv2.circle(f,(int((sg*x-b.x0)*px*16),int((y-b.y0)*px*16)),int(r*px*16),255,-1,cv2.LINE_AA,4)
            for dx in(-1,1):   # the nicks beside the bridge
                T=np.array([(sg*(38.3+dx*2.6),163.2),(sg*(38.3+dx*2.6),159.8),(sg*(38.3+dx*5.0),161.5)]);cv2.fillPoly(f,[q(T)],255,cv2.LINE_AA,4)
        b.m,b.f=m,f;d=distance_transform_edt(m>127)/px;b.d=d
        R=62.;t=np.clip(d/R,0,1);a=(1-(1-t)**2.1)*arch;a=gaussian_filter(a,7*px)*(m>0);e=np.clip(d/9,0,1);b.z=np.where(m>0,a*e*(2-e)+3.2*np.exp(-(d/2.2)**2)*0-1.1*np.exp(-((d-7.5)/4)**2),0)
        b.paint(tone,seed,wear)
    def paint(b,tone,seed,wear):
        g=np.random.default_rng(seed);H,W,px=b.H,b.W,b.px;n=lambda sx,sy,a=1:(lambda q:q/q.std()*a)(cv2.resize(cv2.GaussianBlur(g.normal(size=(max(8,int(H/sy)),max(8,int(W/sx)))).astype('f4'),(0,0),1.0),(W,H),interpolation=cv2.INTER_CUBIC))
        x=(np.arange(W)/px+b.x0)[None]+n(60,700,.5)+n(14,500,.16);ax=abs(x);           # year rings: narrow in the middle, wider outside
        ph=(ax*1.02-.0021*ax**2)*1.0+np.interp(ax,np.arange(0,130,1.0),np.cumsum(g.normal(size=130)*.10));ring=(ph%1);late=np.clip((ring-.62)/.30,0,1)**2*(ring<.97);tint=np.interp(ph,np.arange(140),g.normal(size=140)*.10)
        c0,c1=np.array(tone[0]),np.array(tone[1]);d=b.d;edge=np.exp(-d/16)
        k=.38+.16*n(420,520)+.07*n(120,160)+.55*edge+tint*.6;yy=(np.arange(H)/px+b.y0)[:,None]
        bare=wear*(np.exp(-(((x-52)/36)**2+((yy-52)/34)**2))*.55+np.exp(-((x/34)**2+((yy-168)/44)**2))*.40+np.exp(-(((x+70)/24)**2+((yy-300)/30)**2))*.35)*(1+.35*n(50,60));k=np.clip(k-.55*bare,0,1)
        C=(1-k)[...,None]*c0+k[...,None]*c1;C=C*(1-.42*late*(1-.35*k))[...,None];gold=np.array([.62,.30,.085]);C=C+(gold*(1-.5*late)[...,None]-C)*np.clip(bare*.55,0,.6)[...,None]
        flame=.05*np.sin((yy+.25*x)*1.1+n(70,40,2.2))*np.clip(n(200,200)*.4+.4,0,1);C=C*(1+flame)[...,None]          # medullary silk across the grain
        # purfling: black, white, black
        for a,w,cc in((4.35,.42,(.006,.005,.005)),(4.95,.62,(.42,.27,.11)),(5.55,.42,(.006,.005,.005))): q=np.clip(1.25-abs(d-a)/w*1.0,0,1)*np.clip((d>1),0,1);C=C*(1-q[...,None]*.93)+np.array(cc)*(q*.93)[...,None]
        dust=np.exp(-((x/30)**4+((yy-186)/15)**2))*np.clip(.55+.4*n(16,10)+.25*n(4,4),0,1.3);C=C+(np.array([.60,.52,.42])-C)*np.clip(dust*.20*wear,0,.4)[...,None]
        # old varnish: a net of fine cracks, denser where it is thick
        from scipy.spatial import cKDTree
        h_,w_=H//2,W//2;area_=b.w*b.h;P=np.stack([g.uniform(b.x0,b.x0+b.w,int(area_/9)),g.uniform(b.y0,b.y0+b.h,int(area_/9))],1);yy_,xx_=np.mgrid[0:h_,0:w_];Qp=np.stack([(xx_.ravel()+.5)*2/px+b.x0,(yy_.ravel()+.5)*2/px+b.y0],1);D_,_=cKDTree(P*[1,.72]).query(Qp*[1,.72],k=2);net=np.exp(-((D_[:,1]-D_[:,0])/.11)**2).reshape(h_,w_).astype('f4');net=cv2.resize(net,(W,H),interpolation=cv2.INTER_LINEAR)*np.clip(.35+.55*n(90,120)+.5*edge-.6*bare,0,1);b.net=net;C=C*(1-.40*net)[...,None]
        fd=distance_transform_edt(b.f<127)/px;C*=(1-.62*np.exp(-fd/1.6))[...,None]
        # little life: scratches and dents
        s=np.zeros((H,W),np.float32)
        for _ in range(int(95*wear)): p=np.array([g.uniform(0,W),g.uniform(0,H)]);a=g.normal(1.2,.7);l=g.uniform(4,26)*px;z=p+np.array([np.cos(a),np.sin(a)])*l;cv2.line(s,tuple(p.astype(int).tolist()),tuple(z.astype(int).tolist()),float(g.uniform(.25,1)),1,cv2.LINE_AA)
        C=C*(1-.35*s)[...,None]+np.array([.5,.28,.12])*(.22*s)[...,None];b.c=np.clip(C,0,1);b.rough=np.clip(.30+.08*n(60,60)*.5+.22*np.clip(dust,0,1)+.12*np.clip(bare,0,1)+.15*s,.08,.7);b.bump=np.clip(.5-.18*late-.5*s*.3+.05*n(5,30)-.22*b.net,0,1)
    def files(b,stem):
        al=(b.m.astype('f4')/255*(1-b.f.astype('f4')/255));cv2.imwrite(stem+'_c.png',(np.clip(b.c[::-1,:,::-1],0,1)**(1/2.2)*255).astype('u1'));cv2.imwrite(stem+'_a.png',(al[::-1]*255).astype('u1'));cv2.imwrite(stem+'_r.png',(b.rough[::-1]*255).astype('u1'));cv2.imwrite(stem+'_b.png',(b.bump[::-1]*255).astype('u1'))
if __name__=='__main__':
    b=Body(5);b.files('/tmp/vn');cv2.imwrite('/tmp/vn_z.png',(b.z[::-1]/b.z.max()*255).astype('u1'));i=cv2.imread('/tmp/vn_c.png')*(cv2.imread('/tmp/vn_a.png')/255.);cv2.imwrite('/tmp/vn_look.png',np.hstack([cv2.resize(i,None,fx=.5,fy=.5),cv2.resize(cv2.cvtColor(cv2.imread('/tmp/vn_z.png',0),cv2.COLOR_GRAY2BGR),None,fx=.5,fy=.5).astype(float)]))
