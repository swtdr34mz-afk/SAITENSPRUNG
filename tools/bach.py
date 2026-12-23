"""The reference double bass (a real recording, outside the repo) plays the beginning of Bach's prelude BWV 1007. Find every note in it, let ours play the same."""
from truth import *
import json
REFB='/home/claude/work/KONTRA.wav';n=dict(E2=40,G2=43,B2=47,Cs3=49,D3=50,E3=52,Fs3=54,G3=55,A3=57,B3=59,C4=60,Cs4=61,D4=62)
S=lambda s:[n[q] for q in s.split()]
BARS=[S('G2 D3 B3 A3 B3 D3 B3 D3')*2,S('G2 E3 C4 B3 C4 E3 C4 E3')*2,S('G2 Fs3 C4 B3 C4 Fs3 C4 Fs3')*2,S('G2 G3 B3 A3 B3 G3 B3 G3 G2 G3 B3 A3 B3 G3 B3 Fs3'),S('G2 E3 B3 A3 B3 G3 Fs3 G3 E3 G3 Fs3 G3 B2 D3 Cs3 B2'),S('Cs3 G3 A3 G3 A3 G3 A3 G3')*2,S('Fs3 A3 D4 Cs4 D4 A3 G3 A3 Fs3 A3 G3 A3 D3 Fs3 E3 D3'),S('E2 B2 G3 Fs3 G3 B2 G3 B2')*2]
NOTES=sum(BARS,[])
def align(x,tune,t0=2.3,t1=28.5,hop=.010):
    N=8192;K=np.arange(int(t0/hop),int(t1/hop));w=np.hanning(N);F=np.fft.rfftfreq(N,1/SR);S_=[]
    for k in K: c=int(k*hop*SR);s=x[max(0,c-N//2):c+N//2];s=np.pad(s,(0,N-len(s)));S_.append(abs(np.fft.rfft(s*w)))
    S_=np.array(S_);on=np.maximum(0,S_-np.roll(S_,6,0));L=np.log1p(S_/S_.mean()*2);Lo=np.log1p(on/S_.mean()*4);keys=sorted(set(NOTES));E={}
    for k in keys:
        f=440*2**((k+tune-69)/12);v=np.zeros(len(K))
        for h in range(1,13): b=int(round(f*h/F[1]));q=.88**h;v+=q*(L[:,b-1:b+2].max(1)+1.5*Lo[:,b-1:b+2].max(1)-.8*np.median(L[:,b-9:b+10],1))
        E[k]=v
    M=np.array([E[k] for k in NOTES]);M=(M-M.mean(0))/(M.std()+1e-9);T=len(K);D=np.full((len(NOTES),T),-1e9);B=np.zeros((len(NOTES),T),int);C=np.concatenate([np.zeros((len(NOTES),1)),np.cumsum(M,1)],1);lo,hi=int(.11/hop),int(.42/hop)
    for j in range(len(NOTES)):
        for t in range(T):
            best=-1e9;bb=0
            for d in range(lo,(int(1.1/hop) if j in(0,) else hi)):
                a=t-d+1
                if a<0: break
                p=0 if j==0 and a<int(.45/hop) else (D[j-1,a-1] if j and a>0 else -1e9);v=p+C[j,t+1]-C[j,a]-14*abs(np.log(d*hop/.19))**2
                if v>best: best=v;bb=a
            D[j,t]=best;B[j,t]=bb
    t=int(D[-1].argmax());o=[]
    for j in range(len(NOTES)-1,-1,-1): a=B[j,t];o.append((K[a]*hop,(K[t]+1)*hop,NOTES[j]));t=a-1
    return o[::-1]
if __name__=='__main__':
    x=load(REFB);x=x/abs(x).max();f,c,l=track(x[int(2.6*SR):int(3.2*SR)],70,130,win=8192);tune=float(np.median(f))-43;print('tune',round(tune,2));A=align(x,tune);print([(round(a,2),k) for a,b,k in A][:40]);d=np.diff([a for a,b,k in A]);print('per note',np.percentile(d,[5,25,50,75,95]).round(3),'end',A[-1][1]);r=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))+1e-6)
    json.dump(dict(tune=tune,notes=[(a,b,k,float(r[int((a+.04)*SR):int(b*SR)].max())) for a,b,k in A]),open('/home/claude/work/bach.json','w'))
