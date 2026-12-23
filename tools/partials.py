"""The wood and the strength of every note, fitted overtone by overtone: python3 partials.py w [rounds]"""
from refs import *;import refs
from scipy.sparse import lil_matrix,vstack,diags;from scipy.sparse.linalg import lsqr
WI=os.path.dirname(os.path.abspath(__file__))+'/../dsp/wood.inc'
def part(s,F,n=32):
    N=max(32768,len(s));S=abs(np.fft.rfft(s*np.hanning(len(s)),N))**2;o=[]
    for k in range(1,n+1):
        i,j=int(k*F*.972*N/SR),int(k*F*1.028*N/SR)+2
        o.append(10*np.log10(S[i:j].max()+1e-12) if k*F<9000 else np.nan)
    return np.array(o)
def rows(w):
    x,y,m=pair(w);z=y.mean(1);tune=INST[w][3];R=[]
    for (a,k,_),(b,_,_) in zip(m,m[1:]):
        if k is None or b-a<.15: continue
        i,j=int((a+.05)*SR),int((min(b,a+2.5)-.01)*SR);F=440*2**((k+tune-69)/12);p,q=part(x[i:j],F),part(z[i:j],F);R.append((a,k,F,p,q,min(1,(b-a)/.6)))
    return R
def fit(w,write=True):
    R=rows(w);nn=len(R);G=112;A=[];B=[];W=[];top=max(np.nanmax(r[3]) for r in R)
    for n,(a,k,F,p,q,g) in enumerate(R):
        for h in range(len(p)):
            if not np.isfinite(p[h]) or p[h]<top-62: continue
            u=np.log2((h+1)*F/30)*12
            if 0<=u<G-1: i=int(u);A.append((n,i,u-i));B.append(p[h]-q[h]);W.append(g*np.clip((p[h]-top+62)/30,.15,1))
    B=np.array(B);W=np.array(W);M=lil_matrix((len(B),nn+G))
    for r,(n,i,f) in enumerate(A): M[r,n]=1;M[r,nn+i]=1-f;M[r,nn+i+1]=f
    S=lil_matrix((G-2+G+1,nn+G))
    for i in range(G-2): S[i,nn+i]=.9;S[i,nn+i+1]=-1.8;S[i,nn+i+2]=.9
    for i in range(G): S[G-2+i,nn+i]=.12
    S[2*G-2,nn:]=.05
    M=M.tocsr();S=S.tocsr();v=np.ones(len(B))
    for _ in range(12):
        c=W*v;s=lsqr(vstack([diags(c)@M,S]).tocsr(),np.r_[c*B,np.zeros(S.shape[0])])[0];e=B-M@s;v=1/np.maximum(1,abs(e)/4)
    g,wd=s[:nn],s[nn:];g0=np.median(g);raw=B-np.median(B);print(w,'partials off by %.1f dB before, %.1f explained by nothing; notes spread %.1f dB, wood spread %.1f dB'%(np.sqrt(np.average(raw**2,weights=W)),np.sqrt(np.average(e**2,weights=W)),g.std(),wd.std()))
    if write:
        nm=INST[w][6];t=open(WI).read();r=Q.search(r'W_%s_SOLO\[NW\] = \{(.*?)\}'%nm,t);cur=np.array([float(q.rstrip('f')) for q in r[1].split(',')]);cur+=np.clip(wd,-9,9)*.8;open(WI,'w').write(t.replace(r[1],','.join('%.1ff'%q for q in cur)))
        d=refs.PLAY.setdefault(str(INST[w][0])if w!='vc' else 'x',{})
        for (a,*_),q in zip(R,g): d['%.2f'%a]=float(np.clip(d.get('%.2f'%a,0)+np.clip((q-g0)/26,-.25,.25)*.8,-.5,.5))
        json.dump(refs.PLAY,open(PF,'w'))
if __name__=='__main__':
    import subprocess
    for w in sys.argv[1:] or ['v2','va','vn','cb']:
        if w=='-n': continue
        fit(w,'-n' not in sys.argv)
