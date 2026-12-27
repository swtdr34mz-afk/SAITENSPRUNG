"""The same notes as in the reference recordings, for measuring only: python3 gegen.py w [from to]"""
import sys,os,json,pickle,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/saitensprung/tools')
from spieler import *;from raum import room;from pic import pics
OUT='/home/claude/neu/ref_%s.pkl'
def notes():
    from refs import INST,cb_notes,load
    for w in ('v2','va','vn','vc','cb'):
        _,p,m,tune,T,s,*_=INST[w];x=load(p)[:int(T*SR)];pickle.dump((x/abs(x).max(),m or cb_notes(),tune,T,s),open(OUT%w,'wb'))
MAP=dict(v2='cello',vc='cello',va='viola',vn='violin',cb='bass')
def ref(w,seed=3,span=17,**k):
    x,m,tune,T,s=pickle.load(open(OUT%w,'rb'));N=[]
    e=np.sqrt(np.convolve(x*x,np.ones(2880)/2880,'same'));L=20*np.log10(e+1e-5);top=np.percentile(L,97);V=np.clip(.92+(L-top)/span,.12,1.05);h=240
    for (a,q,f),(b,q2,_) in zip(m,m[1:]):
        if q is None: continue
        i=slice(int((a+.04)*SR),int(max(b,a+.06)*SR));N.append((a,b,q,float(np.percentile(V[i],65)),f!=0))
    B=BANKS.setdefault(MAP[w],Bank(MAP[w])) if MAP[w] in BANKS else BANKS.setdefault(MAP[w],Bank(MAP[w]))
    from scipy.ndimage import uniform_filter1d
    E=np.maximum(uniform_filter1d(V,4800),.12);tx=np.arange(0,len(V),h)
    y=play(B,N,seed=seed,tune=tune,span=span,secs=T,expr=(tx/SR,E[::h]),vib=VIB[MAP[w]],**{**STYLE[MAP[w]],**k});return x,coat(MAP[w],body(B,y,RING[MAP[w]])),N,s
BANKS={}
F3=60*2**(np.arange(0,24)/3)
PROF='/home/claude/neu/farbe.pkl';FARBE=pickle.load(open(PROF,'rb')) if os.path.exists(PROF) else {}
VIB=dict(cello=(10,5.4),bass=(7,5.),viola=(19,6.6),violin=(14,5.),violin2=(14,5.3))
STYLE=dict(cello=dict(haze=1.9,sul=1.,slide=0.,stroke=1,lay=1,hair=.75,bite=.34,push=.2),bass=dict(haze=2.2,slide=0.,stroke=1,lay=1,hair=.6,bite=.4,push=.12),viola=dict(haze=1.6,sul=1.,slide=0.,stroke=1,lay=1,hair=1.5,bite=.26),violin=dict(haze=.6,sul=1.,slide=0.,stroke=1,lay=1,hair=1.55,bite=.36,push=.2),violin2=dict(haze=.6,sul=1.,slide=0.,stroke=1,lay=1,hair=1.55,bite=.36))
RING=dict(cello=2.2,bass=1.,viola=1.6,violin=1.,violin2=1.)
ROOM=dict(v2=(.30,2.3),vc=(.22,1.8),va=(.26,1.5),vn=(.30,1.8),cb=(.24,1.6))
def coat(inst,y):
    if inst not in FARBE: return y
    from bank import minphase,FR
    return fftconvolve(y,minphase(np.interp(np.log2(np.maximum(FR,20)),np.log2(F3),FARBE[inst]))[:4000])[:len(y)]
def smooth(d,w=(.12,.22,.32,.22,.12)):
    d=np.pad(d,2,'edge');return np.convolve(d,w,'valid')
def third(x):
    S=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR);b=np.array([10*np.log10(S[(f>=c/1.122)&(f<c*1.122)].sum()+1e-12) for c in F3]);return b-10*np.log10(S.sum())
if __name__=='__main__':
    if not os.path.exists(OUT%'cb'): notes()
    if sys.argv[1]=='fit':
        for w in sys.argv[2:]:
            i=MAP[w];FARBE.setdefault(i,np.zeros(len(F3)))
            for _ in range(3):
                x,y,N,s=ref(w);q=room(y,*ROOM[w]).mean(1);c=slice(int(s[0]*SR),int(s[1]*SR));a=third(x[c]);d=a-third(q[c]);lo={'va':185,'vn':200,'v2':58,'vc':58,'cb':50}[w];d=np.where((F3<lo)|(a<-58),0,d);d=np.clip(smooth(d),-9,9);print(w,'off by %.1f dB'%np.sqrt((d[a>-45]**2).mean()));FARBE[i]=FARBE[i]+.8*d;FARBE[i]-=FARBE[i][7]*0
                pickle.dump(FARBE,open(PROF,'wb'))
            print(i,FARBE[i].round().astype(int))
        sys.exit()
    w=sys.argv[1];x,y,N,s=ref(w);a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else s
    q=room(y,*ROOM[w]).mean(1);c=slice(int(s[0]*SR),int(s[1]*SR));print('Hz  ',F3.astype(int));print('real',third(x[c]).round().astype(int));print('ours',third(q[c]).round().astype(int));print('diff',(third(x[c])-third(q[c])).round().astype(int))
    c=slice(int(a*SR),int(b*SR));pics([('REAL',x[c]),('OURS',q[c])],'/tmp/g_%s.png'%w,size=(20,7),lo=40,hi=9000)
