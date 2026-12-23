"""What the wood does to the string: real single notes (VSCO 2 CE, CC0) against the force that our string puts on the bridge.
python3 body.py VSCO/Strings OUT.pkl   -> per recording: partials (Hz, dB of the recording, dB of the string), noise between them"""
import sys,glob,re,os,pickle,numpy as np,soundfile as sf;from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from speak import ph
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def load(p):
    x,sr=sf.read(p,always_2d=True);x=x.mean(1);g=np.gcd(sr,48000)
    return x if sr==48000 else resample_poly(x,48000//g,sr//g)
def f0(x,lo,hi,sr=48000):
    n=len(x);X=np.fft.rfft(x*np.hanning(n),2*n);f=np.fft.rfftfreq(2*n,1/sr);X[f<lo*.8]=0;r=np.fft.irfft(abs(X)**2);a,b=int(sr/hi),int(sr/lo)+2;i=a+r[a:b].argmax();d=(r[i-1]-r[i+1])/(2*(r[i-1]-2*r[i]+r[i+1])+1e-12);return sr/(i+d),r[i]/r[0]
def partials(x,F,sr=48000,cents=45):
    """energy in a band around every overtone (vibrato and the spread of a group fit in), and between them"""
    n=len(x);S=abs(np.fft.rfft(x*np.hanning(n)))**2;df=sr/n;K=int(min(18000,sr*.45)/F);p=np.zeros(K);q=np.zeros(K)
    for k in range(1,K+1):
        c=k*F;w=max(c*(2**(cents/1200)-1),3.5*df);w=min(w,.33*F);a,b=int((c-w)/df),int((c+w)/df)+1;p[k-1]=S[a:b].sum();m0,m1=int((c+.40*F)/df),int((c+.60*F)/df)+1;q[k-1]=S[m0:m1].mean()*(b-a)
    return p/n,q/n
SETS=[('Solo Violin/Arco Vib',0,1),('Viola Section/susvib',1,0),('Cello Section/susvib',2,0),('Violin Section/susVib',0,0),('Solo Contrabass/SusNV',3,1),('Solo Contrabass/SusVib',3,1)]
if __name__=='__main__':
    R=[];o={}
    for d,inst,solo in SETS:
        for p in sorted(glob.glob(f'{sys.argv[1]}/{d}/*.wav')):
            m=re.search(r'_([A-G]#?)(\d)_(?:v(\d)|([pf]))',os.path.basename(p));x=load(p);e=np.convolve(abs(x),np.ones(960)/960,'same');on=np.argmax(e>.15*e.max());s=x[on+int(.5*48000):on+int(2.3*48000)]
            if len(s)<20000: continue
            nom=NN[m[1]]+12*(int(m[2])+1);best=max(((f0(s,440*2**((nom+q-69)/12)*.955,440*2**((nom+q-69)/12)*1.05),nom+q) for q in(0,12)),key=lambda z:z[0][1]+(.0 if z[1]==nom else o.get(d,0)))
            (F,r),key=best;dyn={'p':.3,'f':.85,'1':.3,'2':.6,'3':.85}[m[3] or m[4]];R.append(dict(set=d,inst=inst,solo=solo,key=key,dyn=dyn,F=F,r=r,x=s,file=os.path.basename(p)))
    # soloists: Sonatina Symphonic Orchestra (cello, viola), D. Smolken's Rubner bass (CC0)
    import glob as G;L={c:i for c,i in zip(['c','c#','d','d#','e','f','f#','g','g#','a','a#','b'],range(12))}
    for d,inst,pat in(('SSO Cello',2,'/home/claude/ref/sso/Sonatina Symphonic Orchestra/Samples/Cello/cello-[a-g]*'),('SSO Viola',1,'/home/claude/ref/sso/Sonatina Symphonic Orchestra/Samples/Viola/viola-sus*'),('Smolken',3,'/home/claude/ref/db/arco/arco_*_down.wav')):
        for p in sorted(G.glob(pat)):
            m=re.search(r'[-_]([a-g]#?)(\d)[._]',os.path.basename(p).lower().replace('sus-','sus-'))
            if not m or 'hrm' in p or 'extra' in p: continue
            x=load(p);x=x/abs(x).max();e=np.convolve(abs(x),np.ones(960)/960,'same');on=np.argmax(e>.15*e.max());s=x[on+int(.4*48000):on+int(2.0*48000)]
            if len(s)<30000: continue
            nom=L[m[1]]+12*(int(m[2])+1);c=[(f0(s,440*2**((nom+q-69)/12)*.955,440*2**((nom+q-69)/12)*1.05),nom+q) for q in(0,12,-12) if nom+q>=24];(F,r),key=max(c,key=lambda z:z[0][1]-(.12 if z[1]<nom else 0)+(.02 if z[1]==nom else 0));dy={'pp':.15,'p':.3,'mf':.5,'f':.75,'ff':.95};t=os.path.basename(p).split('_');R.append(dict(set=d,inst=inst,solo=1,key=key,dyn=dy.get(t[2],.6) if d=='Smolken' else .6,F=F,r=r,x=s,file=os.path.basename(p)))
    for q in R:
        P,N=partials(q['x'],q['F'],cents=60 if q['solo'] else 75);y=ph(q['inst'],[(0,3,q['key'],q['dyn'])],2.6,vib=0)[int(.5*96000):int(2.3*96000)];F2,_=f0(y,q['F']*.95,q['F']*1.05,96000);S,_=partials(y,F2,96000,20);n=min(len(P),len(S));q.update(P=P[:n],N=N[:n],S=S[:n]);q.pop('x');L=10*np.log10(P[:n]/P[:n].sum());(q['set'][:3] in('SSO','Smo')) and print(q['set'][:14],q['file'][-14:],q['key'],round(q['F'],1),round(q['r'],2),L[:8].round().astype(int),'hnr',(10*np.log10(P[:n]/N[:n]))[[0,3,7]].round().astype(int) if n>8 else '')
    pickle.dump(R,open(sys.argv[2],'wb'))
