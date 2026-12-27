import sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.signal import stft
SR=48000
def pics(L,out,lo=30,hi=10000,nf=4096,hop=300,rng=80,cols=1,size=(18,5)):
    r=(len(L)+cols-1)//cols;fig,ax=plt.subplots(r,cols,figsize=(size[0],size[1]*r),squeeze=False)
    for (n,x),a in zip(L,ax.ravel()):
        x=x/(abs(x).max()+1e-9);f,t,Z=stft(x,SR,nperseg=nf,noverlap=nf-hop,nfft=nf*2);D=20*np.log10(abs(Z)+1e-7);m=D.max();a.pcolormesh(t,f[2:],D[2:],vmin=m-rng,vmax=m,cmap='magma',shading='auto',rasterized=True);a.set_yscale('log');a.set_ylim(lo,hi);a.set_title(n,fontsize=9)
    plt.tight_layout();plt.savefig(out,dpi=62);plt.close()
