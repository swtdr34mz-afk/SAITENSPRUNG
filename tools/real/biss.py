"""Real beginnings of a stroke (staccato, spiccato), string only: the bite with which the hair takes the string"""
import pickle,glob,os,re,numpy as np
from scan import load,key,SR
from bank import minphase,FR,level,sosfiltfilt,butter,fftconvolve
V='/home/claude/work/vsco/Strings/';Q='/home/claude/ref/sso/Sonatina Symphonic Orchestra/Samples/'
def inv(d):
    h=np.fft.rfft(d['wood'].astype(float),len(FR)*2-2);return minphase(-20*np.log10(abs(h)+1e-6))
D={i:pickle.load(open('/home/claude/neu/%s.pkl'%i,'rb')) for i in('cello','violin','violin2','viola','bass')}
def cut(x,k):
    x=sosfiltfilt(butter(2,max(18,440*2**((k-69)/12)*.55),'high',fs=SR,output='sos'),x);e=level(x);on=int(np.argmax(e>e.max()*.05));return x[max(0,on-240):on+int(.5*SR)]
B={}
B['cello']=[dict(x=r['x'][max(0,r['on']-240):r['on']+int(.5*SR)].astype(float),k=r['k'],v=r['v'],up=r['up']) for r in D['cello']['R'] if r['art']=='stac']
def files(inst,ps,k,v):
    h=inv(D[inst]);o=[]
    for p in ps: q=k(p);x=cut(load(p).astype(float),q);o.append(dict(x=fftconvolve(x,h)[:len(x)],k=q,v=v(p),up='rr2' in p))
    return o
B['violin']=files('violin',sorted(glob.glob(V+'Solo Violin/spic/*.wav')),lambda p:key(re.search(r'spic_([A-G]#?\d)',p)[1],2),lambda p:.5 if '_v1' in p else .9)
B['violin2']=files('violin2',sorted(glob.glob(Q+'Violin/violin-spiccato*')),lambda p:key(re.search(r'spiccato-([A-G]#?\d)',p)[1]),lambda p:.8)
B['bass']=[dict(x=r['x'][max(0,r['on']-240):r['on']+int(.5*SR)].astype(float),k=r['k'],v=r['v'],up=r['up']) for r in D['bass']['R'] if r['v']>.55 and r.get('fault',0)<6]
B['viola']=[b for b in B['cello'] if 47<=b['k']<=73]+[b for b in B['violin'] if b['k']>70]
for i,L in B.items():
    for b in L: x=b['x'];e=level(x,960);b['x']=(x/e.max()).astype(np.float32);b['rise']=float(np.argmax(level(x,480)>.6*level(x,480).max())/SR)
    print(i,len(L),'keys',sorted({round(b['k']) for b in L})[:4],'..',max(round(b['k']) for b in L),'rise ms',int(1000*np.median([b['rise'] for b in L])))
pickle.dump(B,open('/home/claude/neu/biss.pkl','wb'))
