"""The reference violin (outside the repo) against ours, the same melody: slides, breathing, vibrato, colour"""
from third import *
REFV='/home/claude/work/GEIGE.wav'
import demos
def wet(y): return demos.roomy(y,room=.17,size=.46,stage=.34)
# read out of the recording by hand from the pitch curve: start, key, 1 = bound to the one before
M=[(.62,57,0),(1.30,60,1),(1.41,58,1),(2.46,57,1),(2.90,69,1),(5.88,65,1),(6.47,67,1),(6.72,65,1),(6.80,67,1),(6.87,65,1),(7.67,64,1),(8.06,70,1),(10.92,58,0),(11.98,57,1),(12.40,61,1),(12.88,64,1),(13.30,67,0),(14.10,65,1),(14.98,61,1),(15.68,64,0),(16.10,62,1),(16.76,64,1),(16.83,62,1),(17.28,61,1),(17.85,62,1),(18.08,64,1),(18.41,65,1),(19.80,57,0),(20.30,60,1),(20.46,58,1),(21.55,57,1),(21.98,69,1),(25.25,65,0),(25.83,67,1),(26.05,65,1),(26.14,67,1),(26.22,65,1),(27.07,64,1),(27.45,70,1),(30.80,58,0),(31.79,57,1),(32.24,62,1),(32.75,61,1),(33.35,67,1),(35.14,64,1),(36.25,62,1),(36.87,64,1),(36.96,62,1),(37.45,61,1),(38.20,62,1),(40.0,None,0)]
def play(tune=-.08,**k):
    x=load(REFV);r=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(4800)/4800,'same'))+1e-6);top=np.percentile(r,97);E=[]
    for (a,key,bd),(b,k2,b2) in zip(M,M[1:]):
        if key is None: continue
        v=float(np.clip(.86+(np.percentile(r[int((a+.05)*SR):int(b*SR)],60)-top)/28,.25,1));E+=[(a-.015,'on',VN,key,v,0,1),(b+(.012 if b2 else -.05),'off',VN,key)]
    q=dict(room=0,stage=0,sag=0,volume=.5,vib=.5,vibHz=4.9,attack=.4,life=.6,slide=.5,bend=tune);q.update(k);return wet(render(E,41,**q))
HOLD=[(3.6,5.7),(8.6,10.4),(18.6,19.6),(22.6,24.9),(28.0,30.3),(33.7,35.0),(38.4,39.8),(1.5,2.4),(11.1,11.9)]
def tell(x,nm):
    f,c,l=track(x,180,1000,hop=240,win=2048);t=np.arange(len(f))*.005+.021;o=[]
    for a,b in HOLD:
        k=(t>a)&(t<b)&(c>.6);g=f[k]*100;g=g-np.polyval(np.polyfit(t[k],g,3),t[k]);S=abs(np.fft.rfft(g*np.hanning(len(g)),4096));F=np.fft.rfftfreq(4096,.005);q=(F>3.5)&(F<8);w=int(.012*SR);e=20*np.log10(np.sqrt(np.convolve(x[int(a*SR):int(b*SR)]**2,np.ones(w*2)/w/2,'valid'))[::240]+1e-9);e2=e-e.mean();sl=np.convolve(e2,np.ones(60)/60,'same');o.append((g.std()*1.41,F[q][S[q].argmax()],e2.std(),(e2-sl).std()))
    o=np.array(o);print(nm,'vibrato +-cents %s rate %s | level moves dB %s, fast part %s'%(o[:,0].round(),o[:,1].round(1),o[:,2].round(1),o[:,3].round(1)))
    # slides: how long the pitch needs from 10 to 90 percent of the way
    s=[]
    for (a,k1,_),(b,k2,bd) in zip(M,M[1:]):
        if k2 is None or not bd or b-a<.15: continue
        k=(t>b-.45)&(t<b+.45);g=f[k]-0;ok=(c[k]>.45);y=np.interp(np.arange(k.sum()),np.where(ok)[0],g[ok]);p=(y-k1)/(k2-k1);p=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(p,2,'edge'),5),1);i9=np.argmax(p>.88);i1=np.where(p[:i9+1]<.12)[0];s.append((k2-k1,int((i9-(i1[-1] if len(i1) else 0))*5)))
    print('   slides (semitones, ms):',s);A=third(x[int(1*SR):int(39*SR)],lo=180,n=20);return A
if __name__=='__main__':
    x=load(REFV);x=x/abs(x).max();f,a=tell(x,'real');y=play().mean(1);_,b=tell(y.astype(float),'ours');print(f.astype(int));print('real',a.round().astype(int));print('ours',b.round().astype(int));print('diff',(a-b).round().astype(int))

    if len(sys.argv)>1:      # lay the colour of the solo wood onto it
        import re as Q;p=os.path.dirname(os.path.abspath(__file__))+'/../dsp/wood.inc';t=open(p).read();m=Q.search(r'W_VIOLIN_SOLO\[NW\] = \{(.*?)\}',t);v=np.array([float(q.rstrip('f')) for q in m[1].split(',')]);hz=30*2**(np.arange(112)/12);d=(a-b)-np.median((a-b)[2:12]);d[0]*=.3;v=v+np.clip(np.interp(np.log2(hz),np.log2(f),d),-9,9)*.6;open(p,'w').write(t.replace(m[1],','.join('%.1ff'%q for q in v)))
