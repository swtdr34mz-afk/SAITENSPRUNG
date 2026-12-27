"""The recordings, taken apart: string (what the player moves) and wood (what stands still)."""
import os,re,sys,glob,pickle,numpy as np
from scan import load,f0track,sets,SR,key
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.sparse import lil_matrix,vstack,diags
from scipy.sparse.linalg import lsqr
NF=16384;FR=np.fft.rfftfreq(NF,1/SR)
OPEN=dict(violin=(55,62,69,76),viola=(48,55,62,69),cello=(36,43,50,57),bass=(28,33,38,43,48))
def db(x): return 20*np.log10(np.maximum(x,1e-9))
def minphase(logdb):
    """log spectrum in dB on FR -> minimum phase FIR"""
    L=np.log(10)/20*logdb;c=np.fft.irfft(L,NF);w=np.zeros(NF);w[0]=1;w[1:NF//2]=2;w[NF//2]=1
    h=np.fft.irfft(np.exp(np.fft.rfft(c*w)),NF);n=int(.12*SR);h=h[:n]*np.r_[np.ones(n-1200),.5+.5*np.cos(np.linspace(0,np.pi,1200))];return h
def partials(x,f,n=60):
    N=65536;s=x[:N]*np.hanning(min(N,len(x))) if len(x)>=N else x*np.hanning(len(x));S=abs(np.fft.rfft(s,N*2));o=[]
    for h in range(1,n+1):
        c=h*f*2*N/SR;w=max(6,c*.018);a,b=int(c-w),int(c+w)+2
        if b>=len(S) or h*f>13000: break
        o.append(S[a:b].max())
    return db(np.array(o))
def fit_wood(rows,smooth=1.6):
    """rows: (key freq, partial levels). level = own slope of the recording (smooth in overtone number) + wood(frequency)"""
    G=np.arange(np.log2(40),np.log2(14000),1/16);ng=len(G);nr=len(rows);nb=5
    A=[];B=[];W=[]
    for r,(f,p) in enumerate(rows):
        t=p.max()
        for h,q in enumerate(p,1):
            if q<t-62: continue
            u=(np.log2(h*f)-G[0])*16;i=int(u)
            if i<0 or i>=ng-1: continue
            l=np.log2(h);row={nr*nb+i:1-(u-i),nr*nb+i+1:u-i}
            for j,v in enumerate((1,l,min(l,3)**2/3,max(0,l-3),max(0,l-4.2))): row[r*nb+j]=v
            A.append(row);B.append(q);W.append(1 if q>t-45 else .5)
    M=lil_matrix((len(B),nr*nb+ng))
    for i,row in enumerate(A):
        for c,v in row.items(): M[i,c]=v
    R=[]
    S=lil_matrix((ng-2+ng+nr*nb,nr*nb+ng))
    for i in range(ng-2): S[i,nr*nb+i]=smooth;S[i,nr*nb+i+1]=-2*smooth;S[i,nr*nb+i+2]=smooth
    for i in range(ng): S[ng-2+i,nr*nb+i]=.15
    for i in range(nr*nb): S[ng-2+ng+i,i]=.02 if i%nb<2 else .25
    M=M.tocsr();S=S.tocsr();B=np.array(B);W=np.array(W);v=np.ones(len(B))
    for _ in range(8): c=W*v;s=lsqr(vstack([diags(c)@M,S]).tocsr(),np.r_[c*B,np.zeros(S.shape[0])])[0];e=B-M@s;v=1/np.maximum(1,abs(e)/3.5)
    return G,s[nr*nb:],np.sqrt(np.average(e**2,weights=W))
def wood_curve(G,b,lowest,seed):
    """measured wood + the many small resonances between the measured points (they make vibrato glitter)"""
    f=np.maximum(FR,20);c=np.interp(np.log2(f),G,b);lo=np.interp(np.log2(lowest*.94),G,b);c=np.where(f<lowest*.94,lo,c)
    r=np.random.default_rng(seed);hz=lowest;H=np.zeros(len(f),complex)
    fr=[];x=150.
    while x<9000: fr.append(x);x*=1+(.030+.035*r.random())*(1 if x>400 else 1.6)
    for q in fr: w=q*(.010+.012*r.random());H+=r.choice((-1,1))*(.6+.8*r.random())*w/(w+1j*(f-q))
    m=db(abs(1+.55*H));m-=np.convolve(np.pad(m,400,'edge'),np.ones(801)/801,'valid');m=np.clip(m,-9,7)*np.clip((f-140)/200,0,1)
    return np.clip(c,-24,24)+m
def level(x,w=480): return np.sqrt(np.convolve(x*x,np.ones(w)/w,'same'))
def meta(inst):
    o=[];S=sets()
    if inst=='cello':
        for p,k in S['cello']: q=os.path.basename(p)[:-4].split('_');o.append((p,k,dict(p=.25,mp=.5,mf=.72,f=.95)[q[1]],q[2]=='g','sus'))
        for p in sorted(glob.glob('/home/claude/ref/bigcat/Samples/staccato/*.wav')): q=os.path.basename(p)[:-4].split('_');o.append((p,key(q[0],2),dict(p=.25,mp=.5,mf=.72,f=.95)[re.sub(r'\d','',q[1])],int(re.sub(r'\D','',q[-1]) or 1)%2==0,'stac'))
    if inst=='bass':
        for p,k in S['bass']: q=os.path.basename(p)[:-4].split('_');o.append((p,k,dict(pp=.12,p=.35,mf=.6,f=.82,ff=1.)[q[2]],'up' in q[-1],'sus'))
    if inst=='violin':
        for p,k in S['violin']: o.append((p,k,.88 if p.endswith('_f.wav') else .4,False,'sus'))
    if inst=='violin2':
        for p,k in S['ssoviolin']: 
            if not p.endswith('#4.flac') and k<92: o.append((p,k,.8,False,'sus'))
    if inst=='viola':
        for p,k in S['ssoviola']: o.append((p,k,.75,False,'sus'))
    V='/home/claude/work/vsco/Strings/'
    if inst in('violins','violas','celli'):
        d={'violins':'Violin Section/susVib','violas':'Viola Section/susvib','celli':'Cello Section/susvib'}[inst]
        for p in sorted(glob.glob(V+d+'/*.wav')): q=os.path.basename(p)[:-4];o.append((p,key(re.search(r'_([A-G]#?\d)_',q)[1],2),.45 if '_v1' in q else .85,False,'sus'))
    return o
def build(inst):
    out='/home/claude/neu/%s.pkl'%inst
    M=meta(inst);R=[];rows=[]
    for p,k,v,up,art in M:
        x=load(p).astype(float);f=440*2**((k-69)/12);x=sosfiltfilt(butter(2,max(18,f*.55),'high',fs=SR,output='sos'),x)
        x=x[:int(13*SR)];e=level(x);pk=np.percentile(e,95);on=int(np.argmax(e>pk*.03));end=len(x)-int(np.argmax(e[::-1]>pk*.30))
        if art=='sus':
            a=on+int(.35*SR);b=max(a+int(.4*SR),end-int(.15*SR));s=x[a:b] if b-a>9000 else x[on:end];t=f0track(s,f,960);c=t[:,0][t[:,1]>.6];kk=69+12*np.log2(np.median(c)/440) if len(c)>2 else k
            if abs(kk-k)>1.3: print('off',p,kk-k);kk=k
            rows.append((440*2**((kk-69)/12),partials(s,440*2**((kk-69)/12))))
        else: kk=k
        R.append(dict(x=x,k=kk,key=k,v=v,up=up,art=art,on=on,end=end,name=os.path.basename(p)))
    G,b,err=fit_wood(rows);low=440*2**((min(r['key'] for r in R)-69)/12);W=wood_curve(G,b,low,len(inst)*7+ord(inst[0]));inv=minphase(-W);wd=minphase(W)
    print(inst,len(R),'tones, wood spread %.1f dB, left over %.1f dB'%(b.std(),err),'peaks at',[int(2**G[i]) for i in range(1,len(G)-1) if b[i]>b[i-1] and b[i]>b[i+1] and b[i]>3][:14])
    for r in R:
        y=fftconvolve(r['x'],inv)[:len(r['x'])]
        e=level(y,960);a=r['on']+int(.3*SR);z=r['end']-int(.1*SR)
        if r['art']=='stac' or z-a<4800: a,z=r['on']+int(.06*SR),max(r['on']+int(.14*SR),r['end'])
        r['x']=(y/np.sqrt((y[a:z]**2).mean())).astype(np.float32)
    pickle.dump(dict(R=R,wood=wd.astype(np.float32),G=G,b=b,inst=inst,open=OPEN[{'violins':'violin','violas':'viola','celli':'cello'}.get(inst,inst.rstrip('2'))]),open(out,'wb'))
if __name__=='__main__':
    for i in sys.argv[1:] or ('cello','violin','violin2','viola','bass'): build(i)
