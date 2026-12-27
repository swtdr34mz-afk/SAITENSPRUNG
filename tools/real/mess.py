"""What the reference players do: vibrato, slides, ringing on, level inside a note"""
import sys,pickle,numpy as np
from scan import f0track,SR
from scipy.signal import butter,sosfiltfilt
def vibr(x,f):
    t=f0track(x,f,240,int(max(1600,3.2*SR/f)));c=1200*np.log2(t[:,0]/np.median(t[:,0]));c=c[(abs(c)<90)]
    if len(c)<60: return None
    tr=np.convolve(np.pad(c,20,'edge'),np.ones(41)/41,'valid');d=c-tr;S=abs(np.fft.rfft(d*np.hanning(len(d)),8192));F=np.fft.rfftfreq(8192,.005);m=(F>3.5)&(F<8);i=np.argmax(S*m);return S[i]*4/len(d),F[i],tr.std()
if __name__=='__main__':
    for w in ('v2','vc','va','vn'):
        x,m,tune,T,s=pickle.load(open('ref_%s.pkl'%w,'rb'));o=[]
        for (a,k,_),(b,_,_) in zip(m,m[1:]):
            if k is None or b-a<.7: continue
            f=440*2**((k+tune-69)/12);q=x[int((a+.12)*SR):int((b-.06)*SR)];half=len(q)//2;r=vibr(q,f)
            if r: 
                e=20*np.log10(np.sqrt(np.convolve(q*q,np.ones(2400)/2400,'valid'))[::480]+1e-6);r1=vibr(q[:int(.45*SR)],f) if len(q)>.9*SR else None;o.append((k,round(b-a,1),'%.0fc %.1fHz'%r[:2],'drift %.0fc'%r[2],'level %.1f'%e.std()))
        print(w,o[:16])
    x,m,tune,T,s=pickle.load(open('ref_v2.pkl','rb'))
    for lo,hi in((100,170),(230,300),(300,600),(600,1200),(1200,3000)):
        y=sosfiltfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),x);e=[10*np.log10((y[int(t*SR):int((t+.1)*SR)]**2).mean()+1e-12) for t in np.arange(8.6,11.2,.2)];print('ring after the bow leaves',lo,hi,np.round(np.array(e)-e[0]).astype(int))
    for w,t0 in(('va',10.3),('vn',30.5),('vc',26.3),('cb',27.8)):
        x=pickle.load(open('ref_%s.pkl'%w,'rb'))[0];e=[10*np.log10((x[int(t*SR):int((t+.1)*SR)]**2).mean()+1e-12) for t in np.arange(t0,min(t0+2,len(x)/SR-.1),.1)];print(w,'end',np.round(e).astype(int))
