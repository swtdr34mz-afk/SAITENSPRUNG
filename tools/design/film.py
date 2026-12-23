"""Music for the moving preview: one after the other they come in, then all together.  python3 film.py OUTDIR"""
import sys,os,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from demos import *
o=sys.argv[1]; b=.95; P=[[(0,4,38,.6),(4,8,34,.65),(8,12,31,.75),(12,14,33,.8),(14,18.5,38,.75)],[(2,4,53,.6),(4,6,50,.6),(6,8,53,.65),(8,10,55,.75),(10,12,58,.75),(12,14,57,.8),(14,18.5,50,.7)],[(5,8,62,.6),(8,10,62,.7),(10,12,64,.72),(12,14,61,.8),(14,18.5,57,.65)],[(7,8,69,.6),(8,10,74,.78),(10,11,76,.8),(11,12,79,.85),(12,14,76,.85),(14,18.5,69,.65)]]
E=[];st=.6
for i,L_,m in((CB,P[0],4),(VC,P[1],5),(VA,P[2],5),(VN,P[3],6)):
    for n,(a,z,k,v) in enumerate(L_): E+=[(st+a*b,'on',i,k,v,m,1),(st+z*b+(.03 if n<len(L_)-1 else 0),'off',i,k)]
T=st+18.5*b+3; x=render(E,T,room=0,stage=0,sag=0,volume=.17,vib=.45,attack=.35,life=.6); x=roomy(x,room=.24,size=.46,stage=.45); x*=.8/abs(x).max(); f=48000; x[-f:]*=np.linspace(1,0,f)[:,None]; sf.write(o+'/film.wav',x,SR)
json.dump(dict(len=T,name='STRING QUINTET' if 0 else 'NIGHT SECTION',notes=[[(st+a*b,st+z*b,v) for a,z,k,v in L_] for L_ in (P[0],P[1],P[2],P[3])]),open(o+'/film.json','w'))
