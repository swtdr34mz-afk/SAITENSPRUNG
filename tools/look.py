"""Does a solo line scratch?  Under a good stroke the highs come in one puff per wave. python3 look.py [file] : moments where they turn into a steady rush"""
import sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
def look(p,lo=60,hi=450):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'/tmp/lk.wav']);x,sr=sf.read('/tmp/lk.wav');x=x.mean(1) if x.ndim>1 else x;H=abs(sosfiltfilt(butter(4,[1500,8000],'band',fs=sr,output='sos'),x));E=sosfiltfilt(butter(2,1200,fs=sr,output='sos'),H);w=int(.1*sr);o=[];lv=[]
    for i in range(0,len(x)-w,w//2):
        s=x[i:i+w];lv.append((s**2).mean());e=E[i:i+w];e=e-e.mean();r=np.fft.irfft(abs(np.fft.rfft(e*np.hanning(w),2*w))**2);a,b=int(sr/hi),int(sr/lo);o.append(r[a:b].max()/r[0]/(1-a/w))
    o=np.array(o);lv=10*np.log10(np.array(lv)+1e-12);k=lv>lv.max()-20;t=np.arange(len(o))*w/2/sr;return t,o,k
if __name__=='__main__':
    for p in sys.argv[1:]:
        t,o,k=look(p);print(p.split('/')[-1],'order median %.2f, weakest tenth %.2f'%(np.median(o[k]),np.percentile(o[k],10)),'low at',' '.join('%.1f:%.2f'%(a,b) for a,b in zip(t[k],o[k]) if b<.35)[:500])
