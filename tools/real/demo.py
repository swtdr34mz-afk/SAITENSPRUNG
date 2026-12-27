"""One example: single notes, bound notes, a melody for every instrument, then quartet and orchestra."""
import sys,os,time,pickle,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/saitensprung/tools')
from gegen import *
B={}
def bank(i):
    if i not in B:
        b=B[i]=Bank(i)
        if i in FARBE:
            from spieler import FR
            b.ear=b.ear*10**(np.interp(np.log2(np.maximum(FR,20)),np.log2(F3),FARBE[i])/10);b.ear/=np.median(b.ear[(FR>150)&(FR<1500)])
    return B[i]
def line(M,beat,t=.0,rng=None,push=.012):
    """[(beats,key,strength,bound[,slide])] -> notes; nobody plays like a clock"""
    rng=rng or np.random.default_rng(1);o=[]
    for i,q in enumerate(M):
        d,k,v,b=q[:4];e=t+d*beat;nb=i+1<len(M) and M[i+1][3]
        if k is not None: a=t+(rng.normal()*push if i else 0);o.append([a,e if nb else e-min(.07,.12*d*beat),k,v,b]+list(q[4:5]))
        t=e
    for u,v in zip(o,o[1:]):
        if v[4]: u[1]=v[0]
    return [tuple(q) for q in o]
# the players inside the orchestra as approved on 27 Dec 2026: do not change
ORCH=dict(cello=dict(haze=.95,sul=1.),bass=dict(haze=1.8,slide=0.),viola=dict(haze=.85,sul=2.4,slide=.7),violin=dict(haze=.2,sul=2.2,slide=.6),violin2=dict(haze=.2,sul=1.6,slide=.5))
def solo(inst,N,seed=1,tail=3.,orch=False,**k):
    b=bank(inst);kw=dict(vib=VIB[inst],**{**(ORCH if orch else STYLE)[inst],**k});y=coat(inst,body(b,play(b,N,seed=seed,tail=tail,**kw),RING[inst]));return fett(inst,y) if kw.get('stroke') else y
WARM=dict(cello=(2.5,95,300),bass=(2.,60,170),viola=(3.,150,420),violin=(3.5,210,520),violin2=(3.,210,520))
def fett(inst,y):
    """full and dense: more belly, and what is quiet (hair, ringing strings) comes closer"""
    from bank import minphase,FR
    g,a,b=WARM[inst];l=np.log2(np.maximum(FR,20));c=g*np.clip((l-np.log2(a*.7))/(np.log2(a)-np.log2(a*.7)),0,1)*np.clip((np.log2(b*1.7)-l)/(np.log2(b*1.7)-np.log2(b)),0,1)-1.2*np.clip((l-np.log2(3000))/1,0,1)
    y=fftconvolve(y,minphase(c))[:len(y)];y=y/np.sqrt((y[abs(y)>1e-6]**2).mean())
    e=np.sqrt(np.maximum(sosfilt(butter(1,9,fs=SR,output='sos'),y*y),1e-6));d=y/np.maximum(e,.16);d=np.tanh(.75*d)/.75
    y=y*.72+d*.40*np.clip(e/.05,0,1);return sosfilt(butter(4,dict(cello=50,bass=33,viola=105).get(inst,165),'high',fs=SR,output='sos'),y)
def section(inst,N,seed=1,tail=3.5,**k): b=bank(inst);return body(b,play(b,N,seed=seed,tail=tail,vib=(0,5),slide=.0,life=.5,swell=2.6,**k),.4)
def singles(K,t=0,d=1.35,gap=.55,v=.72):
    o=[]
    for i,k in enumerate(K): o.append((t,t+d,k,v+.02*i,False));t+=d+gap
    return o,t
def scale(K,t,d,v=.62,last=1.3):
    o=[]
    for i,k in enumerate(K): e=t+d*(1+.10*np.sin(i*2.1));e+=last if i==len(K)-1 else 0;o.append((t,e,k,v+.16*np.sin(np.pi*i/(len(K)-1)),i>0));t=e
    return o,t
def fade(x,a=.01,b=.25): n=int(a*SR);m=int(b*SR);x=x.copy();x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None]**2;return x
def loud(x,target=-19.5):
    y=np.stack([sosfilt(butter(1,90,'high',fs=SR,output='sos'),x[:,c]) for c in(0,1)],1);n=int(.4*SR);e=np.array([(y[i:i+n]**2).mean() for i in range(0,len(y)-n,n//2)]);e=e[e>e.max()*.02];return x*10**((target-10*np.log10(e.mean()*2))/20)
MEL=dict(
 cello=(.80,[(1.5,48,.72,0),(.5,50,.66,1),(2,51,.80,1),(1,50,.70,0),(1,48,.66,1),(2,43,.70,1),(1.5,44,.72,0),(.5,46,.72,1),(1.5,48,.80,1),(.5,46,.72,1),(1,44,.70,0),(1,41,.70,1),(1.5,43,.74,0),(.5,39,.66,1),(4,36,.78,1)]),
 violin=(.72,[(1,62,.62,0),(1,69,.72,1),(1.5,70,.80,1),(.5,69,.72,1),(1,67,.68,1),(2,65,.70,0),(.5,64,.62,1),(.5,65,.66,1),(1,67,.72,1),(1,62,.66,1),(1,70,.74,0),(2,74,.90,1),(.5,72,.82,1),(.5,70,.78,1),(1,69,.74,1),(.5,67,.68,0),(.5,65,.66,1),(1,64,.66,1),(3.5,62,.68,1)]),
 viola=(.78,[(1.5,55,.70,0),(.5,57,.66,1),(2,58,.78,1),(1,57,.68,1),(1,55,.66,0),(2,50,.72,1),(1,51,.70,0),(1,58,.82,1),(1.5,57,.76,1),(.5,55,.70,1),(1,54,.70,0),(1,57,.72,1),(3.5,55,.74,1)]),
 bass=(.86,[(2,28,.80,0),(1,35,.72,0),(1,36,.72,1),(2,33,.78,0),(1,31,.72,1),(1,30,.70,1),(1.5,31,.76,0),(.5,33,.70,1),(1,35,.74,1),(1,30,.72,0),(3.5,28,.84,1)]))
SING=dict(cello=(36,43,48),violin=(57,69,76),viola=(50,57,65),bass=(28,33,40))
SCAL=dict(cello=((36,38,39,41,43,44,46,48,46,44,43,41,39,38,36),.42),violin=((57,59,60,62,64,65,67,69,67,65,64,62,60,59,57),.34),viola=((48,50,51,53,55,56,58,60,58,56,55,53,51,50,48),.38),bass=((28,30,31,33,35,36,38,40,38,36,35,33,31,30,28),.46))
WET=dict(cello=(.30,2.2),violin=(.30,1.9),viola=(.28,1.8),bass=(.24,1.9))
def part(i,seed):
    rng=np.random.default_rng(seed);a,t=singles(SING[i]);b,t=scale(*[SCAL[i][0]],t+.35,SCAL[i][1]);t+=.75;m=line(MEL[i][1],MEL[i][0],t,rng);y=solo(i,a+b+m,seed);print(i,'single 0.0, bound %.1f, melody %.1f, length %.1f'%(a[-1][1]+.9,t,len(y)/SR));return loud(fade(room(y,*WET[i],width=.3,seed=5+len(i)))),(0,b[0][0],m[0][0])
def quartet(seed=2):
    b=.80;P=dict(
     v1=[(3,72,.70,0),(1,74,.68,1),(2,75,.76,1),(1,72,.70,1),(1,68,.66,0),(1.5,77,.82,1),(.5,75,.76,1),(2,72,.72,1),(3,71,.74,0),(1,67,.64,1),(1.5,72,.70,0),(.5,75,.74,1),(2,79,.88,1),(2,80,.90,0),(1,77,.80,1),(1,75,.76,1),(3,74,.76,0),(.5,72,.70,1),(.5,71,.68,1),(4.5,72,.72,1)],
     v2=[(4,63,.58,0),(2,63,.60,0),(2,68,.64,1),(4,65,.62,0),(2,62,.60,0),(2,65,.62,1),(2,63,.60,0),(2,67,.66,1),(4,68,.68,0),(2,67,.62,0),(2,65,.60,1),(4.5,64,.62,1)],
     va=[(4,55,.58,0),(3,60,.62,1),(1,58,.58,1),(2,60,.60,0),(2,56,.60,1),(4,55,.60,0),(2,60,.60,0),(2,63,.66,1),(2,60,.64,0),(2,60,.62,0),(2,60,.60,0),(2,59,.60,1),(4.5,55,.60,0)],
     vc=[(3,48,.66,0),(1,46,.60,1),(3,44,.66,1),(1,43,.62,1),(4,41,.68,0),(3,43,.70,0),(1,47,.62,1),(2,48,.68,0),(2,46,.68,1),(2,44,.72,0),(2,41,.72,1),(4,43,.72,0),(4.5,36,.76,1)])
    I=dict(v1=('violin',-.85,.0),v2=('violin2',-.40,.018),va=('viola',.38,.012),vc=('cello',.80,.006));G=dict(v1=1.,v2=.72,va=.80,vc=1.05);o=None
    for j,(p,(inst,pan,late)) in enumerate(I.items()):
        N=line(P[p],b,.05+late,np.random.default_rng(seed+j),.020);y=solo(inst,N,seed*7+j,tail=4.);y=y/np.sqrt((y[y!=0]**2).mean())*G[p];z=room(y,.42,2.1,1.1,pan,.45,seed=20+j);n=len(z) if o is None else min(len(o),len(z));o=z[:n] if o is None else o[:n]+z[:n]
    return loud(fade(balance(o,'quartet')))
def orchestra(seed=4):
    b=.98
    P=dict(
     violins=[(3,69,.72,0),(1,72,.72,1),(2,74,.80,1),(2,70,.74,1),(2,70,.76,0),(1,72,.76,1),(1,74,.80,1),(3,76,.86,0),(1,73,.76,1),(5,74,.84,1)],
     violins_=[(4,65,.62,0),(4,65,.64,1),(2,62,.62,0),(2,67,.66,1),(2,69,.70,0),(2,67,.66,1),(5,65,.68,1)],
     violas=[(4,57,.62,0),(4,58,.64,1),(4,55,.64,0),(3,57,.68,0),(1,61,.66,1),(5,62,.70,1)],
     celli=[(4,50,.66,0),(4,46,.68,1),(4,43,.70,0),(4,45,.72,0),(5,38,.78,1)])
    BS=[(4,26,.72,0),(4,34,.74,0),(4,31,.74,0),(4,33,.78,0),(5,26,.84,0)]
    W=dict(violins=(-.45,1.),violins_=(-.15,.66),violas=(.25,.74),celli=(.50,1.0));o=np.zeros((int((21*b+5)*SR),2))
    def add(y,pan,g,s,w=.5):
        y=y/np.sqrt((y[abs(y)>0]**2).mean())*g;z=room(y,w,2.6,1.5,pan,.5,seed=40+s);n=min(len(o),len(z));o[:n]+=z[:n]
    for j,(p,(pan,g)) in enumerate(W.items()): 
        N=line(P[p],b,.06,np.random.default_rng(seed+j),.02);i=p.rstrip('_');add(section(i,N,seed+j),pan,g,j)
        si={'violins':'violin' if p=='violins' else 'violin2','violas':'viola','celli':'cello'}[i]
        for q in range(2):                                  # single players whom you can make out in the crowd
            r=np.random.default_rng(seed*31+j*5+q);M=line(P[p],b,.06+.03*r.random(),r,.030);add(solo(si,M,seed*3+j*11+q,tail=4.,tune=.05*r.normal(),life=1.5,orch=True),pan+.25*r.normal(),g*(.40 if q==0 else .30),j+9+q*4,.55)
    for q in range(3): r=np.random.default_rng(70+q);add(solo('bass',line(BS,b,.05+.03*r.random(),r,.02),80+q,tail=4.,tune=.03*r.normal(),orch=True),.62-.1*q,1.05,30+q)
    return loud(fade(balance(o,'orchestra')),-18.5)
ZIEL=dict(orchestra=[-18,-15.5,-13,-11.5,-10.5,-10,-11,-11,-11.5,-12.5,-13.5,-14.5,-16,-18,-19,-20,-21.5,-24,-27.5,-31.5,-36,-40.5,-44.5,-47],quartet=[-30,-26,-21,-18,-15,-13,-11,-9,-10,-11,-14,-16,-17,-19,-20,-21,-23,-25,-28,-32,-37,-42,-47,-50])
def balance(x,w,amt=.85):
    """the warmth of the references (measured values only)"""
    from bank import minphase,FR
    for _ in range(2):
        d=np.clip((np.array(ZIEL[w])-smooth(third(x.mean(1))))*amt,-9,9);d=smooth(d);h=minphase(np.interp(np.log2(np.maximum(FR,20)),np.log2(F3),d))[:4000];x=np.stack([fftconvolve(x[:,c],h)[:len(x)] for c in(0,1)],1)
    return x
def save(x,p):
    pk=abs(x).max();x=x*min(1,.84/pk);sf.write('/tmp/d.wav',x,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/d.wav','-b:a','256k',p]);return pk
if __name__=='__main__':
    want=sys.argv[1:] or ['cello','violin','viola','bass','quartet','orchestra'];t0=time.time()
    for w in want:
        x,m=part(w,dict(cello=3,violin=5,viola=6,bass=8)[w]) if w in SING else ((quartet() if w=='quartet' else orchestra()),(0,));pickle.dump((x.astype(np.float32),m),open('/tmp/teil_%s.pkl'%w,'wb'));print(w,'%.1f s, peak %.2f, took %.0f'%(len(x)/SR,abs(x).max(),time.time()-t0))
