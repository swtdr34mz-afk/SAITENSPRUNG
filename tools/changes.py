"""How a player gets from one note to the next: depth and length of the hole, how long the pitch travels, how much it rustles. Real phrases against ours."""
from truth import *
B=REF.rsplit('/',2)[0]
PH=[('violin Spring',REF,VN,180,2100,0,10.5),('violin Jupiter',B+'/badcase/AuSep_1_vn_01_Jupiter_01.wav',VN,180,2100,0,10),('bass Rondeau',B+'/badcase/AuSep_4_db_35_Rondeau_01.wav',CB,38,300,0,12.4)]
def fine(x,lo,hi):
    win=int(min(2.2*SR/lo,2048)) if lo<100 else 1100;return track(x,lo,hi,hop=96,win=max(win,1100))
def changes(x,lo,hi):
    f,c,l=track(x,lo,hi,win=4096 if lo<100 else 2048);N=notes(f,c,l);g,d,e=fine(x,max(lo,60) if lo<100 else lo*1.6,hi);w=int(.004*SR);r=20*np.log10(np.sqrt(np.convolve(x**2,np.hanning(2*w)/w,'same'))[::96]+1e-6);out=[]
    for (a,b,k),(a2,b2,k2) in zip(N,N[1:]):
        if a2-b>30: continue
        m=int((b+a2)/2*.005/.002)+(8 if lo>=100 else 14);s=slice(max(0,m-60),m+60);R=r[s];F=g[s];D=d[s]
        if len(R)<120: continue
        pre=np.median(R[:30]);post=np.median(R[-30:]);i=20+R[20:100].argmin();dip=min(pre,post)-R[i];q=np.where(R[:]<min(pre,post)-max(2,dip/2))[0];q=q[(q>10)&(q<110)];ln=len(q)*2
        lo_,hi_=min(k,k2),max(k,k2);mid=((F>lo_+.25)&(F<hi_-.25)&(D>.5)).sum()*2 if hi_-lo_>.6 else 0;bad=(D<.8)[15:105].sum()*2
        out.append((k2-k,dip,ln,mid,bad))
    return np.array(out),N
def tell(nm,o): print('%-20s n%2d dip dB %s | hole ms %s | between ms %s | unordered ms %s'%(nm,len(o),*[np.percentile(o[:,j],[10,30,50,70,90]).round().astype(int) for j in(1,2,3,4)]))
if __name__=='__main__':
    for nm,p,inst,lo,hi,a,b in PH:
        x=load(p)[int(a*SR):int(b*SR)];x=x/abs(x).max();o,N=changes(x,lo,hi);tell('real '+nm,o);print('   notes',[int(round(k)) for _,_,k in N]);y,_=ours(x,inst,lo,hi);tell('ours '+nm,changes(y.mean(1).astype(float),lo,hi)[0])
