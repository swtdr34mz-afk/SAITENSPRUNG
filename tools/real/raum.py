"""A room: early walls and a dark tail, different left and right"""
import numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000
def ir(t60=1.6,size=1.,seed=5,dark=3200,pre=.012):
    r=np.random.default_rng(seed);n=int((t60*1.25+.2)*SR);o=np.zeros((n,2));t=np.arange(n)/SR
    for c in range(2):
        for f0,f1,d in((0,250,1.12),(250,900,1.),(900,2600,.80),(2600,6000,.52),(6000,16000,.28)):
            x=r.normal(size=n)
            if f0: x=sosfilt(butter(2,f0,'high',fs=SR,output='sos'),x)
            x=sosfilt(butter(2,f1,fs=SR,output='sos'),x);o[:,c]+=x*10**(-3*t/(t60*d))
        o[:,c]*=np.clip((t-pre*size)/(.045*size),0,1)**1.3
        e=np.zeros(n)
        for i in range(14): q=pre*size*(.5+.2*r.random())+.055*size*r.random()**1.2;e[int(q*SR)]+=r.choice((-1,1))*.55*(.012/(q+.006))**.6
        o[:,c]=o[:,c]/np.sqrt((o[:,c]**2).sum());e=sosfilt(butter(1,5200,fs=SR,output='sos'),e);o[:,c]+=.55*e/np.sqrt((e**2).sum())
    return o
IR={}
def room(x,wet=.3,t60=1.6,size=1.,pan=0.,width=.25,seed=5):
    """x mono -> stereo; a wooden instrument does not shine from one point"""
    k=(t60,size,seed)
    if k not in IR: IR[k]=ir(t60,size,seed)
    h=IR[k];g=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*2**.5
    r=np.random.default_rng(seed+1);d=np.zeros((int(.022*SR),2));d[0]=1
    for c in range(2):
        for _ in range(9): d[int((.0007+.020*r.random()**1.6)*SR),c]+=width*r.normal()*.45
    dry=np.stack([fftconvolve(x,d[:,c])[:len(x)]*g[c] for c in range(2)],1);w=np.stack([fftconvolve(x,h[:,c])[:len(x)] for c in range(2)],1)
    return dry+wet*w*x.std()/(w.std()+1e-9)*1.0
