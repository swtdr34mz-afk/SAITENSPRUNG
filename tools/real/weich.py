"""How hard does a bound note begin?  steepest rise (dB in 20 ms) and how long the tone takes to come (ms from its lowest point to -1 dB), around every change"""
import sys,pickle,numpy as np
from scan import SR
from scipy.signal import butter,sosfiltfilt
def hard(x,m,dmin=.2):
    o=[]
    for lo,hi in((250,900),(900,2500),(2500,7000)):
        p=sosfiltfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),x);w=int(.010*SR);e=20*np.log10(np.sqrt(np.convolve(p*p,np.hanning(w)/np.hanning(w).sum(),'same'))[::96]+1e-7);h=SR/96;R=[];L=[]
        for (a0,k0,_),(a,k,f),(b,_,_) in zip(m,m[1:],m[2:]):
            if k is None or k0 is None or k==k0 or a-a0<dmin or b-a<dmin or a<.4 or (a+.35)*h>len(e): continue
            s=e[int((a-.10)*h):int((a+.16)*h)];g=int(.020*h);R.append((s[g:]-s[:-g]).max())
            q=e[int((a-.05)*h):int((a+min(.32,b-a))*h)];t=np.median(q[int(.6*len(q)):]);i=int(np.argmin(q[:int(.12*h)]));j=np.argmax(q[i:]>t-1);L.append(1000*j/h)
        o.append((round(float(np.median(R)),1),round(float(np.percentile(R,85)),1),int(np.median(L))))
    return o
def accent(x,m,dmin=.2):
    """how much louder is the first tenth of a second than the tone that follows (dB): median, worst"""
    w=int(.020*SR);e=20*np.log10(np.sqrt(np.convolve(x*x,np.hanning(w)/np.hanning(w).sum(),'same'))[::96]+1e-7);h=SR/96;R=[]
    for (a0,k0,_),(a,k,f),(b,_,_) in zip(m,m[1:],m[2:]):
        if k is None or k0 is None or k==k0 or b-a<dmin or a<.3 or (a+.3)*h>len(e): continue
        R.append(e[int((a-.02)*h):int((a+.09)*h)].max()-np.median(e[int((a+.13)*h):int((a+min(.45,b-a))*h)]))
    return round(float(np.median(R)),1),round(float(np.percentile(R,90)),1)
if __name__=='__main__':
    from gegen import OUT,ref,room,ROOM
    for w in sys.argv[1:] or ('vn','va','v2','vc'):
        x,m,tune,_,_=pickle.load(open(OUT%w,'rb'));print(w,'real',hard(x,m),'accent',accent(x,m));_,y,_,_=ref(w);print(w,'ours',hard(room(y,*ROOM[w]).mean(1),m),'accent',accent(room(y,*ROOM[w]).mean(1),m))
