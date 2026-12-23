"""The wood as a curve: python3 wood.py body.pkl ../dsp/wood.inc
level of a partial = strength of the note + string (computed) + wood(frequency) + how much brighter a loud bow is (octave slope)"""
import sys,pickle,numpy as np
import scipy.sparse as sp;from scipy.sparse.linalg import lsqr
R=pickle.load(open(sys.argv[1],'rb'));F0=30.;N=112;STEP=12.   # 1/12 octave from 30 Hz to 18 kHz
def fit(rows,smooth):
    I=[];J=[];V=[];Y=[];W=[];m=0;nr=len(rows)
    KN=np.log2(np.array([100,250,600,1500,4000,12000.]));nk=6           # loud against soft, at six frequencies
    for a,q in enumerate(rows):
        P,Nn,S=q['P'],q['N'],q['S'];k=np.arange(1,len(P)+1);f=k*q['F'];snr=P/np.maximum(Nn,1e-20);ok=(snr>2.5)&(f<16500)&(S>0);LP=10*np.log10(np.maximum(P-Nn,1e-20));LS=10*np.log10(S+1e-20);ref=LP[ok].max()
        for i in np.where(ok)[0]:
            x=np.clip(np.log2(f[i]/F0)*STEP,0,N-1.001);j=int(x);u=x-j;w=1/np.sqrt(1+.12*k[i]);w*=.3 if LP[i]<ref-45 else 1
            I+=[m,m,m];J+=[j,j+1,N+a];V+=[w*(1-u),w*u,w];d=q['dyn']-.6;kk=np.clip(np.interp(np.log2(f[i]),KN,np.arange(nk)),0,nk-1.001);c=int(kk);z=kk-c;I+=[m,m];J+=[N+nr+c,N+nr+c+1];V+=[w*d*(1-z),w*d*z];Y.append(w*(LP[i]-LS[i]));m+=1
    for j in range(1,N-1): I+=[m,m,m];J+=[j-1,j,j+1];V+=[smooth,-2*smooth,smooth];Y.append(0);m+=1
    for a in range(nr): I.append(m);J.append(N+a);V.append(.01);Y.append(0);m+=1
    A=sp.csr_matrix((V,(I,J)),(m,N+nr+nk));x=lsqr(A,np.array(Y),iter_lim=4000)[0];res=A@x-np.array(Y);H=x[:N];t=x[N+nr:];print(len(rows),'recordings, left over %.1f dB'%np.sqrt((res[:m-nr-N]**2).mean()),'loud-soft (dB per full step) at 100..12000 Hz:',(t-t[1]).round(1));return H,t-t[1]
G={}
for nm,sel,s in(('VIOLIN_SOLO',lambda q:q['set'].startswith('Solo V'),1.2),('VIOLIN_ALL',lambda q:q['set'].startswith('Violin S'),1.5),('VIOLA_ALL',lambda q:q['set'].startswith('Viola'),1.5),('CELLO_ALL',lambda q:q['set'].startswith('Cello'),1.5),('BASS_ALL',lambda q:q['inst']==3 and q['set']!='Smolken' and q['F']>30,1.2),('BASS_SOLO',lambda q:q['set']=='Smolken' and q['F']>30 and q['r']>.8,1.1),('CELLO_SOLO',lambda q:q['set']=='SSO Cello' and q['r']>.8,1.),('VIOLA_SOLO',lambda q:q['set']=='SSO Viola' and q['r']>.8,1.)):
    H,t=fit([q for q in R if sel(q)],s);f=F0*2**(np.arange(N)/STEP);H=H-np.interp(np.log2(1000),np.log2(f),np.convolve(np.pad(H,6,'edge'),np.ones(13)/13,'valid'));G[nm]=(H,t)
o=open(sys.argv[2],'w');o.write('/* Written by tools/wood.py: what the wood does to the force on the bridge (dB, every semitone from 30 Hz up). Measured on single notes\n   of VSCO 2 CE (CC0). Curves, no sound. */\nconstexpr int NW = %d;\n'%N)
for n,(H,t) in G.items(): o.write('static const float W_%s[NW] = {%s};\n'%(n,','.join('%.1ff'%x for x in np.clip(H,-48,30))))
o.close()
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.figure(figsize=(15,8));f=F0*2**(np.arange(N)/STEP)
for n,(H,t) in G.items(): plt.semilogx(f,H,label=n)
plt.legend();plt.grid(which='both',alpha=.3);plt.ylim(-50,30);plt.savefig('/tmp/wood.png',dpi=60)
