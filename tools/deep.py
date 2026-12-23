"""Note by note instead of on average.  belly: energy in four regions against the whole take's loudness; crunch: how much the envelope inside a band trembles
at 12-40, 40-90, 90-250 Hz (the hair); python3 deep.py [v2 va vn cb]"""
from refs import *;from scipy.signal import butter,sosfiltfilt
BANDS=((50,130),(130,300),(300,800),(800,2500),(2500,7000))
def bands(s): N=len(s);S=abs(np.fft.rfft(s*np.hanning(N)))**2/N**2;f=np.fft.rfftfreq(N,1/SR);return np.array([10*np.log10(S[(f>=a)&(f<b)].sum()*N+1e-14) for a,b in BANDS])
def crunch(s):
    o=[]
    for a,b in ((250,900),(900,2500),(2500,6000)):
        y=sosfiltfilt(butter(4,[a,b],'band',fs=SR,output='sos'),s);e=np.abs(np.fft.ifft(np.fft.fft(y)*2*(np.fft.fftfreq(len(y))>0)));e=e[1500:-1500];e=e/e.mean()-1;n=len(e);E=abs(np.fft.rfft(e*np.hanning(n)))**2/n**2*8/3*2;g=np.fft.rfftfreq(n,1/SR);o+=[np.sqrt(E[(g>=u)&(g<v)].sum())*100 for u,v in((12,40),(40,90),(90,250))]
    return np.array(o)
if __name__=='__main__':
    for w in [a for a in sys.argv[1:] if a in INST] or ['v2','va','vn','cb']:
        x,y,m=pair(w);z=y.mean(1);s=INST[w][5];a=slice(int(s[0]*SR),int(s[1]*SR));z=z*np.sqrt((x[a]**2).mean()/(z[a]**2).mean());print('==',w);D=[];CR=[];CO=[]
        for (t,k,_),(u,_,_) in zip(m,m[1:]):
            if k is None or u-t<.16: continue
            i,j=int((t+.05)*SR),int((u-.01)*SR);p,q=bands(x[i:j]),bands(z[i:j]);D.append(p-q)
            if u-t>.6: CR.append(crunch(x[i:min(j,i+int(2*SR))]));CO.append(crunch(z[i:min(j,i+int(2*SR))]))
            if w!='cb' and u-t>.35: print('  %5.1fs key %d %.1fs real %s ours %s'%(t,k,u-t,p.round().astype(int),q.round().astype(int)))
        D=np.array(D);print(' real minus ours, dB per region: median',np.median(D,0).round(1),'spread',D.std(0).round(1));
        if CR: print(' crunch %% real',np.mean(CR,0).round().astype(int),'\n          ours',np.mean(CO,0).round().astype(int))
