"""The moment of a note change: how strong each region is from 150 ms before to 250 ms after, against the two notes around it; and how much of it is hair (what lies between the overtones)"""
import sys,pickle,numpy as np
from scan import SR
from scipy.signal import butter,sosfiltfilt
BD=((90,300),(300,900),(900,2500),(2500,7000));T=np.arange(-.15,.26,.025)
def prof(x,m,tune,dmin=.22):
    P=[sosfiltfilt(butter(3,b,'band',fs=SR,output='sos'),x) for b in BD];E=[np.sqrt(np.convolve(p*p,np.ones(960)/960,'same')) for p in P];R=[]
    N=65536
    for (a0,k0,_),(a,k,f),(b,_,_) in zip(m,m[1:],m[2:]):
        if k is None or k0 is None or k==k0 or a-a0<dmin or b-a<dmin or a<.4 or (a+.32)*SR>len(x): continue
        # the true moment: where the new pitch passes the old one
        r=[]
        for e in E:
            o=20*np.log10(np.median(e[int((a-min(.22,a-a0-.02))*SR):int((a-.09)*SR)])+1e-9);n=20*np.log10(np.median(e[int((a+.12)*SR):int((a+min(.30,b-a))*SR)])+1e-9);w=np.clip((T+.05)/.1,0,1);r.append(20*np.log10(e[((a+T)*SR).astype(int)]+1e-9)-(o*(1-w)+n*w))
        # hair: energy between the overtones of either note in 40 ms windows
        h=[]
        for t in T:
            i=int((a+t)*SR)-1440;s=x[i:i+2880]*np.hanning(2880);S=abs(np.fft.rfft(s,N))**2;F=np.fft.rfftfreq(N,1/SR);z=(F>1000)&(F<5000);f0=440*2**((k0+tune-69)/12);f1=440*2**((k+tune-69)/12)
            g=np.ones(len(F),bool)
            for q in (f0,f1): u=F/q;g&=abs(u-np.round(u))*q>min(45,.3*q)
            h.append(10*np.log10(S[z&g].mean()/S[z].mean()+1e-9))
        R.append(np.r_[np.array(r),[h]])
    return np.array(R)
def show(n,R): 
    print(n,len(R),'changes; ms',(T*1000).astype(int).tolist())
    for l,q,s in zip(('90-300','300-900','900-2.5k','2.5-7k','hair'),np.median(R,0),R.std(0)): print('  %-9s'%l,q.round(1).tolist())
if __name__=='__main__':
    from gegen import OUT,ref,room,ROOM
    for w in sys.argv[1:] or ('v2','vc','va','vn'):
        x,m,tune,_,_=pickle.load(open(OUT%w,'rb'));show(w+' real',prof(x,m,tune,.16));_,y,_,_=ref(w);show(w+' ours',prof(room(y,*ROOM[w]).mean(1),m,tune,.16))
