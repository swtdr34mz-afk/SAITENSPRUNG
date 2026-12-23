"""Does the string keep its one corner per wave?  share of moments with two slips or scratching, per instrument, and when a tone first stands"""
from speak import *
def run():
    out=[]
    for inst,ks in((0,range(55,96,4)),(1,range(48,86,3)),(2,range(36,72,3)),(3,range(28,58,3))):
        bad=[];st=[]
        for v in(.3,.6,.9):
            for k in ks:
                hz=440*2**((k-69)/12);x=ph(inst,[(0,2.6,k,v)],2.7);p=96000/hz;w=int(max(.04,4/hz)*96000);ok=[]
                for a in np.arange(.01,2.4,.04):
                    s=x[int(a*96000):int(a*96000)+w];n=2*w;S=abs(np.fft.rfft(s*np.hanning(w),n))**2;f=np.fft.rfftfreq(n,1/96000);r=np.fft.irfft(S);q=r[int(p*.96):int(p*1.04)+2].max();h=r[int(p*.3):int(p*.72)].max();ok.append(q/r[0]>.55 and h/r[0]<q/r[0]*.75)
                ok=np.array(ok);bad.append(1-ok[5:].mean());i=next((i for i in range(len(ok)-3) if ok[i:i+4].all()),60);st.append(.01+.04*i)
        out.append('%d: lost %.0f%% worst %.0f%% stands after %.0f ms (slowest %.0f)'%(inst,100*np.mean(bad),100*max(bad),1e3*np.median(st),1e3*max(st)))
    return out
if __name__=='__main__': print('\n'.join(run()))
