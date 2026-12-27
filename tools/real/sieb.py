"""Which recordings scratch, tick or rumble?  stores a fault per recording and the moments to stay away from"""
import pickle,sys,numpy as np
from spieler import read,TAB,SR
from scipy.signal import butter,sosfiltfilt,fftconvolve
for inst in sys.argv[1:] or ('cello','viola','violin','violin2','bass'):
    p='/home/claude/neu/%s.pkl'%inst;d=pickle.load(open(p,'rb'));L=[]
    for r in d['R']:
        if r['art']!='sus': r['fault']=0;r['marks']=[];continue
        x=fftconvolve(r['x'].astype(float),d['wood'].astype(float))[:len(r['x'])];f=440*2**((r['k']-69)/12);P=SR/f;a=r['on']+int(.3*SR);b=r['end']-int(.08*SR);pos=np.arange(a,b,dtype=float);xf=x.astype(np.float32)
        n=x[a:b]-.5*(read(xf,pos-P,TAB)+read(xf,pos+P,TAB)).astype(float);band=butter(2,[max(50,.6*f),max(700,4*f)],'band',fs=SR,output='sos');nb_=sosfiltfilt(band,n);xb=sosfiltfilt(band,x[a:b]);w=int(.12*SR);k=max(1,len(n)//w)
        N=np.array([nb_[i*w:(i+1)*w].std() for i in range(k)]);X=np.array([xb[i*w:(i+1)*w].std() for i in range(k)]);r['rough']=float(20*np.log10(np.median(N/(X+1e-9))));rel=20*np.log10(N/(X+1e-9)+1e-9)
        h=abs(sosfiltfilt(butter(3,3500 if inst!='bass' else 1500,'high',fs=SR,output='sos'),x[a:b]));e=np.array([h[i*w:(i+1)*w].std() for i in range(k)])+1e-9;eh=20*np.log10(e/np.median(e))
        r['marks']=[round((a-r['on'])/SR+(i+.5)*.12,2) for i in range(k) if rel[i]>np.median(rel)+8 and rel[i]>-22 or eh[i]>9];L.append(r)
    for r in L:
        near=[q['rough'] for q in L if abs(q['key']-r['key'])<=4];r['fault']=float(max(0,r['rough']-np.median(near)-2.5))
    pickle.dump(d,open(p,'wb'));print(inst,'rough dB median %.0f'%np.median([r['rough'] for r in L]),'| worst',[(r['name'][:-4],round(r['rough']),round(r['fault'],1)) for r in sorted(L,key=lambda r:-r['fault'])[:10]],'| with marks',sum(bool(r['marks']) for r in L))
