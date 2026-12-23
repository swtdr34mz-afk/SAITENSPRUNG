"""Listening examples, our own music. python3 demos.py [number ...]"""
import subprocess,sys;from truth import *
OUT='/home/claude/work/out/'
def curve(p,T,rate=40): t=np.arange(0,T,1/rate);return t,np.interp(t,[a for a,_ in p],[b for _,b in p])
def line(notes,inst,b,breath,who=0,ln=1,start=.25,tail=2.4,seed=1,**k):
    """notes: (beats, key|None, strength, bound to the next one?); breath: (beat, 0..1)"""
    E=[];t=start;g=np.random.default_rng(seed+inst*7)
    for n,(d,key,v,bd) in enumerate(notes):
        h=t+(g.normal()*.010 if n else 0)
        if key is not None: E+=[(h,'on',inst,key,v,who,ln),(t+d*b+(.035 if bd else -.05-.03*d*b),'off',inst,key)]
        t+=d*b
    T=t+tail;a,x=curve([(start+p*b,q) for p,q in breath],T);E+=[(u,'set','expr',c) for u,c in zip(a,x)]
    q=dict(room=0,stage=0,sag=0,volume=.5,vib=.5,vibHz=5.5,attack=.45,life=.55);q.update(k);return render(E,T,**q)
def group(chords,b,breath,parts,start=.3,tail=4,extra=None,**k):
    """chords: (beats, keys, strength); parts(key)->[(inst, players)]"""
    E=[];t=start;g=np.random.default_rng(3)
    for d,keys,v in chords:
        for key in keys:
            for inst,n in parts(key): h=t+abs(g.normal())*.012;E+=[(h,'on',inst,key,float(np.clip(v+g.normal()*.02,.05,1)),n,0),(t+d*b+.02,'off',inst,key)]
        t+=d*b
    T=t+tail;a,x=curve([(start+p*b,q) for p,q in breath],T);E+=[(u,'set','expr',c) for u,c in zip(a,x)]
    q=dict(room=0,stage=0,sag=0,volume=.11,vib=.42,vibHz=5.3,attack=.3,life=.6);q.update(k);return render(E,T,**q)
def mix(*xs):
    n=max(len(x) for x,_ in xs);y=np.zeros((n,2),'f4')
    for x,g in xs: y[:len(x)]+=x*g
    return y
_r=None
def roomy(x,room=.2,size=.42,stage=.35):
    """the plugin's own stage and reverb"""
    x=np.asarray(x,'f4');n=len(x);l=np.zeros(n,'f4');r=np.zeros(n,'f4');P=lambda a:a.ctypes.data_as(C.c_void_p);a=np.ascontiguousarray(x[:,0]);b=np.ascontiguousarray(x[:,1]);L.space(P(a),P(b),n,C.c_float(room),C.c_float(size),C.c_float(stage),P(l),P(r));return np.stack([l,r],1)
def save(x,name,peak=.8):
    x=x/abs(x).max()*peak;e=np.where(abs(x).max(1)>1e-3)[0][-1];x=x[:min(len(x),e+4800)].copy();f=min(len(x),9600);x[-f:]*=np.linspace(1,0,f)[:,None]**2;sf.write('/tmp/o.wav',x,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/o.wav','-b:a','256k',OUT+name+'.mp3']);e_,q=band(x.mean(1));print(name,round(len(x)/SR,1),'s; bands',q.round().astype(int))
def d1():
    x=load(REF);x=x/abs(x).max();y,_=ours(x,vib=.5,attack=.6);R=dict(room=.10,size=.36,stage=.25);a=roomy(np.stack([x,x],1)*.3,**R);b=roomy(y,**R);return np.concatenate([a,np.zeros((30000,2)),fit_room(b,a)])
def deep(k): return [(CB,5),(VC,4)] if k<41 else [(VC,6)] if k<52 else [(VC,4),(VA,4)] if k<60 else [(VA,6)]
def d2():
    c=[(4,(26,38,45,53,57),.5),(4,(34,41,50,53,62),.55),(4,(31,43,46,55,58),.6),(4,(33,45,49,52,61),.68),(4,(26,38,50,57,65),.8),(2,(29,41,48,57,64),.8),(2,(28,40,48,55,64),.74),(4,(34,41,50,57,62),.6),(6,(26,38,45,53,57,62),.45)]
    return roomy(group(c,1.05,[(0,.35),(2,.85),(4,.7),(6,1),(8,.75),(10,1),(13,.8),(17,1),(20,1),(24,.85),(28,.75),(30,.9),(33,.5),(34,.25)],deep),room=.26,size=.50,stage=.5)
def d3():
    n=[(1.5,50,.55,1),(.5,53,.55,1),(2,57,.65,1),(1,55,.6,1),(1,53,.55,1),(3,52,.6,0),(1,None,0,0),(1.5,53,.6,1),(.5,57,.6,1),(2,62,.78,1),(1,60,.7,1),(1,57,.65,1),(3.5,58,.75,0),(.5,57,.6,1),(1.5,55,.62,1),(.5,53,.6,1),(1,52,.6,1),(1,49,.65,1),(2,50,.6,1),(1,45,.55,1),(1,43,.6,1),(1,41,.65,1),(1,40,.65,1),(5,38,.6,0)]
    return roomy(line(n,VC,.78,[(0,.7),(3,1),(8,.65),(9,.55),(10,.85),(14,1.08),(18,.9),(20,.75),(24,1),(29,.75),(33,1),(36,.45),(38,.2)],slide=.14,vib=.55),room=.13,size=.42,stage=.3)
def d4():
    n=[(2,67,.5,1),(1,72,.6,1),(1,74,.6,1),(3,75,.7,1),(1,74,.6,0),(1.5,72,.6,1),(.5,70,.55,1),(2,67,.55,0),(2,65,.55,1),(1,68,.6,1),(1,72,.65,1),(2,79,.85,1),(1,77,.8,1),(1,75,.75,1),(1.5,74,.72,1),(.5,72,.65,1),(1,71,.65,1),(1,74,.65,1),(4,72,.55,0),(1,None,0,0),(.5,60,.6,0),(.5,63,.6,0),(.5,67,.65,0),(.5,72,.7,0),(3,75,.75,1),(1,74,.65,1),(4,72,.5,0)]
    return roomy(line(n,VN,.74,[(0,.6),(4,1),(8,.75),(12,.65),(16,1),(18,1.05),(22,.85),(24,.75),(28,.35),(29,.8),(32,.9),(34,.8),(37,.25)],slide=.12,vib=.5),room=.14,size=.42,stage=.3)
def d5():
    n=[(2,55,.5,1),(1,58,.55,1),(3,62,.65,1),(1,60,.6,1),(1,58,.55,1),(3,57,.55,0),(1,55,.5,1),(1,57,.55,1),(1,58,.6,1),(2.5,65,.75,1),(.5,63,.65,1),(1,62,.65,1),(1,58,.6,1),(2,55,.55,1),(1,53,.55,1),(1,54,.6,1),(5,55,.5,0)]
    return roomy(line(n,VA,.8,[(0,.6),(4,1),(9,.7),(13,1.05),(18,.8),(22,.7),(26,.25)],vib=.5),room=.14,size=.42,stage=.3)
def full(k): return [(CB,5)] if k<40 else [(VC,5)] if k<52 else [(VC,3),(VA,4)] if k<58 else [(VA,5)] if k<64 else [(VN,6)]
def d6():
    c=[(4,(38,45,53,57,62,69),.55),(4,(34,46,53,58,65,70),.6),(4,(36,48,55,60,67,76),.68),(4,(33,45,52,57,64,73),.74),(4,(38,50,57,62,65,74),.82),(2,(31,43,55,58,62,70,79),.86),(2,(36,48,55,64,67,76),.86),(4,(29,41,53,57,60,69,77),.95),(4,(33,45,52,57,61,67,76),.95),(7,(26,38,50,57,62,65,69,74,81),.95)]
    return roomy(group(c,.86,[(0,.18),(4,.35),(8,.45),(12,.62),(16,.75),(20,.85),(24,.95),(28,1.05),(32,1.05),(35,.95),(39,.35)],full,volume=.075),room=.24,size=.48,stage=.45)
def d7():
    b=.27;E=[];g=np.random.default_rng(2);t=.2;bass=[38,38,34,36];ch=[(50,57,62,65),(50,57,62,65),(50,53,58,65),(48,55,60,64)]
    for bar in range(8):
        r=bass[bar%4];c=ch[bar%4];v0=.45+.06*bar
        for i in range(8):
            a=v0+(.18 if i in(0,3,6) else 0);u=t+i*b
            for ins,k,n in[(CB,r,4)]*(i in(0,3,6))+[(VC,c[0] if i%2==0 else r+12,5),(VA,c[1+(i%3>0)],5)]+([(VN,c[2]+12*(i in(3,6)),6),(VN,c[3]+(12 if bar>=6 else 0),6)] if bar>=2 else []): E+=[(u+abs(g.normal())*.004,'on',ins,k,min(1,a),n,0),(u+b*.8,'off',ins,k)]
        t+=8*b
    x=render(E,t+1,room=0,stage=0,sag=0,volume=.10,art=SPIC,attack=.75,life=.55,vib=.2)
    E=[];T=.1
    for k,d,v in [(38,2,.6),(45,1,.5),(50,1,.5),(53,2,.6),(50,1,.5),(45,1,.5),(34,2,.6),(41,1,.5),(46,1,.5),(50,2,.6),(46,1,.5),(41,1,.5),(33,2,.6),(40,1,.5),(45,1,.5),(49,2,.6),(52,1,.5),(55,1,.55),(38,6,.65)]: E.append((T,'on',CB if k<41 else VC,k,v,4,0));T+=d*b*.95
    for i,(k,q) in enumerate([(69,2),(65,6),(74,10),(70,14),(76,18),(73,22),(74,24),(77,24),(81,24)]): E.append((.1+q*b*.95,'on',VN,k,.55,6,0))
    p=render(E,T+2,room=0,stage=0,sag=0,volume=.55,art=PIZZ,life=.5);p*=.8*abs(x).max()/abs(p).max();R=dict(room=.17,size=.42,stage=.4);return np.concatenate([roomy(x,**R),roomy(p,**R)])
def d8():
    c=[(8,(38,45,50,57),.5),(8,(38,46,50,58,65),.6),(8,(38,45,51,57,63,69),.75),(8,(37,45,52,58,64,67,73),.9),(6,(38,50,57,62,65,69,74),.95)]
    return roomy(group(c,.42,[(0,.12),(8,.35),(16,.55),(24,.8),(31.5,1.08),(32,.9),(36,1),(38,.6)],full,art=TREM,volume=.08,vib=.3),room=.2,size=.45,stage=.45)
def d9():
    n=[(3,43,.5,1),(1,41,.5,1),(3,38,.55,1),(1,36,.55,1),(4,34,.6,0),(2,33,.6,1),(2,31,.65,1),(4,29,.65,1),(6,28,.6,0)]
    return roomy(line(n,CB,.62,[(0,.7),(6,1),(12,.8),(18,1),(24,.3)],vib=.35),room=.13,size=.42,stage=.3)
D={1:('1 Vergleich - erst echter Geiger dann wir',d1),2:('2 Tiefer Streicherchor',d2),3:('3 Cello solo',d3),4:('4 Geige solo',d4),5:('5 Bratsche solo',d5),6:('6 Grosses Streichorchester',d6),7:('7 Spiccato dann Pizzicato',d7),8:('8 Tremolo bis zum Knall',d8),9:('9 Kontrabass solo ganz tief',d9)}
if __name__=='__main__':
    for k in [int(a) for a in sys.argv[1:]] or D: save(D[k][1](),D[k][0])
