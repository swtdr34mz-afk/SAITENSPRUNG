import sys;sys.path.insert(0,'/home/claude/neu')
import demo,numpy as np;from demo import *;from scan import f0track
for i,s in dict(cello=3,violin=5,viola=6,bass=8).items():
    rng=np.random.default_rng(s);a,t=singles(SING[i]);b,t=scale(SCAL[i][0],t+.35,SCAL[i][1]);t+=.75;N=a+b+line(MEL[i][1],MEL[i][0],t,rng);D={};y=solo(i,N,s,detail=D);o=[];L=[];late=[]
    for q in D['N']:
        d=q['b']-q['a'];f=440*2**((q['k']-69)/12);n=int(max(.12,5/f)*SR);u=int((q['a']+min(.5*d,.4))*SR);z=y[u-n//2:u+n+n//2];tr=f0track(z,f,480,min(n,len(z)-600));o.append(round(float(1200*np.log2(np.median(tr[:,0])/f))));L.append(round(float(20*np.log10(z.std()+1e-9))))
        e=np.sqrt(np.convolve(y[int(q['a']*SR):int((q['a']+.5)*SR)]**2,np.ones(1200)/1200,'same'));late.append(int(1000*np.argmax(e>.5*e.max())/SR) if not q['bd'] else 0)
    L=np.array(L);print(i,'cents',o,'\n   level',(L-int(np.median(L))).tolist(),'\n   half strength after ms',[l for l in late if l],'in step',D['info'])
