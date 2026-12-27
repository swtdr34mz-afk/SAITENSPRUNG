"""What the approved examples measure, as constants for the plugin: levels before the parallel compressor, levels of the sections, the balance curves"""
import json,demo as D,numpy as np
from demo import *
C=dict(fett={},sec={},orch={},bal={});rms=lambda y:float(np.sqrt((y[abs(y)>1e-6]**2).mean()))
f0=D.fett
def fett(i,y):
    C['fett'].setdefault(i,[]).append(rms(y));z=f0(i,y);C.setdefault('out',{}).setdefault(i,[]).append(rms(z));return z
D.fett=fett;s0=D.section;o0=D.solo
def section(i,N,seed=1,**k): y=s0(i,N,seed,**k);C['sec'].setdefault(i,[]).append(rms(y));return y
def solo(i,N,seed=1,**k):
    y=o0(i,N,seed,**k)
    if k.get('orch'): C['orch'].setdefault(i,[]).append(rms(y))
    return y
D.section=section;D.solo=solo
def balance(x,w,amt=.85):
    from bank import minphase,FR
    s=0;C.setdefault('mix',{})[w]=float(x.std())
    for _ in range(2): d=np.clip((np.array(ZIEL[w])-smooth(third(x.mean(1))))*amt,-9,9);d=smooth(d);s=s+d;h=minphase(np.interp(np.log2(np.maximum(FR,20)),np.log2(F3),d))[:4000];x=np.stack([fftconvolve(x[:,c],h)[:len(x)] for c in(0,1)],1)
    C['bal'][w]=[round(float(q),2) for q in s];return x
D.balance=balance
D.quartet();D.orchestra()
for i,s in(('cello',3),('violin',5),('viola',6),('bass',8)):
    N,_=scale(SCAL[i][0],.1,SCAL[i][1]);D.solo(i,N,s)
json.dump(C,open('eich.json','w'),indent=1);print(json.dumps(C))
