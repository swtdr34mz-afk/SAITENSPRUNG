"""clicks: single samples or a millisecond that stick out of what is around them"""
import sys,pickle,numpy as np
from scipy.signal import butter,sosfiltfilt
SR=48000
def click(x,n=6):
    h=abs(sosfiltfilt(butter(4,9000,'high',fs=SR,output='sos'),x));m=48;e=h[:len(h)//m*m].reshape(-1,m).max(1);a=np.array([np.median(e[max(0,i-25):i+26]) for i in range(len(e))]);r=e/(a+3e-5);i=np.argsort(-r)[:n];return [(round(j*m/SR,2),round(float(r[j]),1),'%.4f'%e[j]) for j in sorted(i)]
def thump(x,n=5):
    h=abs(sosfiltfilt(butter(4,[18,40],'band',fs=SR,output='sos'),x));e=h[::480];i=np.argsort(-e)[:40];return round(float(20*np.log10(e.max()/abs(x).max())),0),sorted({round(j*.01,1) for j in i})[:8]
if __name__=='__main__':
    for w in sys.argv[1:]: x=pickle.load(open('/tmp/teil_%s.pkl'%w,'rb'))[0].mean(1).astype(float);print(w,'clicks',click(x),'thump',thump(x))
