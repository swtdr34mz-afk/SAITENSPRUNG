"""Smooth or rough?  the same notes, real and ours: how much the highs come in one puff per wave (1 = a machine, 0 = only noise)"""
from refs import *;from look import look
def row(w):
    x,y,m=pair(w);lo,hi={'vn':(200,500),'va':(140,350),'v2':(60,220),'vc':(60,450),'cb':(90,300)}[w];o=[]
    a,b=INST[w][5]
    for s in(x,y.mean(1)): s=s[int(a*SR):int(b*SR)];sf.write('/tmp/od.wav',s/abs(s).max()*.7,SR);_,q,k=look('/tmp/od.wav',lo,hi);q=q[k];o.append(np.percentile(q,[10,25,50,75]).round(2))
    print(w,'real',o[0],'ours',o[1])
if __name__=='__main__':
    for w in sys.argv[1:] or ['v2','vc','va','vn','cb']: row(w)
