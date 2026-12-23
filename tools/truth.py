"""A real violinist's part and ours with the same notes, read out of the recording. For comparing only: the recording stays outside the repo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from play import *;import soundfile as sf;from scipy.signal import resample_poly
REF='/home/claude/ref/midi-ddsp.github.io/samples/dataset_show/normal/AuSep_1_vn_12_Spring_01.wav'
def load(p):
    x,sr=sf.read(p,always_2d=True);x=x.mean(1);g=np.gcd(sr,SR);return x if sr==SR else resample_poly(x,SR//g,sr//g)
def track(x,lo,hi,hop=240,win=2048):
    n=(len(x)-win)//hop;w=np.hanning(win);f=np.zeros(n);c=np.zeros(n);l=np.zeros(n);a,b=int(SR/hi),int(SR/lo)
    W=np.fft.irfft(abs(np.fft.rfft(w,2*win))**2)[:win]
    for i in range(n):
        s=x[i*hop:i*hop+win]*w;r=np.fft.irfft(abs(np.fft.rfft(s,2*win))**2)[:win]/np.maximum(W/W[0],.05);l[i]=10*np.log10(r[0]+1e-12);q=r[a:b]/(r[0]+1e-12);m=q.max();pk=[j for j in range(1,len(q)-1) if q[j]>=q[j-1] and q[j]>=q[j+1] and q[j]>m*.9]
        if not pk: continue
        j=pk[0];d=(q[j-1]-q[j+1])/(2*(q[j-1]-2*q[j]+q[j+1])+1e-12);f[i]=69+12*np.log2(SR/(a+j+d)/440);c[i]=q[j]
    return f,c,l-l.max()
def notes(f,c,l):
    from scipy.ndimage import median_filter;m=median_filter(f,15);N=[];s=None
    for i in range(len(f)):
        ok=c[i]>.75 and l[i]>-38
        if ok and s is not None and abs(m[i]-np.median(m[s:i+1]))<.55: continue
        if s is not None and i-s>9: N.append((s,i,np.median(f[s:i])))
        s=i if ok else None
    if s is not None: N.append((s,len(f),np.median(f[s:])))
    return N
def ours(x,inst=VN,lo=180,hi=2100,**k):
    f,c,l=track(x,lo,hi);N=notes(f,c,l);tune=np.median([q-round(q) for _,_,q in N]);E=[];o=.018
    for i,(a,b,q) in enumerate(N):
        key=int(round(q-tune));v=float(np.clip(.92+np.percentile(l[a:b],75)/26,.15,1));nx=N[i+1] if i+1<len(N) else None;dip=min(l[max(0,b-6):b+8])-np.median(l[a:b]) if b+8<len(l) else -30;join=nx is not None and nx[0]-b<16 and dip>-9
        E.append((a*.005+o,'on',inst,key,v,0,1));E.append(((nx[0]*.005+o+.02) if join else b*.005+o-.03,'off',inst,key))
    q=dict(room=0,stage=0,sag=0,vib=.5,vibHz=5.6,attack=.5,life=.5,bend=tune,volume=.6);q.update(k);return render(E,len(x)/SR,**q),N
def band(x):
    n=4096;S=np.mean([abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))**2 for i in range(0,len(x)-n,n//2)],0);f=np.fft.rfftfreq(n,1/SR);e=[200*2**(i/2) for i in range(14)];b=np.array([10*np.log10(S[(f>=a)&(f<b)].sum()+1e-12) for a,b in zip(e,e[1:])]);return np.array(e[:-1]).astype(int),b-10*np.log10(S.sum())
def fit_room(x,ref):
    return x*np.sqrt((ref**2).mean()/(x**2).mean())
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    x=load(REF)[int(0*SR):int(13*SR)];x=x/abs(x).max();y,N=ours(x);z=y.mean(1);print(len(N),[(round(a*.005,2),round(b*.005,2),round(q,1)) for a,b,q in N][:14])
    e,a=band(x);_,b=band(z);print('Hz  ',e);print('real',a.round().astype(int));print('ours',b.round().astype(int))
    fig,ax=plt.subplots(2,1,figsize=(19,12))
    for w,q,p in(('real',x,ax[0]),('ours',z,ax[1])): p.specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=SR,noverlap=1700,vmin=-140,vmax=-40,cmap='magma');p.set_ylim(0,9000);p.set_xlim(0,6.5);p.set_title(w)
    plt.tight_layout();plt.savefig('/tmp/truth.png',dpi=55)
