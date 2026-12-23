"""Third octaves and note by note: the reference bass against ours, same notes"""
import json;from bach import *
J=json.load(open('/home/claude/work/bach.json'))
def third(x,lo=35,n=26):
    N=16384;S=np.mean([abs(np.fft.rfft(x[i:i+N]*np.hanning(N)))**2 for i in range(0,len(x)-N,N//2)],0);f=np.fft.rfftfreq(N,1/SR);e=lo*2**(np.arange(n+1)/3);return np.sqrt(e[:-1]*e[1:]),np.array([10*np.log10(S[(f>=a)&(f<b)].sum()+1e-12) for a,b in zip(e,e[1:])])-10*np.log10(S.sum())
def ours(**k):
    N=J['notes'];mx=np.percentile([q[3] for q in N],95);E=[]
    for i,(a,b,key,l) in enumerate(N): nx=N[i+1][0] if i+1<len(N) else b; E+=[(a-.02,'on',CB,key,float(np.clip(.72+(l-mx)/22,.3,1)),0,1),(nx+.01,'off',CB,key)]
    q=dict(room=0,stage=0,sag=0,volume=.4,vib=.25,attack=.5,life=.5,bend=J['tune']);q.update(k);return render(E,28.5,**q)
if __name__=='__main__':
    x=load(REFB);x=x/abs(x).max();y=ours();z=roomy_=None
    s=slice(int(2.6*SR),int(28*SR));f,a=third(x[s]);_,b=third(y.mean(1)[s]);print(f.astype(int));print('real',a.round().astype(int));print('ours',b.round().astype(int));print('diff',(a-b).round().astype(int))
