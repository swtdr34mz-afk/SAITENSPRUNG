import sys,pickle,demo;from demo import *;from weich import hard,accent
def m_(i):
    N,_=scale(SCAL[i][0],.3,SCAL[i][1]);t=N[-1][1]+.8;M=line(MEL[i][1],MEL[i][0],t,np.random.default_rng(5));return N+M
for i in sys.argv[1:] or SCAL:
    N=m_(i);m=[(q[0],q[2],1) for q in N]+[(N[-1][1],None,1)]
    for n,k in(('hammered (last)',dict(lay=0)),('lying bow',{})): y=solo(i,N,4,**k);print(i,n,hard(y,m),'accent',accent(y,m))
