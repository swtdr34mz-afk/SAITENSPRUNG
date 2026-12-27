"""The finished layers for the plugin: res/design + knobs -> res/gui.   python3 assets.py KNOBDIR"""
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); D=HERE+'/../../res/design'; G=HERE+'/../../res/gui'; KD=sys.argv[1] if len(sys.argv)>1 else D; os.makedirs(G,exist_ok=True)
sys.argv=['preview.py',D,'/tmp','still','x','0:x']
from preview import *
J2=lambda a,p,q=92: cv2.imwrite(p,a,[cv2.IMWRITE_JPEG_QUALITY,q])
def grade(a): im=film(bloom(a,K2/2.)*sh); return np.clip(im[...,::-1]*255*mk+(1-mk)*np.float32([6,9,14])+.5,0,255).astype(np.uint8)
K2=2; HW,HH=WW*K2,WH*K2; box={}
if 'pictures' in os.environ.get('ONLY','pictures'):
    n=grade(night); J2(n,G+'/night.jpg')
    for i in range(4):
        g=grade(night+glow[i]).astype(int); d=np.abs(g-n.astype(int)).max(2); m=cv2.blur((d>3).astype('f4'),(9,9))>.5; ys,xs=np.where(m); b=[max(0,int(xs.min())//2-4),max(0,int(ys.min())//2-4),min(WW,int(xs.max())//2+5),min(WH,int(ys.max())//2+5)]; box['glow%d'%i]=b; J2(g[b[1]*2:b[3]*2,b[0]*2:b[2]*2].astype(np.uint8),G+'/glow%d.jpg'%i)
        a=night.copy(); swing(a,i,(3.2,2.5,1.9,1.6)[i]); m_=J[NM[i]]; x0,y0=m_['board']; x1,y1=m_['bridge']; w=m_['w']; b=[int(min(x0,x1)-w*.85),int(y0+3),int(max(x0,x1)+w*.85)+1,int(y1-2)+1]; box['swing%d'%i]=b; J2(grade(a)[b[1]*2:b[3]*2,b[0]*2:b[2]*2],G+'/swing%d.jpg'%i,95)
        for nm,s in(('bow',bow[i]),('rest',rest[i])):      # own light only: colour as it looks, alpha beside it; the shadow on the wood below it
            al=s[...,3:4]; c=film(s[...,:3]/np.maximum(al,1e-3)*(al>.004))[...,::-1]*255; sha=cv2.GaussianBlur(s[...,3],(0,0),5*K2); sha=cv2.warpAffine(sha,np.float32([[1,0,5*K2],[0,1,16*K2]]),(sha.shape[1],sha.shape[0]))*.55 if nm=='bow' else np.zeros_like(s[...,3])
            A=al[...,0]+(1-al[...,0])*sha; C=c*(al/np.maximum(A[...,None],1e-3)); ys,xs=np.where(A>.012); b=[max(0,int(xs.min())//2-2),max(0,int(ys.min())//2-2),min(WW,int(xs.max())//2+3),min(WH,int(ys.max())//2+3)]; box['%s%d'%(nm,i)]=b
            o=np.dstack([np.clip(C,0,255),np.clip(A,0,1)*255]).astype(np.uint8)[b[1]*2:b[3]*2,b[0]*2:b[2]*2]; cv2.imwrite(G+'/%s%d.png'%(nm,i),o)
    J2(np.asarray(Image.open(D+'/panel.png').convert('RGB'))[...,::-1],G+'/panel.jpg',93)
    for i in range(4):
        for j in range(2): cv2.imwrite(G+'/key%d%d.png'%(i,j),np.asarray(sprite(D+'/key%d%d.png'%(i,j),150))[...,[2,1,0,3]])
    print(box); open(HERE+'/../../src/Places.h','w').write('/* written by tools/design/assets.py: where each layer lies in the window (1400 x 576) */\n#pragma once\nnamespace places {\n'+'\n'.join('static const int %s[4][4] = { %s };'%(n.upper(),', '.join('{ %s }'%', '.join(map(str,box[n+str(i)])) for i in range(4))) for n in('glow','swing','bow','rest'))+'\nstatic const float BRIDGE[4][2] = { %s };\n}\n'%', '.join('{ %.1ff, %.1ff }'%tuple(J[n]['bridge']) for n in NM))
def f_(k): p='%s/knob%02d.png'%(KD,k); return p if os.path.exists(p) else '%s/knob%02d.png'%(D,k)
if all(os.path.exists(f_(k)) for k in range(96)):
    q=266; S=np.zeros((q*8,q*12,3),np.uint8); al=None
    for k in range(96):
        s=np.asarray(sprite(f_(k),q//2)); s=s if s.shape[0]==q else np.asarray(Image.fromarray(s).resize((q,q),Image.LANCZOS)); al=s[...,3] if al is None else al; S[k//12*q:(k//12+1)*q,k%12*q:(k%12+1)*q]=s[...,2::-1]
    J2(S,G+'/knobs.jpg',92); cv2.imwrite(G+'/knobs_alpha.png',al)
else: print('knobs missing:',sum(not os.path.exists(f_(k)) for k in range(96)))
