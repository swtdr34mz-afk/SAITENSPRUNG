"""The three references (outside the repo) against ours, same notes, same room.   python3 refs.py [fit] [vn vc cb]
prints: colour in third octaves, how the level moves, vibrato, order of the sound (overtones against what lies between), pulse"""
from geige import *;import geige,json,os,re as Q;from micro import micro
C_=[(1.0,43,0),(2.17,39,0),(2.42,45,1),(3.10,46,1),(3.68,48,1),(4.46,46,1),(4.60,45,1),(5.80,46,0),(6.65,48,1),(6.97,46,1),(7.66,36,0),(7.90,45,1),(8.64,39,0),(8.80,45,1),(9.05,55,0),(9.33,54,1),(9.58,55,1),(10.50,36,0),(10.66,37,1),(10.78,49,1),(11.34,46,1),(11.52,45,1),(12.26,43,1),(12.55,42,1),(12.90,45,0),(13.24,43,1),(13.68,39,0),(14.0,41,1),(14.72,38,0),(15.54,40,1),(15.66,42,1),(15.90,45,1),(16.34,43,0),(16.64,42,1),(17.06,39,0),(17.95,45,0),(18.22,39,0),(18.40,38,1),(18.98,40,0),(19.22,42,1),(19.57,45,1),(20.32,50,0),(20.44,52,1),(20.72,54,1),(21.14,57,1),(21.64,38,0),(21.88,62,0),(22.35,64,1),(23.60,66,1),(25.22,69,1),(27.0,None,0)]
PF=os.path.dirname(os.path.abspath(__file__))+'/play.json';PLAY=json.load(open(PF)) if os.path.exists(PF) else {}   # how strong the real player took each note (fitted by partials.py)
def line_(x,M,inst,tune,span,base=.84,**k):
    r=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(3600)/3600,'same'))+1e-6);top=np.percentile(r,97);E=[]
    for (a,key,bd),(b,k2,b2) in zip(M,M[1:]):
        if key is None: continue
        v=float(np.clip(base+(np.percentile(r[int((a+.04)*SR):int(b*SR)],65)-top)/26+PLAY.get(str(inst),{}).get('%.2f'%a,0),.15,1.05));E+=[(a-.02,'on',inst,key,v,0,1),(b+(.012 if b2 else -.03),'off',inst,key)]
    q=dict(room=0,stage=0,sag=0,volume=.4,vib=.45,vibHz=4.9,attack=.45,life=.6,slide=.5,bend=tune);q.update(k);return render(E,span,quiet=True,**q)
def cb_notes(): N=J['notes'];return [(a,k,0 if i%8==0 else 1) for i,(a,b,k,l) in enumerate(N)]+[(N[-1][1],None,0)]
C2_=[(.86,53,0),(1.05,55,1),(1.10,53,1),(1.27,55,1),(3.57,53,0),(4.06,51,1),(4.28,50,1),(4.52,48,1),(4.75,47,1),(6.05,48,1),(8.85,None,0),(11.33,36,0),(16.60,47,0),(17.25,50,1),(17.45,49,1),(17.66,53,1),(18.12,48,0),(18.40,47,1),(18.75,48,1),(18.95,None,0)]
B_=[(1.03,63,0),(2.40,51,1),(3.72,50,1),(4.12,55,1),(4.47,54,1),(5.0,48,0),(5.25,60,1),(6.36,57,1),(7.52,55,1),(8.42,54,1),(8.95,55,1),(10.45,None,0)]
INST={'va':(VA,'/home/claude/work/BRATSCHE.wav',B_,.20,10.6,(1.1,10.4),'VIOLA',110,(.15,.44,.30)),'v2':(VC,'/home/claude/work/CELLO2.wav',C2_,.16,18.95,(.9,18.7),'CELLO',55,(.20,.50,.34)),'vn':(VN,REFV,M,-.08,40,(1,39),'VIOLIN',150,(.17,.46,.34)),'vc':(VC,'/home/claude/work/CELLO.wav',C_,.22,27.4,(1.05,26.5),'CELLO',55,(.12,.42,.25)),'cb':(CB,REFB,None,J['tune'],28.5,(2.7,28),'BASS',55,(.16,.46,.3))}
def pair(w,**k):
    inst,p,m,tune,T,s,nm,lo,R=INST[w];x=load(p);x=x[:int(T*SR)]/abs(x).max();m=m or cb_notes();y=demos.roomy(line_(x,m,inst,tune,T,**k),room=R[0],size=R[1],stage=R[2]).astype(float);return x,y,m
def stats(x,m,tune,lo):
    """in notes longer than .5 s: moves of the level, order"""
    from body import f0,partials;o=[]
    for (a,k,_),(b,_,_) in zip(m,m[1:]):
        if k is None or b-a<.36: continue
        s=x[int((a+.10)*SR):int((b-.03)*SR)];w=int(.012*SR);e=20*np.log10(np.sqrt(np.convolve(s**2,np.ones(2*w)/w/2,'valid'))[::240]+1e-9);t=np.arange(len(e));e=e-np.polyval(np.polyfit(t,e,2),t);hz=440*2**((k+tune-69)/12);s=s[:int(1.2*SR)];F,_=f0(s,hz*.96,hz*1.04);P,N=partials(s,F,cents=45);h=10*np.log10(np.maximum(P,1e-20)/np.maximum(N,1e-20));f=np.arange(1,len(P)+1)*F;g=lambda a,b:h[(f>a)&(f<b)].mean() if ((f>a)&(f<b)).any() else np.nan;o.append((e.std(),g(80,600),g(600,2000),g(2000,5000)))
    return np.nanmedian(o,0).round(1)
if __name__=='__main__':
    ws=[a for a in sys.argv[1:] if a in INST] or list(INST);fit='fit' in sys.argv
    for w in ws:
        inst,p,_,tune,T,s,nm,lo,_=INST[w];x,y,m=pair(w);z=y.mean(1);sl=slice(int(s[0]*SR),int(s[1]*SR));f,a=third(x[sl],lo=lo,n=int(3*np.log2(14000/lo)));_,b=third(z[sl],lo=lo,n=len(a));d=a-b
        print(w,'moves dB, order low/mid/high: real',stats(x,m,tune,lo),'ours',stats(z,m,tune,lo));print('  Hz  ',f.astype(int));print('  diff',d.round().astype(int))
        if fit:
            p=os.path.dirname(os.path.abspath(__file__))+'/../dsp/wood.inc';t=open(p).read();r=Q.search(r'W_%s_SOLO\[NW\] = \{(.*?)\}'%nm,t);v=np.array([float(q.rstrip('f')) for q in r[1].split(',')]);hz=30*2**(np.arange(112)/12);d=np.where(a<-46,d*.4,d);d=d*np.clip(np.log2(f/1900)/.6,0,1) if 'top' in sys.argv else d;v=v+np.clip(np.interp(np.log2(hz),np.log2(f),d),-8,8)*.6;open(p,'w').write(t.replace(r[1],','.join('%.1ff'%q for q in v)))
