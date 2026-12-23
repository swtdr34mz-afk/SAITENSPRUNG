"""Look for what an ear would hate: wrong notes, scratching, clicks. python3 check.py"""
from demos import *;import demos,re,inspect
def solo_check(fn,inst,b,lo,hi,start=.25):
    keep={}
    orig=demos.line
    def spy(notes,i,bb,br,**k): keep['n']=notes;keep['b']=bb;y=orig(notes,i,bb,br,**k);keep['y']=y;return y
    demos.line=spy;fn();demos.line=orig;y=keep['y'].mean(1);f,c,l=track(y,lo,hi,win=4096 if lo<100 else 2048);t=.25;bad=[]
    for n,(d,k,v,bd) in enumerate(keep['n']):
        a,e=int((t+.09)/.005),int((t+d*keep['b']-.02)/.005);t+=d*keep['b']
        if k is None or e-a<6: continue
        off=(f[a:e]-k)*100-(43 if lo<100 and False else 0);w=np.mean((abs(off)>45)|(c[a:e]<.7))
        if w>.08: bad.append((n,k,round(float(w),2),int(np.median(off))))
    h=np.diff(y,3);e=np.convolve(abs(h),np.ones(48)/48,'same');bg=np.convolve(abs(h),np.ones(4800)/4800,'same')+1e-7;r=e/bg;print(fn.__name__,'notes',len(keep['n']),'bad (nr,key,share,cents):',bad,'| sharpest click x%.1f at %.2fs'%(r[4800:-9600].max(),(r[4800:-9600].argmax()+4800)/SR))
if __name__=='__main__':
    solo_check(d3,VC,.78,55,420);solo_check(d4,VN,.74,180,1000);solo_check(d5,VA,.8,120,800);solo_check(d9,CB,.62,36,150)
