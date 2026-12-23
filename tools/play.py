"""Play the engine from Python"""
import ctypes as C,numpy as np,os,time
L=C.CDLL(os.environ.get('SS','/tmp/ss.so'));SR=48000
VN,VA,VC,CB=range(4);ARCO,SPIC,TREM,PIZZ=range(4)
NM=dict(volume=0,room=1,size=2,stage=3,sag=4,sord=5,vib=6,vibHz=7,life=8,attack=9,slide=10,grit=11,tone=12,place=13,art=14,expr=15,bend=16)
def render(E,secs,quiet=False,**k):
    """E: (t,'on',inst,key,vel,who,line) (t,'off',inst,key) (t,'set',name,value)"""
    a=[(0,2,NM[n],v,0,0,0) for n,v in k.items()]
    for e in E: a.append((e[0],2,NM[e[2]],e[3],0,0,0) if e[1]=='set' else (e[0],1,*e[2:7]) if e[1]=='on' else (e[0],0,e[2],e[3],0,0,0))
    a=sorted(a,key=lambda x:(x[0],{2:0,1:1,0:2}[x[1]]));a=np.array(a,'f4');n=int(secs*SR);l=np.zeros(n,'f4');r=np.zeros(n,'f4');w=C.c_float();t=time.time();P=lambda x:x.ctypes.data_as(C.c_void_p)
    L.render(P(a),len(a),n,P(l),P(r),C.byref(w));y=np.stack([l,r],1)
    if not quiet: print('  %.1fs in %.1fs, peak %.2f, guard %.2f'%(secs,time.time()-t,abs(y).max(),w.value))
    return y
