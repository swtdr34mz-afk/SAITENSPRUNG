"""What is in the free recordings: length, level, floor, true pitch, vibrato rate and depth, start time"""
import sys,glob,re,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfiltfilt
from math import gcd
SR=48000
def load(p):
    x,r=sf.read(p,always_2d=True);x=x.mean(1)
    if r!=SR: g=gcd(int(r),SR);x=resample_poly(x,SR//g,int(r)//g)
    return x
def f0track(x,f,hop=480,win=None):
    """pitch by autocorrelation round a known pitch"""
    n=int(max(2048,4*SR/f)) if win is None else win;P=SR/f;a,b=int(P*.92),int(P*1.09)+2;o=[]
    lp=sosfiltfilt(butter(4,min(8*f,8000),fs=SR,output='sos'),x)
    N=1
    while N<2*n: N*=2
    W=np.hanning(n);rw=np.fft.irfft(abs(np.fft.rfft(W,N))**2)
    for i in range(0,len(x)-n,hop):
        s=lp[i:i+n]*W;r=np.fft.irfft(abs(np.fft.rfft(s,N))**2)/rw.clip(1e-9);k=a+int(np.argmax(r[a:b]));
        if 0<k<len(r)-1: d=.5*(r[k-1]-r[k+1])/(r[k-1]-2*r[k]+r[k+1]-1e-20);
        else: d=0
        o.append((SR/(k+np.clip(d,-1,1)),r[k]/(r[0]+1e-12)))
    return np.array(o)
NOTE=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
def key(s,base=1): 
    m=re.match(r'([a-gA-G])([#b]?)(-?\d)$',s);return NOTE[m[1].lower()]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+base)
def row(p,k):
    x=load(p);e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'));pk=e.max();on=np.argmax(e>pk*.1)/SR;off=(len(x)-np.argmax(e[::-1]>pk*.1))/SR
    f=440*2**((k-69)/12);best=None
    a=int((on+.3)*SR);b=int(max(on+1,off-.4)*SR);t=f0track(x[a:b],f);c=1200*np.log2(np.median(t[:,0])/f);v=1200*np.log2(t[:,0]/np.median(t[:,0]));v=v-np.convolve(np.pad(v,25,'edge'),np.ones(51)/51,'valid');
    S=abs(np.fft.rfft(v*np.hanning(len(v)),4096));F=np.fft.rfftfreq(4096,.01);m=(F>3.5)&(F<8);r=F[m][np.argmax(S[m])]
    fl=20*np.log10(np.sort(e[::480])[:max(3,len(e)//480//50)].mean()/pk+1e-9)
    return dict(p=p,k=k,cents=c,clear=np.median(t[:,1]),vib=v.std()*2**.5,rate=r,on=on,off=off,peak=20*np.log10(pk),floor=fl)
def sets():
    R='/home/claude/ref/';V='/home/claude/work/vsco/Strings/'
    S={}
    S['cello']=[(p,key(re.match(r'([A-Ga-g][#b]?\d)',os.path.basename(p))[1],2)) for p in sorted(glob.glob(R+'bigcat/Samples/sus/*.wav'))]
    S['bass']=[(p,key(re.match(r'arco_([a-g]#?\d)',os.path.basename(p))[1])) for p in sorted(glob.glob(R+'db/arco/*.wav')) if re.match(r'arco_([a-g]#?\d)',os.path.basename(p))]
    S['violin']=[(p,key(re.search(r'_([A-G]#?\d)_',os.path.basename(p))[1])) for p in sorted(glob.glob(V+'Solo Violin/Arco Vib/*.wav'))]
    q=R+'sso/Sonatina Symphonic Orchestra/Samples/'
    S['ssoviolin']=[(p,key(re.match(r'violin-([a-g]#?\d)\.',os.path.basename(p))[1])) for p in sorted(glob.glob(q+'Violin/*')) if re.match(r'violin-([a-g]#?\d)\.',os.path.basename(p))]
    S['ssoviola']=[(p,key(re.search(r'sus-([a-g]#?\d)',p)[1])) for p in sorted(glob.glob(q+'Viola/viola-sus*'))]
    S['ssocello']=[(p,key(re.match(r'cello-([a-g]#?\d)\.',os.path.basename(p))[1])) for p in sorted(glob.glob(q+'Cello/*')) if re.match(r'cello-([a-g]#?\d)\.',os.path.basename(p))]
    return S
if __name__=='__main__':
    S=sets()
    for w in sys.argv[1:] or S:
        print('==',w,len(S[w]))
        for p,k in S[w]:
            r=row(p,k);print('%-34s k%3d %+5.0fc clear %.2f vib %3.0fc %.1fHz on %.2f off %.2f lev %.0f floor %.0f'%(os.path.basename(p)[-34:],k,r['cents'],r['clear'],r['vib'],r['rate'],r['on'],r['off'],r['peak'],r['floor']))
