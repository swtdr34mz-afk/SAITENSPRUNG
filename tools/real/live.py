"""The live engine beside the approved player: the same phrase, both without room or with it"""
import sys;sys.path.insert(0,'/home/claude/saitensprung/tools')
import subprocess,numpy as np
from demo import *
def events(N,set_={},vel=None):
    L=['0 set %s %s'%q for q in set_.items()]
    for i,q in enumerate(N):
        a,b,k,v,bd=q[:5];nx=N[i+1] if i+1<len(N) else None;L.append('%.4f on %d %.3f'%(a,k,np.clip((v-.36)/.60,.02,1)));L.append('%.4f off %d'%(b+(.03 if nx and nx[4] else 0),k))
    return L
def live(L,tail=3.,name='l'):
    open('/tmp/%s.ev'%name,'w').write('\n'.join(L));print(subprocess.run(['/tmp/live','/tmp/tones','/home/claude/saitensprung/res/tones/bank.bin','/tmp/%s.ev'%name,'/tmp/%s.f32'%name,str(tail)],capture_output=True,text=True).stdout.strip());return np.fromfile('/tmp/%s.f32'%name,'f4').reshape(-1,2).astype(float)
IN=dict(bass=0,cello=1,viola=2,violin=3,all=4)
