"""Listening round 4: references next to ours, then our own music with independent voices.  python3 round4.py [name ...]"""
from refs import *;import demos
from demos import roomy,save,mix,curve
def voice(notes,inst,who,ln,b,start=.4,breath=None,tail=5,seed=0,**k):
    """notes (beats, key|None, strength, bound?)"""
    E=[];t=start;g=np.random.default_rng(seed+inst*11+ln);live=False
    for n,(d,key,v,bd) in enumerate(notes):
        h=t+(g.normal()*.022 if n else 0)
        if key is not None: E+=[(h,'on',inst,key,float(np.clip(v+g.normal()*.04,.08,1)),who,ln),(t+d*b+(.04 if bd else -.04-.02*d*b),'off',inst,key)]
        t+=d*b
    T=t+tail
    if breath: a,x=curve([(start+p*b,q) for p,q in breath],T);E+=[(u,'set','expr',c) for u,c in zip(a,x)]
    q=dict(room=0,stage=0,sag=0,volume=.2,vib=.45,vibHz=4.9,attack=.4,life=.6,slide=.45);q.update(k);return render(E,T,quiet=True,**q)
def pan(y,p): m=y.mean(1);a=(p+1)*np.pi/4;return np.stack([m*np.cos(a)*1.2+.6*(y[:,0]-m),m*np.sin(a)*1.2+.6*(y[:,1]-m)],1)
def ab(w,a,b,gap=.7,**k):
    x,y,m=pair(w,**k);s=slice(int(a*SR),int(b*SR));f=np.ones(s.stop-s.start);n=int(.05*SR);f[-n:]=np.linspace(1,0,n);p,_=sf.read(INST[w][1],always_2d=True);p=p[s]*f[:,None];q=y[s]*f[:,None];q*=np.sqrt((p**2).mean()/(q**2).mean());return np.concatenate([p,np.zeros((int(gap*SR),2)),q])
def cello():
    """deep, on the open C string: a bite, a long dark tone, a line that climbs out of it"""
    n=[(5,36,.85,0),(1.5,43,.62,0),(.5,45,.6,1),(1,46,.66,1),(1,45,.6,1),(2.5,43,.62,1),(.5,41,.6,1),(1,39,.62,1),(1,38,.62,1),(4,36,.8,0),(1,48,.6,0),(1,50,.6,1),(2.5,51,.72,1),(.5,50,.62,1),(1,48,.6,1),(1,46,.6,1),(2,44,.66,0),(1,43,.6,1),(1,41,.62,1),(3,43,.7,1),(1,38,.6,1),(6,36,.78,0)]
    return roomy(voice(n,VC,0,1,.80,breath=[(0,1),(2,.8),(5,.7),(8,.85),(10,.95),(14,.65),(15,1),(18,.75),(20,.8),(23,1.05),(27,.8),(29,.95),(32,.9),(34.5,.95),(38,.6),(40,.25)],vib=.42,slide=.35,attack=.6),room=.20,size=.48,stage=.32)
def quartet():
    b=.92;br=[(0,.55),(4,.8),(8,.7),(12,.95),(16,.75),(20,1),(24,.85),(28,.4)]
    a=[(3,69,.55,1),(1,67,.5,1),(2,65,.55,1),(1.5,64,.55,1),(.5,65,.5,1),(3,67,.62,1),(1,70,.7,1),(2,69,.66,1),(2,74,.78,1),(3,72,.72,1),(1,70,.62,1),(2,69,.6,1),(2,67,.58,1),(1,65,.56,1),(3,64,.58,1),(4,62,.5,0)]
    c=[(4,65,.48,1),(3,62,.5,1),(3,61,.52,1),(3,62,.55,1),(2,65,.58,1),(3,65,.6,1),(3,64,.58,1),(3,62,.52,1),(3,62,.5,1),(1,61,.54,1),(4,57,.45,0)]
    d=[(2,57,.5,1),(3,58,.5,1),(2,57,.52,1),(4,55,.55,1),(3,57,.58,1),(2,58,.6,1),(1,57,.55,1),(4,55,.58,1),(3,53,.52,1),(2,55,.52,1),(2,52,.52,1),(4,53,.45,0)]
    e=[(4,50,.55,0),(2,46,.55,1),(2,45,.55,0),(3,43,.58,0),(1,42,.52,1),(3,38,.6,0),(1,41,.55,1),(2,46,.6,0),(3,48,.62,1),(3,41,.56,0),(2,43,.55,1),(2,45,.56,0),(4,38,.52,0)]
    y=mix((pan(voice(a,VN,0,1,b,breath=br),-.85),1),(pan(voice(c,VN,0,2,b,breath=br,seed=5),-.40),.8),(pan(voice(d,VA,0,1,b,breath=br),.42),.85),(pan(voice(e,VC,0,1,b,breath=br),.85),.95));return roomy(y,room=.20,size=.48,stage=.4)
def orchestra():
    """slow, low, every voice moves at its own time"""
    b=1.0;br=[(0,.35),(3,.7),(8,.6),(12,.85),(16,.7),(20,1),(24,1.02),(28,.85),(33,.45),(36,.2)]
    v1=[(4,None,0,0),(4,69,.5,1),(3,70,.55,1),(1,69,.55,1),(4,67,.6,1),(2,69,.65,1),(2,72,.72,1),(5,74,.82,1),(1,72,.74,1),(2,70,.7,1),(4,69,.62,1),(4,66,.5,0)]
    v2=[(2,None,0,0),(5,65,.48,1),(3,64,.5,1),(5,62,.55,1),(4,65,.62,1),(4,67,.7,1),(3,69,.68,1),(4,65,.62,1),(3,64,.56,1),(3,62,.48,0)]
    va=[(1,None,0,0),(5,57,.5,1),(4,58,.52,1),(3,55,.55,1),(5,57,.6,1),(3,60,.66,1),(5,58,.68,1),(4,57,.6,1),(3,58,.55,1),(3,57,.48,0)]
    vc=[(6,50,.55,1),(3,46,.55,1),(4,43,.58,1),(3,45,.62,1),(4,48,.66,1),(4,46,.7,1),(3,43,.68,1),(5,45,.6,1),(4,50,.5,0)]
    vb=[(6,38,.55,1),(4,34,.58,1),(5,31,.6,1),(5,33,.66,1),(4,34,.72,1),(5,31,.7,1),(3,33,.62,1),(4,38,.52,0)]
    k=dict(volume=.09,vib=.40,attack=.25,breath=br);y=mix((voice(v1,VN,8,1,b,**k),1),(voice(v2,VN,6,2,b,seed=3,**k),.8),(voice(va,VA,6,1,b,**k),.9),(voice(vc,VC,6,1,b,**k),1),(voice(vb,CB,4,1,b,**k),1));return roomy(y,room=.34,size=.55,stage=.5)
def bach():
    x,y,m=pair('cb');return y
D={'cello':('V4 1 Cello tief',cello),'quartett':('V4 2 Streichquartett',quartet),'orch':('V4 3 Streichorchester',orchestra),'a':('V4 4 Vergleich tiefes Cello - erst deins dann wir',lambda:ab('v2',.8,18.8)),'b':('V4 5 Vergleich Geige - erst deine dann wir',lambda:ab('vn',.6,14.9)),'c':('V4 6 Vergleich Bratsche - erst deine dann wir',lambda:ab('va',1.0,10.4)),'d':('V4 7 Vergleich Kontrabass - erst deiner dann wir',lambda:ab('cb',2.5,15.5))}
if __name__=='__main__':
    for k in sys.argv[1:] or D:
        x=D[k][1]();save(x,D[k][0])
        if k in('orch','quartett'): f,a=third(np.asarray(x).mean(1).astype(float)); z=load('/home/claude/work/%s.wav'%('ORCH2' if k=='orch' else 'QUARTETT'));_,c=third(z);print('  corr %.2f diff to the reference'%np.corrcoef(np.asarray(x).T)[0,1],(c-a).round().astype(int))
