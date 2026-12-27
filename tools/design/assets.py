"""The finished layers for the plugin -> res/gui, src/Places.h.   python3 assets.py RENDERDIR KNOBDIR [quick]
   night, bare, body, curtain, normal, glow0-3, bow0-3, rest0-3 (.exr), scene.json from stage.py; panel, ring, key.. from front.py"""
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); D=sys.argv[1]; KD=sys.argv[2]; G=HERE+'/../../res/gui'; os.makedirs(G,exist_ok=True)
from grade import *
from PIL import Image
W,H,SH=1500,960,660; K=2; NM=['bass','cello','viola','violin']; J=json.load(open(D+'/scene.json')); AMB=np.float32([1,.80,.50])
def rs(a,w,h): return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA if a.shape[1]>w else cv2.INTER_CUBIC) if a.shape[1]!=w or a.shape[0]!=h else a
def rgba(p): c=OpenEXR.File(p).channels(); k=next(iter(c)); return np.ascontiguousarray(c[k].pixels if len(c)==1 else np.stack([c[x].pixels for x in 'RGBA'],2)).astype(np.float32)
L=lambda n: rs(exr('%s/%s.exr'%(D,n)),W*K,SH*K); LA=lambda n: rs(rgba('%s/%s.exr'%(D,n)),W*K,SH*K).clip(0)
jpg=lambda n,a,q=92: cv2.imwrite('%s/%s.jpg'%(G,n),a if a.dtype==np.uint8 else np.clip(a[...,::-1]*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
png=lambda n,a: cv2.imwrite('%s/%s.png'%(G,n),a)
box={}
def crop(a,b): return a[b[1]*K:b[3]*K,b[0]*K:b[2]*K]
def bbox(m,pad=3): ys,xs=np.where(m); return [max(0,int(xs.min())//K-pad),max(0,int(ys.min())//K-pad),min(W,int(xs.max())//K+pad+1),min(SH,int(ys.max())//K+pad+1)]
# the front, and what it takes away from the light on the stage
P=np.asarray(Image.open(D+'/panel.png').convert('RGBA').resize((W*K,370*K),Image.LANCZOS)).astype(np.float32)/255; al=np.zeros((H*K,W*K),np.float32); al[590*K:]=P[...,3]
sh=np.roll(cv2.resize(cv2.GaussianBlur(cv2.resize(al,(W//2,H//2)),(0,0),9),(W*K,H*K)),-12*K,0)[:SH*K]; yy=np.linspace(0,1,SH*K)[:,None]; xx=np.linspace(-1,1,W*K)[None]
M=((1-.85*np.clip(sh*1.4,0,1))*(1-.35*np.clip(abs(xx)-.55,0,1)**1.5*1.6)*np.clip(.55+yy*4.1,0,1)).astype(np.float32)[...,None]
gr=lambda a: film(bloom(a,K/2.))*M
body=LA('body'); A=np.clip(body[...,3],0,1)
# the velvet: heavy, petrol, it shines where it turns away; lamp high on the left, a cold one far right. The same rule moves it in the plugin (src/Velvet.h)
nm=rs(exr(D+'/normal.exr'),W*K,SH*K); nm=cv2.GaussianBlur(nm,(0,0),1.1*K); nx,ny=nm[...,0]*2-1,nm[...,1]*2-1; nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.0004,1)); far=np.clip(nm[...,2],0,1)
def nap(nx,ny,nz): l=np.clip((-.80*nx+.34*ny+.50*nz+.30)/1.30,0,1); r=np.clip((.90*nx+.15*ny+.40*nz+.10)/1.10,0,1); return .035+.30*l**2.2+.95*(1-nz)**2.0*l**1.2+.30*(1-nz)**2.0*r+.05*r
deep=cv2.GaussianBlur(far,(0,0),26*K); occ=np.clip(.62+1.5*(far-deep),.10,1.25)*np.clip(.25+1.1*far,0,1); g=np.random.default_rng(8)
def nz_(sx,sy,a): q=cv2.resize(cv2.GaussianBlur(g.normal(size=(int(SH*K/sy)+8,int(W*K/sx)+8)).astype('f4'),(0,0),1.),(W*K,SH*K),interpolation=cv2.INTER_CUBIC); return q/q.std()*a
pile=np.exp(nz_(2.2,7,.085)+nz_(1.4,1.8,.05)+nz_(60,90,.13)+nz_(14,170,.07)); xs=np.linspace(0,1,W*K)[None]; ys=np.linspace(0,1,SH*K)[:,None]
lamp=(1.25*np.exp(-((xs-.02)/.42)**2-((ys-.05)/.75)**2)+.34+.30*np.exp(-((xs-.62)/.22)**2-(ys/.7)**2)+.26*np.exp(-((xs-1.02)/.18)**2-((ys-.2)/.6)**2))*(1-.45*ys); shade=np.ones_like(lamp)
for dx,dy,b_,k_ in((26,22,14,.60),(70,40,40,.45)): shade*=1-k_*cv2.warpAffine(cv2.GaussianBlur(A,(0,0),b_*K),np.float32([[1,0,dx*K],[0,1,dy*K]]),(W*K,SH*K),borderMode=cv2.BORDER_REPLICATE)
I=nap(nx,ny,nz)*occ*pile*lamp*shade; warm=np.clip(1.1-xs*2.2,0,1)[...,None]; tint=np.float32([.11,.56,.74])*(1-warm)+np.float32([.26,.62,.70])*warm; vel=(I[...,None]*tint*.36+(I**2)[...,None]*np.float32([.22,.38,.42])*.55).astype(np.float32)
night=body[...,:3]+vel*(1-A[...,None])      # in place of the one in the render
C0=film(vel)*M; N=film(bloom(night,K/2.))*M
n=np.dstack([cv2.GaussianBlur(cv2.resize(q,(W//2,SH//2),interpolation=cv2.INTER_AREA),(0,0),1.2) for q in(nx,ny)]); a_=np.linspace(-1,1,24)[None]; b_=(np.linspace(0,1,24)*1.2-.6)[:,None]; R=np.log(nap(np.broadcast_to(a_,(24,24)),np.broadcast_to(b_,(24,24)),np.sqrt(np.clip(1-a_**2-b_**2,.0004,1))))
jpg('velvet',rs(C0,W,SH),92); png('velvet_n',np.dstack([np.zeros(n.shape[:2]),np.clip((n[...,1]+1)*127.5,0,255),np.clip((n[...,0]+1)*127.5,0,255)]).astype(np.uint8))
# the instruments in front of it: together with the resting velvet exactly the picture
F=np.clip(N-C0*(1-A[...,None]),0,None); F=np.minimum(F,A[...,None]); jpg('front',np.where(A[...,None]>.004,F/np.maximum(A[...,None],1e-3),0),92); png('front_alpha',(A*255+.5).astype(np.uint8))
for i in range(4):
    g=gr(night+np.maximum(L('glow%d'%i),0)*AMB); d=cv2.blur((np.abs(g-N).max(2)>4/255.).astype('f4'),(9,9))>.5; b=box['glow%d'%i]=bbox(d,4); jpg('glow%d'%i,crop(g,b)); jpg('ember%d'%i,crop(gr(night+np.maximum(L('glow%d'%i),0)*AMB*np.float32([.24,.15,.10])),b))      # full, and a glimmer
    for nm in('bow','rest'):
        s=LA('%s%d'%(nm,i)); a=np.clip(s[...,3:4],0,1); c=film(s[...,:3]/np.maximum(a,1e-3)*(a>.004)); q=cv2.warpAffine(cv2.GaussianBlur(s[...,3],(0,0),6*K),np.float32([[1,0,5*K],[0,1,17*K]]),(W*K,SH*K))*(.62 if nm=='bow' else .35); T=a[...,0]+(1-a[...,0])*q; c=c*(a/np.maximum(T[...,None],1e-3))*(1 if nm=='bow' else M); b=box['%s%d'%(nm,i)]=bbox(T>.012); png('%s%d'%(nm,i),crop(np.dstack([np.clip(c[...,::-1]*255,0,255),np.clip(T,0,1)*255]).astype(np.uint8),b))
for i in(1,3): o_=LA('only%d'%i)[...,3]; b=box['cut%d'%i]=bbox(o_>.004); png('cut%d'%i,(crop(np.clip(o_,0,1),b)*255+.5).astype(np.uint8))      # who stands in front: the others' bows pass behind
# every string that swings: its own light spread over the way it swings, the others stay
bare=L('bare') if os.path.exists(D+'/bare_full.exr') else None; Bb=LA('bare'); cur=vel; base=Bb[...,:3]+cur*(1-Bb[...,3:4]); full=body[...,:3]+cur*(1-A[...,None])
strings=[]
for i in range(4):
    Q=[np.array(s) for s in J[NM[i]]['strings']]; Q.sort(key=lambda s:s[0][0]); ys=np.arange(SH*K)/K; X=np.stack([np.interp(ys,s[::-1,1],s[::-1,0]) for s in Q]); y1=min(s[0][1] for s in Q)-1; y0=min(s[-1][1] for s in Q); top=max(0.,y0); gap=np.abs(np.diff(X,axis=0)).min(0); strings.append([float(np.interp(J[NM[i]]['bow'][1],ys,X[s])) for s in range(4)])
    for s in range(4):
        hw=max(4.,float(np.median(gap))*.5); xa,xb=X[s][int(top*K):int(y1*K)].min()-hw*2.2,X[s][int(top*K):int(y1*K)].max()+hw*2.2; b=[max(0,int(xa)),int(top),min(W,int(xb)+1),int(y1)]; box['str%d%d'%(i,s)]=b; f,g=crop(full,b).copy(),crop(base,b); xx_=(np.arange(f.shape[1])/K+b[0])[None]; cy=X[s][b[1]*K:b[3]*K][:f.shape[0],None]; own=np.clip(1.5-np.abs(xx_-cy)/hw*1.5,0,1)[...,None]; d=(f-g)*own; amp=(.80 if i==0 else .72)*hw*np.sin(np.pi*np.clip((y1-np.arange(b[1]*K,b[3]*K)[:f.shape[0]]/K)/(y1-y0+90),0,1)); o=np.zeros_like(d); gx,gy=np.meshgrid(np.arange(d.shape[1],dtype='f4'),np.arange(d.shape[0],dtype='f4'))
        for t in np.linspace(.03,.97,45): o+=cv2.remap(d,(gx+(np.cos(np.pi*t)*amp*K)[:,None]).astype('f4'),gy,cv2.INTER_LINEAR)/45
        jpg('str%d%d'%(i,s),film(np.maximum(f-d+o*1.25,0))*crop(M,b)+crop(N,b)-film(np.maximum(f,0))*crop(M,b),95)
# the front itself, and all its rings lit
R_=np.asarray(Image.open(D+'/ring.png').convert('RGBA').resize((W*K,370*K),Image.LANCZOS)).astype(np.float32)/255; ed=P[...,:3]; jpg('panel',np.where(P[...,3:]>.004,ed,0),93); png('panel_alpha',(P[:70*K,:,3]*255+.5).astype(np.uint8)); rb=[0,(826-70-590),W,(826+70-590)]; r=R_[rb[1]*K:rb[3]*K,:,:3]; o=ed[rb[1]*K:rb[3]*K]; lit=np.clip(r-o,0,None)*(np.abs(r-o).max(2,keepdims=True)>.10); halo=sum(cv2.GaussianBlur(lit,(0,0),x*K)*w for x,w in((2,.55),(5,.45),(10,.30))); jpg('ring',np.clip(np.maximum(o,np.where(np.abs(r-o).max(2,keepdims=True)>.10,r*1.08,o))+halo*np.float32([1,.62,.28]),0,1),93)
def sprite(f,u):
    a=np.asarray(Image.open(f).convert('RGBA').resize((u,u),Image.LANCZOS)).astype(float).copy(); m=a.shape[0]; q=np.arange(m)-m/2+.5; r=np.hypot(q[None],q[:,None])/(m/2); z=a[...,3]; a[...,3]=np.where(z>=235,z,np.clip((z-5)*1.02,0,255)*np.clip((.99-r)/.22,0,1)); return a.astype('uint8')
for i in range(4):
    for j in range(2): png('key%d%d'%(i,j),sprite(D+'/key%d%d.png'%(i,j),300)[...,[2,1,0,3]])
q=266; S=np.zeros((q*8,q*12,3),np.uint8); al=None
for k in range(96):
    f=KD+'/knob%02d.png'%k
    if not os.path.exists(f): print('knob missing',k); break
    s=sprite(f,q); al=s[...,3] if al is None else al; S[k//12*q:(k//12+1)*q,k%12*q:(k%12+1)*q]=s[...,2::-1]
else: jpg('knobs',S,92); png('knobs_alpha',al)
fl=lambda v:'%.3ff'%v; arr=lambda n:'static const int %s[4][4] = { %s };'%(n.upper(),', '.join('{ %s }'%', '.join(map(str,box[n+str(i)])) for i in range(4)))
open(HERE+'/../../src/Places.h','w').write('/* written by tools/design/assets.py: where each layer lies on the stage (1500 x 660) */\n#pragma once\nnamespace places {\n'+'\n'.join(map(arr,('glow','bow','rest')))+'\nstatic const int STRING[4][4][4] = { %s };\n'%', '.join('{ %s }'%', '.join('{ %s }'%', '.join(map(str,box['str%d%d'%(i,s)])) for s in range(4)) for i in range(4))+'static const int CUT[2][4] = { %s };\n'%', '.join('{ %s }'%', '.join(map(str,box['cut%d'%i])) for i in(1,3))+'static const float UNDER[4][4] = { %s };      /* each string where the bow lies */\nstatic const float BOWY[4] = { %s };\nstatic const float BRIDGE[4][2] = { %s };\n'%(', '.join('{ %s }'%', '.join(map(fl,s)) for s in strings),', '.join(fl(J[n]['bow'][1]) for n in NM),', '.join('{ %s, %s }'%tuple(map(fl,J[n]['bridge'])) for n in NM))+'static const float UNIT[4] = { %s };      /* window units for a millimetre of a violin */\n'%', '.join(fl(J[n]['unit']) for n in NM)+'/* how bright velvet is that faces this way (log), left to right, down to up */\nstatic const float NAP[24][24] = {\n%s };\n}\n'%',\n'.join('{ %s }'%', '.join('%.2ff'%v for v in a) for a in R))
print('sum %.1f MB'%(sum(os.path.getsize(G+'/'+f) for f in os.listdir(G))/1e6))
