"""Real above ours as pictures: python3 see.py w from to out.png"""
from refs import *;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.signal import stft
def pic(x,y,a,b,out,names=('REAL','OURS'),top=9000):
    fig,ax=plt.subplots(2,1,figsize=(17,12),sharex=True);R=None
    for s,q,n in zip((x,y),ax,names):
        s=s[int(a*SR):int(b*SR)];s=s/s.std();f,t,Z=stft(s,SR,nperseg=4096,noverlap=4096-400);D=20*np.log10(abs(Z)+1e-7);R=R or D.max();q.pcolormesh(t+a,f[1:],D[1:],vmin=R-75,vmax=R,cmap='magma',shading='auto',rasterized=True);q.set_yscale('log');q.set_ylim(35,top);q.set_title(n)
    plt.tight_layout();plt.savefig(out,dpi=70);plt.close()
if __name__=='__main__':
    w,a,b,o=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];x,y,m=pair(w);pic(x,y.mean(1),a,b,o)
