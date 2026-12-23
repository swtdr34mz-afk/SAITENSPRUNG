import sys,glob,os,re;sys.path.insert(0,'/home/claude/saitensprung/tools');from truth import *;from scipy.signal import butter,sosfiltfilt
def f0c(x,g):
    # track with small hop around g
    f,c,l=track(x,g*.8,g*1.25,hop=240,win=4096 if g<120 else 2048);return f,c,l
def micro(x,key):
    g=440*2**((key-69)/12);s=x[int(.7*SR):int(2.3*SR)]
    if len(s)<SR: s=x[int(.3*SR):int(.3*SR)+int(1.4*SR)]
    f,c,l=f0c(s,g);ok=c>.6
    if ok.sum()<50: return None
    cents=(f[ok]-np.median(f[ok]))*100;fm=np.median(f[ok]);hz=440*2**((fm-69)/12)
    # partial amplitudes over time
    n=len(s);t=np.arange(n)/SR;ph=np.cumsum(np.interp(np.arange(n),(np.arange(len(f))*240+1024)[ok],440*2**((f[ok]-69)/12)))*2*np.pi/SR;win=int(SR/hz*4);w=np.hanning(win);w/=w.sum();out=[]
    for k in(1,2,3,5,8,12,18,26):
        if k*hz>9000: out.append(np.nan);continue
        z=x_=np.convolve(s*np.exp(-1j*k*ph),w,'same')[win:-win:200];a=20*np.log10(abs(z)+1e-9);out.append(a.std())
    # how pulse-like: per band, envelope modulation inside a period
    pul=[]
    for a,b in((500,1500),(1500,4000),(4000,8000)):
        y=sosfiltfilt(butter(4,[a,b],'band',fs=SR,output='sos'),s);e=np.abs(np.fft.ifft(np.fft.fft(y)*(2*(np.fft.fftfreq(n)>0))))**2;cy=(ph/(2*np.pi))%1;B=(cy*24).astype(int)
        # fold in short pieces of 6 periods so drift does not smear
        L=int(6*SR/hz);v=[]
        for i in range(0,n-L,L):
            m=np.array([e[i:i+L][B[i:i+L]==q].mean() if (B[i:i+L]==q).any() else np.nan for q in range(24)]);v.append(np.nanmax(m)/np.nanmean(m))
        pul.append(np.median(v))
    d=np.diff(cents);return dict(cents=cents.std(),am=out,pulse=pul,lev=l[ok].std())
def show(nm,R):
    R=[r for r in R if r];print('%-26s n%3d pitch %.1f lev %.1f | AM dB k1,2,3,5,8,12,18,26 %s | pulse %s'%(nm,len(R),np.mean([r['cents'] for r in R]),np.mean([r['lev'] for r in R]),np.nanmean([r['am'] for r in R],0).round(1),np.mean([r['pulse'] for r in R],0).round(1)))
N={'c':0,'c#':1,'d':2,'d#':3,'e':4,'f':5,'f#':6,'g':7,'g#':8,'a':9,'a#':10,'b':11}
if __name__=='__main__':
    B='/home/claude/ref/sso/Sonatina Symphonic Orchestra/Samples/'
    W={'Violin':VN,'Viola':VA,'Cello':VC,'Bass':CB,'Smolken':CB}
    for nm,i in W.items():
        A=[];O=[];fs=glob.glob('/home/claude/ref/db/arco/arco_*_mf_*.wav')+glob.glob('/home/claude/ref/db/arco/arco_*_p_down.wav') if nm=='Smolken' else [p for p in glob.glob(B+nm+'/*.*') if '-piz' not in p and '-hrm' not in p]
        for p in sorted(fs):
            m=re.search(r'[-_]([a-g]#?)(\d)',os.path.basename(p).lower())
            if not m: continue
            k=N[m[1]]+12*(int(m[2])+1);x=load(p);x=x/abs(x).max();best=None
            for q in(k,k+12,k-12):
                g=440*2**((q-69)/12);s=x[int(.6*SR):int(1.2*SR)];S=abs(np.fft.rfft(s*np.hanning(len(s)),4*len(s)));r=np.fft.irfft(S**2);L=int(SR/g);v=r[int(L*.96):int(L*1.04)+1].max()/r[0]-(.15 if q<k else 0)+(.02 if q==k else 0)
                if best is None or v>best[0]: best=(v,q)
            k=best[1];A.append(micro(x,k))
            if not 24<=k<=100: continue
            y=render([(.02,'on',i,k,.6,0,1),(2.6,'off',i,k)],2.7,quiet=True,room=0,stage=0,sag=0).mean(1);O.append(micro(y,k))
        show('real '+nm,A);show('ours '+nm,O)
